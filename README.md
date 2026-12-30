# NAHEE DRIVER

제작: @toy_stark

[RustDesk](https://github.com/rustdesk/rustdesk) 1.5.5에 이름과 아이콘을 바꾸고 연결 화면 사진을 넣은 원격 제어 프로그램입니다. RustDesk 팀의 공식 제품이 아닙니다.

- 원본 소스: https://github.com/rustdesk/rustdesk/tree/1.5.5
- 바꾼 내용: `patch.py`, `overlay/`
- 연결 화면 사진: 저장소에 넣지 않습니다. 맥은 `~/Pictures/NAHEE-DRIVER/`의 `main.png`·`connecting.png`·`connected.png`를 읽고, 윈도우는 `add_pictures.py`로 설치 파일에 `start.png` 등을 넣습니다.
- 빌드: Actions → build → Run workflow (Windows x64, macOS Apple Silicon)
- 라이선스: AGPL-3.0 (원본과 동일)
