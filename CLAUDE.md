# CLAUDE.md — 보라매 탑부동산 OSMU 개발 문서

보라매자이더포레스트 | 탑공인중개사사무소(서울 동작구 신대방동) 전용 OSMU 앱입니다. 메모·사진 한 벌에서
네이버 블로그·카드뉴스·쇼츠를 만들고(당근은 2차) 브랜드 규칙과 부동산 표시·광고 기준으로 검수합니다.
Windows 설치형 데스크톱 앱(Flet)입니다.

계보: `OSMU_cjc`(블로그 중심) → 온자람 OSMU(심리상담, 카드·쇼츠 엔진을 `ammasarang_card_shorts`에서 이식) →
**이 앱(부동산으로 전환)**. 코드 곳곳의 `onjaram`·`oj`·`sage`·`mint` 같은 이름은 그때의 것이며 내용은 부동산용으로
바뀌어 있습니다(아래 '이름과 내용이 다른 곳').

> 이 문서는 2026-11-16에 실제 코드와 대조해 다시 썼습니다. 그 전까지는 온자람(심리상담) 기준 설명이 그대로
> 남아 있었습니다. 예전 문서가 가리키던 설계안·점검보고서·사용자 설명서·Stitch 시안 1안은 이 폴더에 없습니다.

## 반드시 지킬 것

1. **비밀 값·개인 자료를 파일에 쓰지 않습니다.** API 키·`.master_key`·`.osmu` 전송 파일·DB(`data/`)·고객·임차인 정보·
   네이버 로그인 세션·실제 업로드 사진은 어떤 파일에도 쓰거나 커밋하지 않습니다. 회사 원본 자료는 `info/`(gitignore)에만 둡니다.
   이 폴더는 **현재 git 저장소가 아닙니다.** 베이스 앱이 공개 저장소였으므로 같은 기준을 유지합니다.
   저장소로 올리기 전에 정할 것: `core/brand_seed.py`·`ai_workers/guardrail.py`·`ai_workers/factsheet.py`에 들어 있는
   대표 이름·휴대폰·이메일을 코드에 그대로 둘지.
2. **API 키는 하드코딩하지 않습니다.** 앱 ⚙️ 설정에서 사용자가 입력하고 AES-256-GCM으로 암호화해 DB에 저장합니다.
3. **`git commit`·`push`는 사용자가 요청할 때만 합니다.** 워크플로(`.github/workflows/flet-windows-build.yml`)는
   `main` push 때 setup.exe를 GitHub Release로 게시하도록 되어 있습니다.
4. **사실을 지어내지 않습니다.** 브랜드 킷의 팩트·가격·면적·세대수·일정은 `info/` 자료와 사용자가 알려 준 것만 씁니다.
   없는 값(중개사무소 등록번호, 유선 전화, 인스타그램 등)은 비워 두고 사용자에게 묻습니다.
   호가·임대료·수익률·개발 일정은 메모에 없으면 쓰지 않습니다.
5. **부동산 표시·광고 기준.** 「공인중개사법」 제18조의2(중개대상물의 표시·광고)와 「표시·광고의 공정화에 관한 법률」이
   기준입니다. 확정 수익·가격 상승 단정, 허위·과장 매물, 미확인 개발 호재 단정, 최상급·배타적 표현은 금지
   (`core/brand_seed.py` BLACKLIST_MAP의 자동 치환 + `ai_workers/guardrail.py` 감사 프롬프트의 2중 방어).
   계약 당사자·거주자의 개인정보(동·호수, 실명, 얼굴, 차량 번호판)는 콘텐츠에 드러내지 않습니다.
   법률 기준은 실서비스 전 법무 검토가 필요합니다.
6. **무료 라이선스 폰트만** 동봉합니다(OFL 고지 파일 포함). 라이선스를 확인하지 못한 폰트는 넣지 않습니다.
7. 실제 LLM 호출·Windows 전용 동작·네이버 게시는 클라우드에서 검증하지 않고 "로컬 검증 필요"로 남깁니다.

## 실행·시험

```bash
pip install -r requirements.txt
python flet_app/main.py
python -m pytest tests          # LLM·실제 데이터 폴더를 쓰지 않음(임시 폴더). 약 260개, 1분 남짓
OSMU_UPDATE_GOLDEN=1 python -m pytest tests/test_golden_cards.py   # 디자인을 일부러 바꿨을 때 기준 그림 다시 만들기
```

