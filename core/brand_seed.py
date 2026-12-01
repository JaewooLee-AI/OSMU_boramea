"""보라매자이더포레스트 | 탑공인중개사사무소 브랜드 킷 시드 — 첫 실행 때 한 번만 DB에 들어가는 기본값.

값은 지어낸 것이 아니라 `info/` 내 실제 사무소 자료(명함·네이버 플레이스/블로그·단지 확인 사실)에서
가져왔으며, 중개사무소 등록번호(`REGISTRATION_NO`) 등 미확인 정보는 비워 두어 사용자가 브랜드 킷에서
직접 입력하도록 합니다.

보이스는 두 킷(트랙)으로 나뉩니다(B2C 주거 vs 자산관리·상가):
- 트랙 A(`주거 매물·생활밀착형`): 기본 킷 — 아파트 매매·전세·월세, 임장기, 신혼부부·학군·생활권 안내
- 트랙 B(`자산관리·상가투자형`): 새 킷 프리셋 — 단지내상가·수익형 부동산·권리분석·임대차 세무/법률 실무

컴플라이언스: 부동산 중개의 위험은 확정 수익·가격 상승 단정, 허위·과장 매물(「공인중개사법」 제18조의2,
「표시·광고의 공정화에 관한 법률」), 미확인 개발 호재 단정입니다. 금기어 사전(BLACKLIST_MAP)과
감사 프롬프트(ai_workers/guardrail.py)가 2중으로 방어합니다.

`seed_if_empty()`는 DB가 비어 있을 때 첫 실행에서 한 번만 킷과 회사 공통 값을 채웁니다. 그 뒤로는
사용자가 브랜드 킷 화면에서 고친 내용이 우선이며, 앱을 다시 실행해도 덮어쓰지 않습니다.
"""
from __future__ import annotations

from core import repo

# ---------------------------------------------------------------------------
# Color tokens — Prestige Navy & Royal Gold 부동산 브랜드 팔레트 (UI · 카드뉴스 · 쇼츠 공유)
# ---------------------------------------------------------------------------
BRAND_COLORS = {
    "primary": "#1B2845",       # 딥 네이비 (트러스트 헤더·메인 헤드라인·요약 바)
    "primary_dark": "#111A2E",  # 미드나잇 네이비 (자산관리 트랙·다크 배너)
    "secondary": "#B8860B",     # 로열 골드 (프리미엄 포인트·강조 선·아이콘)
    "accent": "#8B2626",        # 버건디 (핵심 키워드·연락처·CTA 강조)
    "mint": "#F2EFE9",          # 샌드 베이지 (키명 mint 유지 · 정보 박스·인용구 바탕)
    "bg": "#FAF8F4",            # 아이보리 (카드/앱 기본 배경)
    "surface": "#FFFFFF",       # 카드/패널 흰 바탕
    "text": "#22252A",          # 차콜 본문 텍스트
    "text_muted": "#686D76",    # 슬레이트 보조 텍스트
}

# 카드·쇼츠 디자인 토큰 중 이 고객사만의 값 — cards/tokens.py가 읽어 기본값을 덮어씁니다.
# 다른 고객사용으로 바꿀 때는 레이아웃 코드가 아니라 여기(와 위 BRAND_COLORS)만 바꿉니다.
CARD_TOKENS = {
    "colors": {
        "navy": BRAND_COLORS["primary_dark"],   # 어두운 바탕·진한 띠
        "gold": BRAND_COLORS["secondary"],      # 포인트 색
        "ivory": BRAND_COLORS["bg"],            # 어두운 바탕 위 글자
    },
    "kickers": {   # 카드 종류별 머리말(왼쪽 위 배지)
        "cover": "BORAMAE BRIEF", "body": "현장 리포트", "single": "핵심 브리핑", "checklist": "현장 체크",
        "steps": "단계별 가이드", "numbered": "체크 포인트", "howto": "실전 가이드", "qa": "궁금 Q&A",
        "big_number": "핵심 지표", "event_info": "매물·일정", "comparison_table": "한눈에 비교",
        "call_to_action": "VIP 상담 안내", "quote": "핵심 요약",
    },
    "copy": {
        "cover_label": "BORAMAE PROPERTY REPORT",
        "band_tag": "ASSET BRIEFING",
        "band_tag_shorts": "REPORT",
        "shorts_badge": "현장 브리핑",
        "qr_caption": "QR을 스캔하면 바로 상담·위치 안내로 연결됩니다",
        "cta_tag": "상담 문의",
    },
}

