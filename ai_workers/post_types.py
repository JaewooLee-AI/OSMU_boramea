"""글 유형 — 보라매자이더포레스트 | 탑공인중개사사무소 블로그·OSMU용 3가지 틀.

유형은 크게 세 종류입니다(단지·현장 임장기 `review`, 부동산·생활권 칼럼 `column`, 매물·단지 소식 안내 `notice`).
세 종류 모두 브랜드 인사로 시작하고, 번호 소제목으로 나뉘고, 휴대폰·위치(선택: 중개사무소 등록번호) 푸터로 끝납니다.

글 유형은 글마다 고르는 선택값입니다(`campaigns.post_type`). 비워 두면 구조를 지정하지 않고,
푸터도 붙이지 않습니다. 연락처·위치·등록번호는 브랜드 킷 값만 씁니다(지어내지 않음).
"""
from __future__ import annotations

from typing import Dict, List

AUTO = ""

TYPES: Dict[str, dict] = {
    "review": {
        "label": "📸 단지·현장 임장기",
        "caption": "단지 내외부, 동 배치, 주변 공원·교통·상가 등 현장 임장 기록. 인사 → 개요 → 번호 소제목 3~4개 → 맺음.",
        "title_hint": "제목은 `[보라매 임장]` 또는 `[현장 브리핑]` 같은 대괄호 말머리로 시작하고, 단지명과 지역·생활권 키워드(예: 신대방동 보라매자이더포레스트) 하나를 담으세요.",
        "structure": (
            "이 글은 '단지·현장 임장기'입니다. 다음 틀로 쓰세요.\n"
            "1) 첫 문장은 인사: '{greeting}'\n"
            "2) 이어서 한 문단으로 개요(어느 단지/구역·무엇을 중점적으로 살폈는지)를 씁니다. 면적·세대수·날짜는 메모와 [검증된 사실]에 있는 것만 씁니다.\n"
            "3) 본문은 '1. 소제목', '2. 소제목'처럼 번호를 붙인 소제목 3~4개로 나눕니다. 흐름은 교통·입지 동선 → 단지 환경·평형/시설 특징 → 실거주·수요 관점 체크포인트 순서입니다.\n"
            "4) 마지막은 방문·전화 상담을 부담 없이 안내하는 한두 문장으로 맺습니다. 전화번호·주소는 본문에 중복 기재하지 마세요(글 끝에 자동으로 붙습니다)."
        ),
    },
    "column": {
        "label": "📝 부동산·생활권 칼럼",
        "caption": "임대차 체크리스트, 권리분석, 생활권·상권 정보 칼럼. 인사 → 공감 서론 → 번호 소제목 3개 → 체크 포인트 → 맺음.",
        "title_hint": "제목은 독자의 주거·계약 고민을 담은 문장에 지역·부동산 키워드(예: 동작구 전세 체크리스트) 하나를 넣고, 대괄호 말머리는 `[동작구 부동산]`처럼 키워드로 쓰세요.",
        "structure": (
            "이 글은 '부동산·생활권 칼럼'입니다. 다음 틀로 쓰세요.\n"
            "1) 첫 문장은 인사: '{greeting}'\n"
            "2) 독자가 매매·임대차 계약을 앞두고 흔히 헷갈려 하는 궁금증에 공감하는 서론으로 시작합니다.\n"
            "3) 본문은 번호 소제목 3개로 나눕니다: 왜 중요한지(배경·구조) → 계약 전 꼭 확인할 핵심 기준 → 실전 체크 포인트.\n"
            "4) 개별 고객의 동·호수·개인 사정이나 확인되지 않은 시세 예측·수익률 보장은 쓰지 말고, 마지막 한 문장으로 방문 상담을 안내하세요."
        ),
    },
    "notice": {
        "label": "📣 매물·단지 소식 안내",
        "caption": "단지 소식, 방문 상담 예약, 상가·주거 안내. 요약 → 확인 조건·위치·방법 → 문의.",
        "title_hint": "제목은 `[안내]`, `[소식]` 같은 말머리로 시작하고, 핵심 내용과 단지·지역이 한눈에 보이게 쓰세요.",
        "structure": (
            "이 글은 '매물·단지 소식 안내'입니다. 다음 틀로 쓰세요.\n"
            "1) 첫 문장은 인사: '{greeting}'\n"
            "2) 무엇을 안내하는지 한두 문장으로 먼저 요약합니다.\n"
            "3) 면적·위치·입주/이용 조건·상담 절차처럼 독자가 알아야 할 사실을 번호 소제목이나 항목으로 정리합니다. "
            "메모·안내 정보에 없는 가격·조건은 쓰지 말고 비워 둡니다.\n"
            "4) 마지막은 사전 문의·방문 예약을 안내하는 한 문장으로 맺습니다."
        ),
    },
}