데이터 폴더: 소스 실행 시 저장소 루트 `data/`가 있으면 그것, 아니면 `%APPDATA%\OSMU_BORAMEA`(Windows) ·
`~/Library/Application Support/OSMU_BORAMEA`(macOS) (`core/db.py`의 `_default_data_dir`, `.env`의 `OSMU_DATA_DIR`이 우선).
설치 폴더에는 쓰지 않습니다. 워크플로는 `test` 잡(ubuntu, pytest를 러너 4대로 나눔 — `OSMU_SHARD=k/4`, `tests/conftest.py`)과 Windows `build` 잡을 동시에 돌리고,
둘 다 성공해야 `release` 잡이 Release를 게시합니다(시험이 실패하면 Release가 막힘).
flet은 `requirements.txt`·`flet_app/pyproject.toml`·워크플로 모두 1.0.2로 고정합니다(올릴 때는 flet·flet-cli·flet-desktop이 같은 판으로
나와 있는지 확인하고 세 곳을 함께 바꿈). 로컬 가상환경도 `pip install -r requirements.txt`로 맞춥니다.

## 구조

`flet_app/`(UI) · `core/`(SQLite·repo·암호화·`brand_seed`·`transfer` 📦 데이터 옮기기) ·
`ai_workers/`(생성 파이프라인·LLM 라우터·가드레일) · `cards/`(카드뉴스·쇼츠 렌더러) · `tests/` ·
`docs/`(`FFMPEG_동봉.md`, `design/` Stitch 시안 2장) · `installer/`(Inno Setup, `osmu-boramea.iss`) ·
`.github/workflows/`(Windows 빌드) · `info/`·`logo/`(회사 원본 자료).

## 브랜드 (코드에 들어 있는 값)

- 브랜드 킷 시드 `core/brand_seed.py`: 두 트랙 — **주거 매물·생활밀착형**(기본)과 **자산관리·상가투자형**.
  블로그 ID `commiso`, 주소·휴대폰·이메일은 명함 기준, 등록번호·인스타그램은 비어 있음.
- 색 `BRAND_COLORS`: 딥 네이비 #1B2845 · 미드나잇 네이비 #111A2E · 로열 골드 #B8860B · 버건디 #8B2626 ·
  샌드 #F2EFE9 · 아이보리 #FAF8F4.
- 글 유형 `ai_workers/post_types.py`: `review` 단지·현장 임장기 · `column` 부동산·생활권 칼럼 · `notice` 매물·단지 소식 안내.
  카드 시리즈 이름(`flet_app/outputs.SERIES_LABELS`): 보라매 임장노트 / 부동산 인사이트 / 탑부동산 소식.
- 카드 종류 팩 9종 `cards/types/*.json`: 생활권·실거주 브리핑형(`empathy`) · 매물·계약 체크리스트형 · 정보 요약형 ·
  Q&A형 · 한 장 카드(기본 디자인 editorial) / 빅넘버·인포그래픽형 · 매물·상담·단지 소식 안내형 · 단계별 안내형 ·
  전문가 3단형(기본 디자인 report).

## 이름과 내용이 다른 곳 (복사해 온 흔적)

- 배색 id `sage`·`coral`·`oat`(`design_templates.BRAND_PALETTES`)는 실제로 네이비+골드·버건디·샌드 배색입니다.
- `BRAND_COLORS["mint"]`는 샌드 베이지, `_ed_heart`는 마름모를 그립니다.
- `cards/layout_onjaram.py`·레이아웃 `oj`·디자인 id `onjaram-warm`/`onjaram-trust`는 '보라매 클래식'(이전 디자인)입니다.
- 태그 제외 목록 `STALE_TAGS`(`core/blog_feed.py`·`ai_workers/naver_hashtag_writer.py`)는 비워 두었습니다(온자람 값 삭제).
  이 블로그에서 뺄 태그가 생기면 두 곳에 넣습니다. `blog_feed._STOP`·`blog_insight.longtail_seeds`의 온자람 값은 지웠습니다.
