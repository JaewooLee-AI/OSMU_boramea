"""블로그 분석을 바탕으로 한 제안 — 시즌 주제, 긴 꼬리 키워드 후보.

시즌 주제는 보라매자이더포레스트·신대방동 부동산 시장의 계절별 이사·학군·세무·임대차 흐름에서 뽑은
**주제 제안**일 뿐이며, 구체적 시세·날짜·계약 조건은 담당자가 실제 확인한 값으로 채워야 합니다.
"""
from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

from core import blog_feed

# 월 → [(주제, 글 유형, 메모 시작 문구)]
SEASON_TOPICS: Dict[int, List[tuple]] = {
    1: [("연초 전세·매매 계약 전 권리분석 체크리스트", "column", "새해 전·월세 및 매매 계약을 앞두고 등기부등본과 특약을 점검하는 요령을 정리합니다."),
        ("연초 보라매자이더포레스트 생활권 브리핑", "notice", "새해 기준 단지 생활·방문 상담 일정을 안내합니다. (확인된 운영·매물 정보를 채우세요)")],
    2: [("봄 이사철·새 학기 앞두고 체크할 생활권", "column", "신학기 전 이사를 준비할 때 학군·교통·보라매공원 접근성을 살피는 포인트를 다룹니다.")],
    3: [("봄 이사 성수기 전세·반전세·월세 조건 비교", "column", "봄 이사철 임대차 계약 시 전세와 반전세·월세 전환 기준과 보증보험 확인 사항을 안내합니다."),
        ("보라매자이더포레스트 봄 단지 임장기", "review", "신대방삼거리역·보라매공원 동선과 단지 내 조경·편의시설 현장 임장 기록입니다. (현장 내용을 채우세요)")],
    4: [("상가 임대차·창업 전 업종 및 배후세대 체크", "column", "단지내상가 및 신대방동 상가 임대 시 배후 수요와 계약서 확인 포인트를 정리합니다.")],
    5: [("종합소득세 시즌·임대사업 및 보유세 기본 체크", "column", "5월 세무 시즌을 맞아 임대소득·필요경비 확인 시 전문가와 점검할 기본 항목을 정리합니다.")],
    6: [("상반기 보라매 생활권 점검 및 여름철 주택 관리", "review", "단지내상가와 주거 단지의 상반기 생활 인프라 현황을 정리합니다. (현장 내용을 채우세요)"),
        ("전세보증보험·확정일자·전입신고 필수 절차", "column", "임차인의 보증금 보호를 위한 핵심 법적 절차 3가지를 알기 쉽게 안내합니다.")],
    7: [("여름 방학·하반기 이사 계획 세우기", "notice", "여름철 입주·방문 상담 안내입니다. (확인된 상담·현장 일정을 채우세요)")],
    8: [("2학기 대비 신혼부부·가족 단위 전월세 체크", "review", "실거주 관점에서 본 보라매자이더포레스트 생활 편의와 교통 여건을 정리합니다. (현장 내용을 채우세요)")],
    9: [("가을 이사 성수기 매물 비교·임장 팁", "column", "가을 이사철 매물 방문 시 일조량·동 간격·주차·관리비를 체크하는 방법을 소개합니다."),
        ("명절 전후 잔금·계약 일정 조율 체크리스트", "notice", "연휴 전후 방문 상담 및 계약 진행 시 일정 점검 사항을 안내합니다.")],
    10: [("가을 보라매공원 단풍과 단지 주거 환경 임장", "review", "보라매공원 도보 생활권과 단지내상가 1207호 주변 현장 안내입니다. (현장 내용을 채우세요)"),
         ("상가 권리금·원상복구 특약 실무 포인트", "column", "상가 임대차 계약 시 추후 분쟁을 줄이는 특약 점검 방법을 정리합니다.")],
    11: [("전세 재계약·갱신청구권 행사 전 확인할 3가지", "column", "계약 만기를 앞두고 묵시적 갱신·계약갱신요구권·조건 변경 시 확인 사항을 다룹니다.")],
    12: [("연말 연초 이사·잔금 준비 및 부동산 체크", "column", "연말 정산과 연초 입주 일정을 앞둔 실수요자를 위한 계약 체크리스트입니다."),
         ("연말·신년 방문 상담 안내", "notice", "연말연시 탑공인중개사사무소 상담 시간 및 사전 예약 안내입니다. (일정을 채우세요)")],
}

