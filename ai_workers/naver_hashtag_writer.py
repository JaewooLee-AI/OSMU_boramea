"""Naver Blog hashtag generator.

Naver's [발행] popup tag field just wants a flat list of search keywords —
no caption, no character limit, no hook — which makes this the simplest of
the three hashtag writers (compare instagram_caption_writer.py, which needs
a hook+caption, and x_thread_writer.py, which needs a whole thread).

Used by the single unified pipeline (ai_workers/content_writer.py). The
발행 popup itself can't be driven by Playwright, so pages/05_naver_publish.py
just displays these for the marketer to copy/paste at publish time.
"""
from __future__ import annotations

import json
import re

from ai_workers.multi_llm_router import generate_text

HASHTAG_SYSTEM_PROMPT = (
    "당신은 네이버 블로그 SEO 전문가입니다. 아래 블로그 글의 제목과 본문을 분석해서, "
    "네이버 블로그 [발행] 팝업의 태그 입력란에 등록할 검색 노출용 해시태그를 7~12개 "
    "추천하세요. 다음 네 층을 골고루 섞으세요: ①브랜드·단지(보라매자이더포레스트, 탑공인중개사 등) "
    "②지역·매물유형(예: 동작구아파트, 신대방동전세, 신대방동상가) "
    "③이 글의 구체적 주제·평형·생활권(예: 84타입, 단지내상가, 신대방삼거리역) "
    "④수요층·실무 키워드(예: 신혼부부전세, 보라매공원생활권, 전세권리분석). "
    "실제 검색에 쓰일 법한 구체적인 단어를 우선하고, 본문에 없는 확정 호재·미확인 가격은 넣지 마세요. "
    "반드시 아래 JSON 형식으로만 응답하고 다른 설명은 포함하지 마세요:\n"
    '{"hashtags": ["#태그1", "#태그2", ...]}'
)


# 더는 맞지 않는 태그 — 프롬프트에서 막아도 모델이 쓰면 여기서 걸러 냅니다.
# 지금은 비어 있습니다(이전 고객사 값은 지움). 이 블로그에서 뺄 태그가 생기면 여기에 넣습니다.
STALE_TAGS: tuple = ()


def write_naver_hashtags(title: str, content: str, target_keywords: list[str], vendor: str,
                         known_tags: list[str] | None = None) -> list[str]:
    """Returns a list of "#tag" strings. Best-effort — callers must not let a
    failure here fail the whole draft, since these are a copy/paste aid for
    the publish popup, not the post body itself.

    Only this post's targets are offered, never the brand's whole pool: shown
    the pool 'for reference', the model tagged a special-class art lesson
    #DIY키트 #업사이클링키트, and a brand whose pool leads with 답례품 got
    gift tags on posts that never mention a gift.
    """
    keyword_hint = (
        f"\n\n[이 글이 다루는 검색 키워드 - 태그에 포함] {', '.join(target_keywords)}"
        if target_keywords else ""
    )
    known = [t for t in (known_tags or []) if not any(x in t for x in STALE_TAGS)][:20]
    if known:   # 예전에 쓴 태그 중 이 글에 맞는 것을 우선 — 같은 주제가 같은 태그로 모이게
        keyword_hint += f"\n\n[이 블로그가 예전에 쓴 태그 — 글에 맞는 것은 우선 사용] {', '.join(known)}"
    prompt = f"[제목]\n{title}\n\n[본문]\n{content[:3000]}{keyword_hint}"
    raw = generate_text(vendor=vendor, prompt=prompt, system=HASHTAG_SYSTEM_PROMPT, max_tokens=400, note="naver-hashtags")
    try:
        cleaned = re.sub(r"```json\s*|```\s*$", "", raw.strip())
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        parsed = json.loads(match.group(0)) if match else {}
        tags = parsed.get("hashtags") or []
        tags = [t if str(t).startswith("#") else f"#{t}" for t in tags]
        return [t for t in tags if not any(stale in t for stale in STALE_TAGS)]
    except Exception:
        return []