- 시험(`tests/`)의 견본 문구는 대부분 상담 문장 그대로입니다(동작 시험에는 지장 없음).
- 코드 주석의 가발·키노피스 예시와 Streamlit·Supabase 언급이 아직 여러 파일에 남아 있습니다(`core/db.py` 머리말은 고침. 동작에는 영향 없음).
- 이전 디자인(`oj`·`tri` 등)의 레이아웃 코드에는 색상 코드가 아직 직접 들어 있습니다(지금 쓰는 `ed`·`rp`·쇼츠는 토큰으로 옮김).
- 휴대폰·이메일은 `core/brand_seed.py`의 `PHONE`·`EMAIL` 한 곳에서만 정하고 나머지(`guardrail`·`factsheet`·`cards/preview`)는 그 값을 읽습니다. 사무소 이름·주소는 `guardrail.py` 감사 프롬프트에 아직 직접 들어 있습니다.
- 오류를 삼키던 `except Exception: pass`는 로그로 남깁니다(`<데이터 폴더>/osmu.log`, 기본 WARNING 이상, `OSMU_DEBUG=1`이면 debug까지). SQL 식별자는 `core.db.ident()`로 검사해서 씁니다.

## 기능 (코드·시험 완료, 표시가 없으면 로컬 검증은 아래 목록 참고)

- **모델 등록·슬롯**: `model_registry`·`model_slots`(core/db.py), 라우터가 슬롯의 모델을 사용(`text`·`text_blog`·`vision`),
  이미지·영상·음성 단가와 `usage_log.media_seconds`, 설정 → 🤖 모델 등록. 모델 이름은 `core/model_seed.py`의 편집 가능한
  예시일 뿐 코드에 박지 않습니다(남은 예외: 임베딩 모델 이름).
  간편 설정(Google): 키만 넣으면 `core/google_catalog.py`가 쓸 수 있는 모델과 공식 가격표를 읽어 슬롯을 추천.
  가격표를 못 읽으면 값을 지어내지 않고 '단가 미등록'. 날짜가 정해진 단가 변경은 `price_schedule` → 앱 시작 때 `apply_due_prices`.
- **카드뉴스**: `cards/` 패키지. 기획기 `cards/director.py`(AI→규칙 기반 대체, 금기어 치환, 숫자 팩트 락 경고, CTA 연락처 고정),
  카드 종류 팩(사용자 팩은 데이터 폴더 `card_types/`), 카드별 색·글자 크기는 `CardSlide.style`(말로 고치기, `cards/edit.py`).
  글꼴: Pretendard·Gmarket Sans·고운바탕을 OFL 원문(`cards/fonts/OFL-*.txt`)과 함께 동봉. 새 글꼴은 OFL 원문이 있어야 하며 시험이 확인.
- **이미지**: `cards/images.py` — 모드 3가지(내 사진만 / 내 사진 우선+부족분 AI / AI 우선), 카드별 수동 선택·'사진 없음'
  (`asset_locked`)은 자동 배치·AI가 건드리지 않음, 실행 전 예상 비용 확인, 장마다 `log_usage(kind='image')`.
  AI 프롬프트에는 실존 인물·글자 금지 규칙을 항상 붙임. 이미지 모델은 Google만 지원.
  블로그 사진 자리도 AI 이미지로 채울 수 있음(`ai_workers/blog_images.py`, 최대 4장, 비용 확인).
- **쇼츠**: `cards/shorts_script.py`(카드→대본, 숫자 팩트 락·금기어, 상담 안내 장면은 킷 값 고정, 카드가 바뀌면 `is_stale`),
  `cards/tts.py`(Gemini TTS, 캐시, `log_usage(kind='tts')`; 없거나 실패하면 gTTS→무음과 경고),
  `cards/shorts_renderer.py`, `cards/ffmpeg_tools.py`(인코더 libx264→libopenh264→h264_mf).
  **미이식**: AI 영상(Omni) 호출 코드.
