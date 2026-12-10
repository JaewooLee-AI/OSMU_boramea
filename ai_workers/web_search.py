"""블로그 글 생성에 붙이는 웹 검색 — 상수·출처 추출·인용 표시 제거.

세 회사(Gemini 그라운딩 · Claude web_search · OpenAI web_search)가 같은 규칙을 쓰도록 한곳에 둡니다.
회사별 요청 모양은 multi_llm_router의 _call_* 에 있고, 여기는 회사와 무관한 부분과 응답 해석만 맡습니다.

- 검색은 설정 ⚙️ '웹 검색 사용'을 켠 때만 붙습니다(기본 꺼짐). 끄면 도구가 요청에 아예 없습니다.
- 응답에서 검색어와 출처(제목·URL)를 꺼내 글과 함께 DB에 저장합니다. 본문에는 출처를 넣지 않고,
  모델이 본문에 붙인 인용 표시는 strip_citations로 지웁니다.
- 검색 비용은 토큰 비용과 따로 기록합니다(usage_log.search_count·search_cost_usd).
"""
from __future__ import annotations

import logging
import re
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

log = logging.getLogger("osmu.web_search")

# 검색 결과에서 뺄 사이트. 세 회사에 똑같이 적용합니다(도메인만, https:// 없이 — OpenAI 규격).
# 경쟁 중개사무소·다른 블로그·커뮤니티·영상 사이트의 글을 베끼거나 인용하는 일을 막는 목록입니다.
# 필요하면 여기에만 더합니다.
BLOCKED_DOMAINS: List[str] = [
    # 블로그·카페·커뮤니티
    "blog.naver.com", "m.blog.naver.com", "cafe.naver.com", "m.cafe.naver.com",
    "tistory.com", "brunch.co.kr", "velog.io", "medium.com",
    "cafe.daum.net", "blog.daum.net",
    "dcinside.com", "fmkorea.com", "theqoo.net", "ppomppu.co.kr", "clien.net",
    "ruliweb.com", "instiz.net", "mlbpark.donga.com",
    "reddit.com", "quora.com", "namu.wiki",
    # 영상·SNS
    "youtube.com", "youtu.be", "tiktok.com", "instagram.com", "facebook.com", "x.com", "twitter.com",
    "threads.net",
    # 부동산 매물·중개 플랫폼(다른 중개사·분양 광고 문구를 가져오지 않기 위해)
    "zigbang.com", "dabangapp.com", "peterpanz.com", "land.naver.com", "new.land.naver.com",
    "hogangnono.com", "budongsan114.com",
    # 여행·숙박 플랫폼(다른 업종 문서 유입 방지)
    "tripadvisor.com", "tripadvisor.co.kr", "agoda.com", "booking.com", "expedia.com", "yanolja.com",
]

# 회사별 '검색 1건당' 단가(USD) — 2026-12 공식 문서로 확인한 값.
#  - openai: Web search $10 / 1k calls (검색 내용 토큰은 모델 단가로 따로 청구 → 토큰 비용에 포함).
#  - anthropic: $10 / 1k searches (검색 결과 토큰은 입력 토큰으로 청구, 오류로 끝난 검색은 청구 안 됨).
#  - google: Gemini 3 이상은 모델이 실행한 검색어 1개당 $14 / 1k. 월 5,000건은 무료(3 이상 모델 공통)지만 여기서는 무료분을
#    빼지 않으므로 '상한 추정'입니다. Gemini 2.5 이하는 검색어가 아니라 프롬프트당 청구라 이 값이 맞지 않습니다(그 모델은 가격이 다름).
# 단가가 바뀌면 여기만 고치세요.
SEARCH_PRICE_USD: Dict[str, float] = {
    "openai": 0.010,
    "anthropic": 0.010,
    "google": 0.014,
}
SEARCH_PRICE_CONFIRMED = {"openai", "anthropic", "google"}

# 검색을 켠 호출의 '생각' 설정(회사별 요청 모양은 라우터에서).
GOOGLE_THINKING_BUDGET = 2048          # 제한하지 않으면 검색 9~14회·출력 2~3만 토큰·3~8분 (2026-12 실측)
GOOGLE_OUTPUT_SLACK = 1024             # max_output_tokens = 본문 한도 + 생각 + 이 여유
ANTHROPIC_MAX_USES = 8
ANTHROPIC_MAX_CONTINUATIONS = 4        # pause_turn 이어 받기 상한

SEARCH_INSTRUCTION = (
    "[웹 검색 사용 지침]\n"
    "행사 일정·운영시간·가격·교통처럼 바뀌는 정보는 웹 검색으로 최신 내용을 확인한 뒤 쓰세요. "
    "공식 홈페이지·공공기관·언론 등 1차 출처를 우선하고, 확인하지 못한 값은 지어내지 말고 쓰지 마세요. "
    "다음 사이트는 검색 결과로 삼거나 인용하지 마세요: " + ", ".join(BLOCKED_DOMAINS[:20]) + " 등 "
    "블로그·카페·커뮤니티·SNS·영상 사이트와 다른 부동산 중개 플랫폼. "
    "본문에는 출처 표시([1]·각주·괄호 안 링크·'출처:' 문구)를 넣지 마세요."
)