ORDER: List[str] = list(TYPES)

SAFETY = (
    "[글쓰기 안전 규칙]\n"
    "- 고객·거주자의 신원이 특정될 수 있는 동·호수, 실명, 개인 연락처, 사생활 정보는 절대 쓰지 마세요.\n"
    "- '무조건 오른다', '수익률 보장', '확정 수익', '시세 폭등 확정', '100% 안전' 등 미래 수익이나 가격 상승을 단정하는 표현은 쓰지 마세요.\n"
    "- 메모나 [검증된 사실]에 없는 호가·임대료·관리비·준공일·중개사무소 등록번호·유선전화번호를 임의로 지어내지 마세요."
)


def normalize(key: str | None) -> str:
    return key if key in TYPES else AUTO


def label_of(key: str | None) -> str:
    return TYPES[key]["label"] if key in TYPES else "자동 (구조를 정하지 않음)"


def greeting(brand_kit: dict | None, key: str) -> str:
    name = ((brand_kit or {}).get("brand_name") or "").strip() or "탑공인중개사사무소"
    if key == "review":
        return f"안녕하세요, 최고의 인연이자 가장 든든한 부동산 파트너 {name}입니다."
    return f"안녕하세요, 든든한 부동산 파트너 {name}입니다."


def structure_block(key: str | None, brand_kit: dict | None = None) -> List[str]:
    """초안 시스템 프롬프트에 붙일 구조 지시. 유형이 없으면 빈 목록."""
    key = normalize(key)
    if not key:
        return []
    return [TYPES[key]["structure"].format(greeting=greeting(brand_kit, key)), SAFETY]


def title_hint(key: str | None) -> str:
    key = normalize(key)
    return TYPES[key]["title_hint"] if key else ""


def footer_text(brand_kit: dict | None) -> str:
    """문의 푸터. 킷의 휴대폰·위치·중개사무소 등록번호(입력 시)만 씁니다."""
    kit = brand_kit or {}
    lines = []
    if (kit.get("phone") or "").strip():
        lines.append(f"휴대폰: {kit['phone'].strip()}")
    if (kit.get("address") or "").strip():
        lines.append(f"위치: {kit['address'].strip()}")
    if (kit.get("registration_no") or "").strip():
        lines.append(f"등록번호: {kit['registration_no'].strip()}")
    if not lines:
        return ""
    return "📞 매물·자산관리 상담 문의\n" + "\n".join(lines)


def apply_footer(content: str, brand_kit: dict | None, key: str | None) -> str:
    """글 유형이 있으면 본문 끝에 문의 푸터를 붙입니다. 이미 전화번호가 끝부분에 있으면 다시 붙이지 않습니다."""
    if not normalize(key):
        return content
    footer = footer_text(brand_kit)
    if not footer:
        return content
    phone = ((brand_kit or {}).get("phone") or "").strip()
    if phone and phone in (content or "")[-400:]:
        return content
    return f"{(content or '').rstrip()}\n\n{footer}"