- **디자인**: 지금 쓰는 레이아웃은 `design_templates.CURRENT_LAYOUTS=("ed","rp")`.
  - 에디토리얼 `cards/layout_editorial.py`(layout `ed`): `editorial` · `editorial-dark` · `editorial-serif`(제목 고운바탕) ·
    `editorial-photo`(글·사진 카드에서 사진을 화면 폭 가득 먼저 놓음). 시안 `docs/design/stitch_boramea_editorial.png`.
  - 프레스티지 리포트 `cards/layout_report.py`(layout `rp`): `report` · `report-navy`. 시안 `docs/design/stitch_boramea_report.png`.
  - 배색은 "디자인@배색" id(`BRAND_PALETTES` 5종). 카드 크기는 `EditableStoryboard.aspect`(4:5 기본 · 3:4 · 9:16 · 1:1).
  - 그 밖의 내장 디자인(`oj`·`tri`·`classic`·`gov`·`typo`·`color_block`·`poster`·`illustrated`)은 '(이전)' — 목록에서 숨김
    (`design_templates.choices(keep=…)`, 설정의 '이전 디자인도 보기' `app_settings.show_legacy_designs`), 코드·렌더는 그대로.
  - 표지 전용 화면 `_hero_cover`(사진 가득 + 큰 제목), 상담 안내 전용 화면 `_cta_hero`(큰 전화번호 칸 + 킷 주소, 그때 바닥글 전화 생략),
    항목 3개 이하 목록·안내 줄·비교표·글 칸은 남는 자리만큼 키움(`_draw_table`의 `start`·`stretch`·`pal`),
    제목은 낱말 중간에서 끊기지 않게(`word_fit_size`).
  - 아래 요약 한 줄은 카드마다 모양이 다름(`take_mode`: 글·사진 카드 `bar`, 목록·표·숫자·안내 카드 `line`,
    `style["takeaway"]`에 `bar|line|none`). 머리줄·위 띠에는 시리즈 이름만(브랜드 이름은 바닥글).
  - 휴대폰 크기(폭 270px)로 줄여 읽히는지 보는 것이 점검 기준(`cards/fonts.legible_size`).
- **디자인 토큰** `cards/tokens.py`: 에디토리얼·리포트·쇼츠 전용 화면이 쓰는 고정 색(`T.NAVY`·`T.GOLD`·`T.IVORY` 등), 머리말 문구
  (`T.KICKERS`·`T.COPY`), 주요 글자 크기(`T.TYPE`), 간격·영역(`T.SPACE`). 기본값은 중립 값이고 고객사 값은
  `core/brand_seed.CARD_TOKENS`가 덮어씀 — **다른 고객사용으로 바꿀 때는 레이아웃 코드가 아니라 `brand_seed.py`만 고칩니다.**
  레이아웃 파일에 색상 코드·머리말 문구를 직접 쓰지 않습니다. 아직 토큰이 아닌 것: 본문·목록 등 세부 글자 크기와 칸 간격 숫자.
- **글자 잘림 점검** `cards/lint.py`: 렌더러가 그리면서 '…'로 자르거나 줄을 버린 글을 카드별로 남김(`CardNewsRendererService.clips`,
  `_clip`). 스튜디오는 카드를 그린 뒤 "✂️ 글자가 잘린 카드: 3번(…)" 안내를 붙임(`card_studio.clip_note`).
  `lint.check_storyboard(sb)`로 따로 점검 가능.
- **기준 그림 비교 시험** `tests/test_golden_cards.py` + `tests/golden/*.png`: 디자인 5종 × 견본 카드 11종, 쇼츠 화면 2종 × 5장면을
  작은 모음 그림으로 비교(칸마다 평균 차이 5·큰 차이 3% 이내)하고 견본 문구가 잘리지 않는지도 확인.
  디자인을 일부러 바꿨으면 `OSMU_UPDATE_GOLDEN=1`로 다시 만들고 그림을 눈으로 확인. 다른 OS에서의 글꼴 차이 허용 폭은 미검증.