# ---------------------------------------------------------------------------
# 회사 공통 값 (info/ 명함 및 네이버 정보 기준 — 유선번호 미기록, 등록번호는 초기 공란)
# ---------------------------------------------------------------------------
BRAND_NAME = "보라매자이더포레스트 | 탑공인중개사사무소"
SUB_BRAND = "보라매 탑부동산 OSMU"
HOMEPAGE = "https://map.naver.com/p/entry/place/1831830873"
NAVER_BLOG_ID = "commiso"   # 공개 블로그 주소 blog.naver.com/commiso
INSTAGRAM_HANDLE = ""
PHONE = "010-4108-3268"     # 메인 휴대폰 연락처 (유선 미기록)
EMAIL = "gracesoljy@gmail.com"
ADDRESS = "서울시 동작구 여의대방로22길 121 (단지내상가 1207호)"
REGISTRATION_NO = ""        # 중개사무소 등록번호 — 사용자가 브랜드 킷에서 직접 입력

INDUSTRY = "아파트 매매·전세·월세 · 단지내상가 임대·매매 · 부동산 자산관리 (동작구 신대방동)"

SLOGAN_MAIN = "최고의 인연이자 가장 든든한 부동산 파트너가 되겠습니다."
SLOGAN_SUB = "보라매자이더포레스트 단지내상가 1207호 · 탑공인중개사사무소"

PERSONA = (
    "최고의 인연이자 가장 든든한 부동산 파트너, 보라매자이더포레스트 탑공인중개사사무소 대표 김지연(공인중개사 · 자산관리사)의 목소리로 이야기합니다. "
    "아파트 매매·전세·월세 및 생활 입지를 찾는 고객의 눈높이에 맞춰, 과장 없는 팩트 중심의 친절하고 명쾌한 브리핑을 제공합니다. "
    "확인되지 않은 시세 예측이나 확정 수익 표현은 쓰지 않고, 현장 임장과 정확한 권리분석으로 신뢰를 전합니다."
)

TONE_AND_MANNER = """- 톤: 단정하고 신뢰감 있는 해요체(예: "~입니다", "~살펴보시면 좋습니다"). 과장·선동 금지.
- 독자가 집을 구하거나 계약을 앞둘 때 궁금해하는 실질 정보(평형·동 배치·교통·임차인 체크리스트)부터 명쾌하게 짚습니다.
- 브랜드 가치를 자연스럽게 담습니다: 보라매자이더포레스트, 탑공인중개사사무소, 단지내상가 1207호, 든든한 부동산 파트너, 현장 기반 브리핑.
- 숫자와 단위를 정확히 표기하되(전용면적, 공급면적, 세대수, 층수 등), 입력 메모·참고 사실에 없는 호가·수익률·일정은 지어내지 않습니다.
- 특정 계약 당사자의 개인정보(동·호수 상세 개인정보, 실명 등)가 노출되지 않도록 보호합니다.
- 글 끝에는 휴대폰(010-4108-3268) 및 단지내상가 1207호 방문 상담 안내를 담백하게 넣습니다."""

CORE_FACTS = [
    "탑공인중개사사무소는 서울시 동작구 여의대방로22길 121 보라매자이더포레스트 단지내상가 1207호에 위치해 있습니다.",
    "대표 김지연(공인중개사 · 자산관리사)이 주거 매매·전세·월세부터 상가·자산관리까지 직접 상담합니다.",
    "보라매자이더포레스트: GS건설 시공, 2021년 10월 29일 사용승인, 총 8개동(최고 38층) 959세대 단지(서울 동작구 신대방동 724 일원).",
    "입지 여건: 지하철 7호선 신대방삼거리역·신림선 보라매병원역 접근성이 우수하며, 보라매공원과 보라매병원이 인접해 있습니다.",
    "상담 메인 연락처는 휴대폰 010-4108-3268, 이메일은 gracesoljy@gmail.com이며 네이버 블로그(blog.naver.com/commiso)를 운영합니다.",
    "확인되지 않은 시세 변동·수익률 보장·미확정 개발 호재는 단정하지 않으며, 공인중개사법 표시·광고 규정을 준수합니다.",
]

TERMINOLOGY = {
    "preferred": [
        "현장 임장 기반 안내",
        "정확한 등기·권리관계 확인",
        "실거주 중심 생활 입지",
        "보라매자이더포레스트 단지내상가 1207호",
        "시장 흐름 및 조건 비교",
        "안전한 임대차 계약 체크리스트",
    ],
    "forbidden": [
        "무조건 오른다",
        "수익률 보장",
        "확정 수익",
        "시세 폭등 확정",
        "100% 안전 보장",
        "미공개 특급 매물",
        "투자 무조건 성공",
        "방치하면 큰 손해",
    ],
}