@dataclass
class SearchInfo:
    """한 번의 검색 호출에서 얻은 것."""

    queries: List[str] = field(default_factory=list)
    sources: List[Dict[str, str]] = field(default_factory=list)   # [{title, url}]
    count: int = 0                                                  # 청구 대상 검색 횟수

    def merge(self, other: "SearchInfo") -> None:
        self.queries += [q for q in other.queries if q not in self.queries]
        have = {s["url"] for s in self.sources}
        self.sources += [s for s in other.sources if s["url"] not in have]
        self.count += other.count


@dataclass
class TextResult:
    """검색을 켠 호출의 결과. 본문은 이미 인용 표시를 지운 상태입니다."""

    text: str
    search: SearchInfo = field(default_factory=SearchInfo)


def is_enabled() -> bool:
    from core import repo

    try:
        return bool(repo.get_app_settings().get("web_search_enabled"))
    except Exception:  # noqa: BLE001 — 설정을 못 읽으면 검색을 붙이지 않는 쪽이 안전합니다
        log.warning("웹 검색 설정을 읽지 못해 검색 없이 진행합니다", exc_info=True)
        return False


def wanted(campaign: Optional[dict]) -> bool:
    """이 글에 검색을 붙일지 — 글에 정한 값(워크벤치 스위치)이 있으면 그것, 없으면 설정의 기본값."""
    choice = (campaign or {}).get("web_search")
    return is_enabled() if choice is None else bool(choice)


def search_cost_usd(vendor: str, count: int) -> float:
    return SEARCH_PRICE_USD.get(vendor, 0.0) * max(0, int(count or 0))


# --- 본문 인용 표시 제거 -----------------------------------------------------