- **OSMU_onjaram에서 가져온 쇼츠·카드 고도화(2026-12)**: `../OSMU_onjaram`이 이 앱의 디자인을 받아 간 뒤 더 발전시킨 것을 되가져왔습니다.
  브랜드 값(문구·색·연락처·디자인 템플릿·카드 종류 팩)은 이 앱 것을 그대로 두고 기능만 옮겼습니다.
  - 쇼츠 '글자 중심' 모양(`cards/shorts_typo.py`, `ShortsOptions.video_layout="typo"` 기본): 카드 내용을 화면에 충실하게 담고 장면 시작에만 글자가
    움직임. 그 밖에 `band`(영상 띠)·`full`(영상 전체)·`card`(예전 카드 모양). 스튜디오 ③ 쇼츠의 [쇼츠 모양]·[동영상 재생 속도] 메뉴.
  - 배경 음악 `cards/bgm.py`(말하는 동안 자동으로 작아짐): 설정 → 🎵 쇼츠 배경 음악에서 음원을 PC마다 추가(`<데이터 폴더>/music/`),
    스튜디오에서 쇼츠마다 고름. 앱에 음원은 담지 않음(`cards/music/LICENSES.md`, 시험이 확인).
  - 동영상 올리기 `flet_app/video_upload.py`(진행 창 + 화면 스레드 밖 저장, `storage.save_video`, 한 편 300MB까지). 워크벤치 [동영상 추가]
    (대표 장면 1컷을 블로그 사진으로)와 스튜디오 [쇼츠용 동영상 올리기]. 올린 동영상은 카드 사진 칸에 자동 배치하지 않고 쇼츠 장면에서만
    고르며, 📦 데이터 옮기기에서도 빠짐. 앱 시작 때 `main.py`가 업로드 서버 폴더를 준비(브라우저 실행용).
  - 카드 내용 맞춤 배치(사진 모양·글 카드·묻고 답하기·큰 숫자·안내·형광펜), 쇼츠 대본 장면별 미디어·말 끊김 줄이기, `ffmpeg_tools.probe_size`.
  - 앱 화면 글꼴 Pretendard(`flet_app/assets/fonts`, OFL 원문 동봉, `theme.APP_FONT`·`main.py`의 `page.fonts`, 시험 `test_app_font.py`).
  - 2026-12-10 대조: 카드·쇼츠 엔진(`shorts_renderer`·`shorts_typo`·`shorts_ed`·`bgm`·`card_renderer`·`card_studio`·`shorts_studio`·`storage`·`tokens`·`lint`)은
    onjaram과 파일이 같고, 나머지 차이는 부동산 문구·색·연락처입니다. 이 앱에만 있는 것: 웹 검색, 진행 창 `run_in_thread`, 워크벤치 동영상 칸, 오류 로그.
  - 기준 그림(`tests/golden/`)은 이 앱의 색으로 다시 만들었습니다. 코드 주석·시험에는 온자람 문구가 일부 남아 있습니다.
- **쇼츠 전용 화면**(`cards/shorts_ed.py`, `ShortsRendererService._ed_scene_segment`): 장면 = 바탕(9:16 카드) + 사진 칸 미디어 +
  목록 칸 + 큰 자막. 카드 렌더러가 `ed_regions`(사진 칸·목록 칸·제목·숫자 칸 위치와 색)를 남기고 쇼츠가 그 위치로 층을 합성.
  요약 띠·바닥글은 그리지 않고 자막은 문장만 크게(위 120·아래 240px UI 가림 영역 비움, 자막 띠 `CAPTION_H` 250).
  '글자 움직임'이 켜져 있으면 제목이 내려오며 등장, 목록이 음성에 맞춰 하나씩, 큰 숫자가 0에서 값까지 올라감,
  상담 안내 장면은 전화번호 칸을 바로 보여 줌. 진행 막대(자막 띠 아래 골드 선)는 항상.
  사진 칸 미디어 `SceneMedia`: image · image_pair(두 장 페이드) · video. 합성 실패 시 정지 사진으로 다시 만들고 경고.
  스튜디오 기본값: 사진 움직임 dynamic, 글자 움직임 켬, 장면 전환 켬.
  자막·목록 시각: 기본은 글자 수 비례이고, 장면 음성에서 쉬는 곳(무음 0.16초 이상, FFmpeg silencedetect —
  `shorts_ed.detect_pauses`)을 찾아 자막 경계와 목록 등장을 가까운 쉼으로 옮김(`snap_to_pauses`, 0.9초 안일 때만).
  쉬는 곳을 못 찾으면 예전처럼 비례. 단어 단위 시각은 아님(음성 인식 엔진이 필요해 넣지 않음).
- **네이버 키워드 측정(선택)**: `app_settings.naver_keywords_enabled`(기본 꺼짐), 꺼져 있으면 네트워크 전에 `NaverDisabled`.
  `keyword_research.level()`(0 없음/1 API HUB/2 +검색광고). 레벨 1 API는 NCP API HUB(개발자센터 오픈 API 아님).
  `core/setup_check.py` + 대시보드 '시작 점검' 패널.
