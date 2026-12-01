# 보라매 탑부동산 OSMU

보라매자이더포레스트 | 탑공인중개사사무소를 위한 원소스 멀티유즈 콘텐츠 앱. 메모와 사진 한 벌에서 네이버 블로그·카드뉴스·쇼츠
콘텐츠를 만들고 브랜드 규칙(보이스 트랙, 금기어)과 부동산 표시·광고 기준으로 검수합니다. Windows 설치형 데스크톱 앱(Flet)입니다.

- 개발 규칙·구조·진행 상태: [CLAUDE.md](CLAUDE.md)
- FFmpeg 동봉: [docs/FFMPEG_동봉.md](docs/FFMPEG_동봉.md)
- 디자인 시안: [docs/design/](docs/design/)

```bash
pip install -r requirements.txt
python flet_app/main.py
python -m pytest tests
```

현재 상태: 블로그·카드뉴스·쇼츠 생성이 코드와 시험 기준으로 동작합니다. 실제 AI 호출, Windows 설치본, 네이버 게시는
로컬 검증이 남아 있습니다(CLAUDE.md의 '로컬 검증 필요').
API 키는 앱 ⚙️ 설정에서 입력하며 저장소에 포함되지 않습니다.