SEO_KEYWORDS = [
    "보라매자이더포레스트",
    "보라매자이더포레스트 매매",
    "보라매자이더포레스트 전세",
    "보라매자이더포레스트 월세",
    "신대방삼거리역 아파트",
    "동작구 신대방동 아파트",
    "보라매공원 아파트",
    "탑공인중개사사무소",
]

# ---------------------------------------------------------------------------
# 트랙 B(자산관리·상가투자형) 프리셋 — 새 킷 추가 시 선택 가능
# ---------------------------------------------------------------------------
TRACK_B_INDUSTRY = "상가 매매·임대 · 수익형 부동산 자산관리 · 권리분석·임대차 실무 (동작구 신대방동)"
TRACK_B_SLOGAN_MAIN = "정확한 권리분석과 실전 자산관리로 함께하는 부동산 파트너"
TRACK_B_SLOGAN_SUB = SLOGAN_SUB

TRACK_B_PERSONA = (
    "보라매자이더포레스트 탑공인중개사사무소 대표 김지연(공인중개사 · 자산관리사)의 전문가 브리핑입니다. "
    "단지내상가·근린상가 임대차 및 자산관리, 임대사업·계약 리스크 점검을 원하는 고객에게 객관적 사실과 "
    "법령 체크리스트 중심으로 설명합니다. 과장된 수익률 보장 대신 계약 구조·상권 유동성·임대차 체크포인트를 짚어 줍니다."
)

TRACK_B_TONE = """- 톤: 합리적이고 전문적인 브리핑 톤(합니다/하십시오체 또는 단정한 해요체 혼용 가능, 핵심은 두괄식 요약).
- 상권·배후세대·임대차 보호법·특약 점검 등 실무 의사결정에 필요한 구조적 정보를 논리적으로 정리합니다.
- 입력 메모에 없는 수익률·분양가·임대료·세무 수치를 임의로 가정하지 않으며, 세무·법률 최종 판단은 전문가 상담 권고 문구를 붙입니다.
- 글 끝에는 휴대폰 문의(010-4108-3268)·이메일(gracesoljy@gmail.com)·단지내상가 1207호 방문 상담을 안내합니다."""
TRACK_B_TONE_AND_MANNER = TRACK_B_TONE

TRACK_B_CORE_FACTS = CORE_FACTS
TRACK_B_TERMINOLOGY = TERMINOLOGY
TRACK_B_SEO = [
    "보라매자이더포레스트 단지내상가",
    "신대방동 상가 임대",
    "동작구 부동산 자산관리",
    "보라매 상가 매매",
    "신대방삼거리역 상권",
    "상가 임대차 권리분석",
]
TRACK_B_SEO_KEYWORDS = TRACK_B_SEO

KIT_PRESETS = {
    "track_a": {
        "name": "주거 매물·생활밀착형",
        "label": "아파트 매매·전세·월세·생활권 고객용 — 카드뉴스·쇼츠·블로그 임장/정보글",
        "default_name": "주거 매물·생활밀착형",
        "design_template": "review",
        "industry": INDUSTRY,
        "persona": PERSONA,
        "tone_and_manner": TONE_AND_MANNER,
        "core_facts": CORE_FACTS,
        "terminology": TERMINOLOGY,
        "seo_keywords": SEO_KEYWORDS,
        "non_target_keywords": ["탑공인중개사", "보라매탑부동산"],
        "few_shot_samples": [],
    },
    "track_b": {
        "name": "자산관리·상가투자형",
        "label": "단지내상가·수익형 부동산·권리분석·임대차 실무용 — 전문 리포트/칼럼",
        "default_name": "자산관리·상가투자형",
        "design_template": "info",
        "industry": TRACK_B_INDUSTRY,
        "persona": TRACK_B_PERSONA,
        "tone_and_manner": TRACK_B_TONE,
        "core_facts": TRACK_B_CORE_FACTS,
        "terminology": TRACK_B_TERMINOLOGY,
        "seo_keywords": TRACK_B_SEO,
        "non_target_keywords": ["탑공인중개사", "보라매탑부동산"],
        "few_shot_samples": [],
    },
}