# 지역·수요·주제를 조합한 긴 꼬리 키워드 틀
LONGTAIL_TOPICS = [
    "보라매자이더포레스트 전세",
    "신대방삼거리역 아파트",
    "보라매공원 아파트 매매",
    "동작구 신혼부부 전세",
    "단지내상가 임대",
    "전세 재계약 체크리스트",
]


def season_suggestions(posts: List[Dict], today: Optional[date] = None, limit: int = 4) -> List[Dict]:
    """이번 달·다음 달 주제 제안. 최근 1년 안에 비슷한 글이 있으면 `similar`에 그 글을 담습니다(중복 주의)."""
    today = today or date.today()
    nxt = today.month % 12 + 1
    recent = [p for p in posts if blog_feed._days(p.get("date"), today) is not None and blog_feed._days(p["date"], today) <= 365]
    out = []
    for month, tag in ((today.month, "이번 달"), (nxt, "다음 달")):
        for topic, ptype, memo in SEASON_TOPICS.get(month, []):
            sim = blog_feed.related(topic, recent, limit=1)
            out.append({"when": tag, "month": month, "topic": topic, "post_type": ptype, "memo": memo,
                        "similar": sim[0] if sim else None})
    return out[:limit] if limit else out


def longtail_seeds(brand_kit: Optional[dict], posts: List[Dict], limit: int = 20) -> List[str]:
    """키워드 점검 후보: 킷의 SEO 키워드 + 지역 × 주요 부동산 주제 + 자주 쓴 태그."""
    seeds: List[str] = []
    seeds += [k for k in (brand_kit or {}).get("seo_keywords", [])]
    region = "동작구 신대방동"
    seeds += [t if ("동작" in t or "신대방" in t or "보라매" in t) else f"{region} {t}" for t in LONGTAIL_TOPICS]
    seeds += [t.lstrip("#") for t in blog_feed.tag_dictionary(posts, 10)]
    out, seen = [], set()
    for s in seeds:
        key = s.replace(" ", "")
        if s and key not in seen and key not in ("온자람", "탑공인중개사", "보라매탑부동산"):
            seen.add(key)
            out.append(s)
    return out[:limit]


def unused_seeds(seeds: List[str], posts: List[Dict]) -> List[str]:
    """아직 태그·제목에 쓴 적 없는 후보(공략할 빈자리)."""
    used = " ".join(p.get("title", "") + " " + " ".join(p.get("tags", [])) for p in posts).replace(" ", "")
    return [s for s in seeds if s.replace(" ", "") not in used]


def measure(seeds: List[str], limit: int = 12) -> Dict:
    """네이버 키워드 측정(선택 기능)이 켜져 있을 때만 후보를 측정합니다. 꺼져 있으면 이유를 돌려줍니다."""
    from ai_workers import keyword_research as kr
    if not kr.enabled() or kr.level() < 1:
        return {"ok": False, "rows": [], "note": "설정 → 🔍 네이버 API에서 키워드 측정을 켜고 키를 넣으면 검색량·경쟁도를 볼 수 있습니다."}
    try:
        rows = kr.rank_keywords(seeds[:limit], include_trend=False)
    except Exception as exc:  # noqa: BLE001 — 네트워크·키 오류는 화면에서 안내
        return {"ok": False, "rows": [], "note": f"측정하지 못했습니다: {exc}"}
    return {"ok": True, "rows": rows, "note": ""}
