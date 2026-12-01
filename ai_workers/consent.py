"""발행 전 동의 점검 — 현장 임장·매물 후기에는 건물 내외부 사진, 주민·고객 방문 모습, 차량 번호판 등이 들어갈 수 있습니다.

앱은 사진 속 개인정보 노출 여부를 자동으로 판별할 수 없으므로 '동의·비식별 처리'를 사람이 확인하게 합니다.
현장 임장기이고 사진이 있으면 세 가지를 모두 체크해야 [게시]가 켜집니다(체크 기록은 글에 저장).
사진 설명에 사람이나 개인정보 단서가 있으면 해당 사진 수를 알려 줍니다. 칼럼·안내 글은 점검하지 않습니다.
"""
from __future__ import annotations

from typing import Dict, List, Tuple

ITEMS: List[Tuple[str, str]] = [
    ("faces", "사진 속 인물·거주자의 얼굴이나 차량번호·동호수는 동의를 받았거나 가렸습니다."),
    ("org", "상가·단지·시설 상호를 글에 쓰는 것에 문제가 없음을 확인했습니다."),
    ("quotes", "고객·임차인 상담 후기는 누구인지 알 수 없게(익명) 썼습니다."),
]
KEYS = [k for k, _ in ITEMS]

PEOPLE_WORDS = ("얼굴", "인물", "사람", "사람들", "거주자", "임차인", "고객", "방문자", "번호판", "차량")


def photo_flags(captions: Dict[str, str]) -> int:
    """사진 설명에 사람이 보이는 단서가 있는 사진 수."""
    return sum(1 for c in (captions or {}).values() if any(w in (c or "") for w in PEOPLE_WORDS))


def required(campaign: dict) -> bool:
    """이 글은 발행 전에 동의 확인이 필요한가(현장 후기 + 사진이 있음)."""
    return campaign.get("post_type") == "review" and bool(campaign.get("storage_file_paths"))


def missing(campaign: dict) -> List[str]:
    """아직 확인하지 않은 항목 키."""
    if not required(campaign):
        return []
    done = set(campaign.get("consent") or [])
    return [k for k in KEYS if k not in done]


def label(key: str) -> str:
    return dict(ITEMS).get(key, key)