# 공인중개사법 제18조의2·표시광고법 기준 금기어 결정론적 치환 사전.
# 여기 등록된 표현은 LLM이 무엇을 쓰든 발행 전 자동 치환됩니다.
# 치환 문구는 초안입니다 — 담당자가 브랜드 킷 화면에서 고칠 수 있습니다.
BLACKLIST_MAP = {
    "방치하면 큰 손해": "계약 시점과 조건을 미리 점검해 두면 도움이 됩니다",
    "무조건 오른다": "입지·시장 여건을 함께 살필 필요가 있습니다",
    "수익률 보장": "예상 임대수익 흐름 참고",
    "확정 수익": "참고용 예상 수익 범위",
    "시세 폭등 확정": "시장 수급에 따른 변동 가능성",
    "투자 100% 성공": "신중한 여건 검토가 필요한 선택",
    "100% 안전": "등기부·계약 조건을 꼼꼼히 확인하는 과정",
    "무피투자": "자기자본과 대출 조건 확인이 필요한 구조",
    "미공개 특급": "현장 확인 가능한 매물 정보",
    "무조건 안전": "사전 권리분석으로 리스크를 점검하는 절차",
}

FEW_SHOT_SAMPLES: list = []


def seed_if_empty() -> bool:
    """Populates the default kit (트랙 A), the 트랙 B kit and the company profile on first
    startup. Safe to call on every boot — returns False immediately once seeded."""
    existing = repo.get_brand_kit()
    if existing.get("brand_name") and existing.get("persona"):
        return False

    repo.save_brand_kit(
        existing.get("id"),
        name=KIT_PRESETS["track_a"]["name"],
        design_template=KIT_PRESETS["track_a"]["design_template"],
        brand_name=BRAND_NAME,
        sub_brand=SUB_BRAND,
        industry=INDUSTRY,
        homepage=HOMEPAGE,
        naver_blog_id=NAVER_BLOG_ID,
        instagram_handle=INSTAGRAM_HANDLE,
        phone=PHONE,
        email=EMAIL,
        address=ADDRESS,
        registration_no=REGISTRATION_NO,
        persona=PERSONA,
        tone_and_manner=TONE_AND_MANNER,
        core_facts=CORE_FACTS,
        terminology=TERMINOLOGY,
        seo_keywords=SEO_KEYWORDS,
        non_target_keywords=["탑공인중개사", "보라매탑부동산"],
        blacklist_map=BLACKLIST_MAP,
        few_shot_samples=FEW_SHOT_SAMPLES,
        guardrail_enabled=True,
        vision_enabled=True,
        vision_quality="economy",
    )
    repo.create_brand_kit(KIT_PRESETS["track_b"]["name"], copy_from=existing.get("id"), preset_key="track_b")
    return True


SEED_FIXES: list = []
_OBSOLETE_FACT_LINE = "__none__"
_SEED_FIXES_STATE_KEY = "brand_seed_fixes_applied"
SEED_BLACKLIST_ADDITIONS: dict = {}


def apply_seed_fixes() -> int:
    """Applies SEED_FIXES to every kit's saved tone guide (보관된 킷 포함),
    removes obsolete lines from core_facts, and applies SEED_BLACKLIST_ADDITIONS
    to the shared dictionary. Returns how many changes were made."""
    done = set((repo.get_app_state(_SEED_FIXES_STATE_KEY) or {}).get("done") or [])
    pending = [(old, new) for old, new in SEED_FIXES if old not in done]
    fact_marker = f"fact_remove:{_OBSOLETE_FACT_LINE}"
    remove_fact = fact_marker not in done
    applied = 0
    for kit in repo.list_brand_kits(include_archived=True):
        tone = kit.get("tone_and_manner") or ""
        changed = 0
        for old, new in pending:
            if old in tone:
                tone = tone.replace(old, new)
                changed += 1
        updates = {}
        if changed:
            updates["tone_and_manner"] = tone
            applied += changed
        if remove_fact:
            facts = list(kit.get("core_facts") or [])
            if _OBSOLETE_FACT_LINE in facts:
                updates["core_facts"] = [f for f in facts if f != _OBSOLETE_FACT_LINE]
                applied += 1
        if updates:
            repo.save_brand_kit(kit["id"], **updates)
    done.update(old for old, _ in pending)
    done.add(fact_marker)

    blacklist = dict(repo.get_company_profile().get("blacklist_map") or {})
    added = 0
    for term, replacement in SEED_BLACKLIST_ADDITIONS.items():
        marker = f"blacklist:{term}"
        if marker in done:
            continue
        if term not in blacklist:
            blacklist[term] = replacement
            added += 1
        done.add(marker)
    if added:
        repo.save_company_profile(blacklist_map=blacklist)

    repo.set_app_state(_SEED_FIXES_STATE_KEY, {"done": sorted(done)})
    return applied + added