- **웹 검색·생각(선택)**: 설정 → 📣 생성 채널의 '웹 검색' 스위치는 새 글의 기본값(`app_settings.web_search_enabled`, 기본 꺼짐), 워크벤치 [🔎 이 글을 쓸 때 웹 검색 사용]으로
  글마다 켜고 끔(`campaigns.web_search`: null=기본값 따름, `web_search.wanted`). 켜면 블로그 초안·수정 호출에만
  Gemini 그라운딩·Claude web_search·OpenAI web_search를 붙임(`multi_llm_router.generate_text_with_search`, 상수·출처 추출·인용 제거는
  `ai_workers/web_search.py`). 제외 사이트는 `BLOCKED_DOMAINS` 한 곳. 검색어·출처는 `campaigns.web_queries/web_sources`에 저장하고 본문에는 넣지 않음,
  검수 프롬프트에는 출처를 넘김. 검색 비용은 `usage_log.search_count/search_cost_usd`로 토큰 비용과 따로. 검색 단가는 공식 문서 확인값
  (`SEARCH_PRICE_USD`: OpenAI·Claude $10/1k, Gemini 3+ $14/1k 검색어 — 월 무료분은 빼지 않은 상한, Gemini 2.5 이하는 프롬프트당 청구라 다름). 실제 API 호출은 로컬 검증 필요.
- **선택 생성**: 워크벤치 [이번에 만들 것] — 블로그·카드뉴스·쇼츠를 글마다 골라 만듦(`flet_app/outputs.py`).
  쇼츠만 고르면 카드는 이미지 없이 기획만. 영상 렌더·AI 이미지는 비용 확인을 거쳐 각 화면에서.
- **화면**: 대시보드 · 워크벤치 · 🃏 카드·쇼츠 스튜디오(`flet_app/views/studio_view.py`) · 📚 보관함(`library_view.py`, `core/library.py`) ·
  브랜드 킷 · 네이버 게시 · 설정. 예전 `card_studio.build_card_tab`·`shorts_studio.build_shorts_tab` 화면은 쓰이지 않고
  로직 함수만 재사용(시험이 쓰고 있어 보류 — 시험을 studio_view 기준으로 옮긴 뒤 지울 것).
  공통 확인 창 `flet_app/dialogs.py`, 화면 간 현재 글 `AppState.current_campaign_id`, 저장 안 한 수정 보호 `AppState.before_leave`.
- **블로그**: 글 유형별 고정 인사·번호 소제목·문의 푸터(킷의 휴대폰·위치·등록번호만), 공개 RSS 가져오기 `core/blog_feed.py`
  (로그인 불필요 — 중복 주제, 태그 사전, 발행 공백, 낡은 안내글), 시즌 주제 제안 `core/blog_insight.py`(제안일 뿐 사실은 담지 않음),
  대시보드 📰 패널(`flet_app/views/blog_panel.py`).
  발행 전 동의 점검 `ai_workers/consent.py`: 임장기(`review`)+사진이면 3항목(얼굴·번호판·동호수 / 상호 / 후기 익명)을 체크해야 [게시] 활성.
- **데이터 옮기기** `core/transfer.py`: 브랜드 킷·설정·모델·'작업 내용'(글·사진·카드 그림·쇼츠 영상)을 .osmu 한 파일로.
  가져올 때는 받는 PC에 없는 글만 더함.

## 로컬 검증 필요 (아직 실제로 확인하지 못한 것)

- 실제 LLM 호출: 글 유형의 틀(인사·소제목)을 지키는지, 카드 기획 품질.
- 실제 Gemini 이미지·TTS 호출과 품질·가격, 실제 음성에서 쉬는 곳 찾기(무음 기준 -38dB)가 잘 맞아 자막이 말과 맞는지.
- Windows: 사진 올리기(FilePicker), 설치본의 FFmpeg 동봉(워크플로 `Bundle FFmpeg`, `docs/FFMPEG_동봉.md`),
  FFmpeg의 alphamerge·xfade·겹침이 많은 장면 합성 시간, 휴대폰 재생.
- 네이버: RSS 가져오기 버튼(네트워크), 키워드 측정(키 필요), 게시 화면 체크박스, 실제 게시.
- 디자인: 실제 사진·실제 문구로 본 표지 가독성.

## 다음 할 일

- 디자인: 세부 글자 크기·칸 간격까지 토큰으로 옮기기, 머리말 문구를 브랜드 킷 화면에서 고칠 수 있게 하기(지금은 `brand_seed.py`),
  단어 단위 자막(음성 인식 엔진 도입 여부 결정 필요).
- 정리: 위 '이름과 내용이 다른 곳'의 잔재, 쓰지 않는 이전 레이아웃·키네틱 쇼츠 코드.
- 통합 점검(실제 앱 화면·Windows 빌드), 당근 채널(2차), 뉴스 큐레이션(2차).