_PRIVATE_CITE = re.compile("\ue200[^\ue201]*\ue201|[\ue200-\ue206]")
_CITE_TAG = re.compile(r"</?cite\b[^>]*>", re.I)
_MD_LINK = re.compile(r"\[([^\]\n]+)\]\((?:https?://|www\.)[^)\s]*\)")
_PAREN_URL = re.compile(r"\s*[\(（]\s*(?:출처\s*[:：]\s*)?(?:https?://|www\.)[^)）\n]*[\)）]")
_PAREN_SOURCE = re.compile(r"\s*[\(（\[]\s*(?:출처|참고|source|ref)\s*[:：][^)）\]\n]*[\)）\]]", re.I)
_NUM_MARK = re.compile(r"\s*\[\s*\d+(?:\s*[,\-–~]\s*\d+)*\s*\]")
_SUP_MARK = re.compile(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+")
_FOOTNOTE_LINE = re.compile(r"^\s*(?:\[\d+\]|\d+\.)\s*(?:https?://\S+|출처\s*[:：].*)\s*$", re.M)
_SOURCE_LINE = re.compile(r"^\s*(?:[-*]\s*)?(?:출처|참고\s*자료|Sources?)\s*[:：]\s*.*$", re.M | re.I)
_UTM = re.compile(r"[?&]utm_source=(?:openai|chatgpt\.com)\S*")


def strip_citations(text: str) -> str:
    """모델이 본문에 붙인 인용 표시를 지웁니다. 사진 자리표시 `[IMAGE: …]`는 건드리지 않습니다."""
    if not text:
        return text
    out = _PRIVATE_CITE.sub("", text)
    out = _CITE_TAG.sub("", out)
    out = _MD_LINK.sub(r"\1", out)            # [글자](주소) → 글자
    out = _PAREN_URL.sub("", out)
    out = _PAREN_SOURCE.sub("", out)
    out = _FOOTNOTE_LINE.sub("", out)
    out = _SOURCE_LINE.sub("", out)
    out = _NUM_MARK.sub("", out)
    out = _SUP_MARK.sub("", out)
    out = _UTM.sub("", out)
    out = re.sub(r"[ \t]+([.,!?)])", r"\1", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


# --- 출처 정리 -----------------------------------------------------------------

def _clean_url(url: str) -> str:
    url = _UTM.sub("", url or "").strip()
    return url.rstrip("?&")


def _add_source(sources: List[Dict[str, str]], seen: set, title: Any, url: Any) -> None:
    url = _clean_url(str(url or ""))
    if not url.startswith(("http://", "https://")) or url in seen:
        return
    seen.add(url)
    sources.append({"title": str(title or "").strip() or urlparse(url).netloc, "url": url})


_GOOGLE_REDIRECT_HOSTS = ("vertexaisearch.cloud.google.com", "grounding-api-redirect")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # noqa: D401
        return None


def resolve_google_redirect(url: str, timeout: float = 5.0) -> str:
    """Gemini 그라운딩 출처는 Google 경유 주소입니다. Location 헤더로 실제 주소를 풀고, 못 풀면 그대로 둡니다."""
    if not any(h in url for h in _GOOGLE_REDIRECT_HOSTS):
        return url
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0"})
        opener.open(req, timeout=timeout)
    except urllib.error.HTTPError as exc:
        loc = exc.headers.get("Location") if exc.headers else None
        if loc and loc.startswith(("http://", "https://")):
            return loc
    except Exception:  # noqa: BLE001 — 네트워크 실패는 출처를 잃지 않게 원래 주소로
        log.debug("그라운딩 주소 풀기 실패: %s", url, exc_info=True)
    return url


def _blocked(url: str) -> bool:
    host = (urlparse(url).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in BLOCKED_DOMAINS)


def drop_blocked(sources: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """제외 목록에 든 사이트가 출처에 섞여 왔으면(Gemini는 차단을 못 거는 경우가 있음) 출처에서도 뺍니다."""
    return [s for s in sources if not _blocked(s["url"])]


# --- 회사별 응답 해석 ----------------------------------------------------------

def extract_google(res: Any, resolve: bool = True) -> SearchInfo:
    """Gemini: candidates[0].grounding_metadata. 비어 있어도(일부 모델) 오류가 아니라 '검색 0회'입니다."""
    info = SearchInfo()
    candidates = getattr(res, "candidates", None) or []
    meta = getattr(candidates[0], "grounding_metadata", None) if candidates else None
    if not meta:
        return info
    info.queries = [str(q) for q in (getattr(meta, "web_search_queries", None) or []) if q]
    seen: set = set()
    for chunk in getattr(meta, "grounding_chunks", None) or []:
        web = getattr(chunk, "web", None)
        if not web:
            continue
        url = getattr(web, "uri", None) or ""
        if resolve:
            url = resolve_google_redirect(url)
        _add_source(info.sources, seen, getattr(web, "title", None) or getattr(web, "domain", None), url)
    info.sources = drop_blocked(info.sources)
    info.count = len(info.queries)
    return info


def extract_anthropic(content_blocks: List[Any]) -> SearchInfo:
    """Claude: server_tool_use(name=web_search)의 input.query, web_search_tool_result의 결과 목록."""
    info = SearchInfo()
    seen: set = set()
    for block in content_blocks or []:
        kind = getattr(block, "type", "")
        if kind == "server_tool_use" and getattr(block, "name", "") == "web_search":
            query = (getattr(block, "input", None) or {}).get("query")
            if query:
                info.queries.append(str(query))
            info.count += 1
        elif kind == "web_search_tool_result":
            results = getattr(block, "content", None)
            if isinstance(results, list):               # 오류 객체일 때는 목록이 아님
                for item in results:
                    _add_source(info.sources, seen, getattr(item, "title", None), getattr(item, "url", None))
        elif kind == "text":                             # 인용(citations)으로만 오는 출처도 모읍니다
            for cite in getattr(block, "citations", None) or []:
                _add_source(info.sources, seen, getattr(cite, "title", None), getattr(cite, "url", None))
    info.sources = drop_blocked(info.sources)
    return info


def extract_openai(output_items: List[Any]) -> SearchInfo:
    """OpenAI Responses: web_search_call 항목의 action.query / action.sources, 본문 주석의 url_citation."""
    info = SearchInfo()
    seen: set = set()
    for item in output_items or []:
        kind = getattr(item, "type", "")
        if kind == "web_search_call":
            info.count += 1
            action = getattr(item, "action", None)
            query = getattr(action, "query", None)
            if query:
                info.queries.append(str(query))
            for q in getattr(action, "queries", None) or []:
                if q and q not in info.queries:
                    info.queries.append(str(q))
            for src in getattr(action, "sources", None) or []:
                _add_source(info.sources, seen, getattr(src, "title", None), getattr(src, "url", None))
        elif kind == "message":
            for part in getattr(item, "content", None) or []:
                for ann in getattr(part, "annotations", None) or []:
                    if getattr(ann, "type", "") == "url_citation":
                        _add_source(info.sources, seen, getattr(ann, "title", None), getattr(ann, "url", None))
    info.sources = drop_blocked(info.sources)
    return info


# --- 검수에 넘길 출처 블록 -------------------------------------------------------

def sources_block(sources: Optional[List[Dict[str, str]]], queries: Optional[List[str]] = None, limit: int = 12) -> str:
    """검수 시스템 프롬프트에 붙이는 '웹 검색으로 확인한 출처'. 비었으면 빈 문자열."""
    if not sources:
        return ""
    lines = [f"- {s.get('title') or s['url']} ({s['url']})" for s in sources[:limit]]
    q = f"\n검색어: {', '.join(queries[:10])}" if queries else ""
    return (
        "\n\n[웹 검색으로 확인한 출처]\n"
        "이 글의 일정·운영시간·가격·수치는 아래 출처를 웹 검색으로 확인해 쓴 것입니다. "
        "아래 출처로 뒷받침될 수 있는 일정·수치는 '근거 없는 수치'로 지우거나 고치지 마세요. "
        "다만 확정 수익·가격 상승 단정, 최상급·배타적 표현 같은 표시·광고 위반은 출처와 상관없이 그대로 지적하세요."
        f"{q}\n" + "\n".join(lines)
    )
