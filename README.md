# econ-video-automation

Vrew 없이, 대본 텍스트 하나만 넣으면 **음성 → 자막 → 완성 영상**까지
자동으로 만들어주는 파이썬 파이프라인입니다.

```
대본.txt
   │
   ▼
[1] Google Cloud TTS로 AI 음성 생성 (narration.mp3)
   │
   ▼
[2] Whisper로 음성 재분석 → 정확한 타이밍의 자막 생성 (captions.srt)
   │
   ▼
[3] ffmpeg로 배경영상 + 음성 + 자막 합성 → 완성 mp4
```

---

## 1. 준비물 설치 (최초 1회만)

### 1-1. Python 패키지 설치
```bash
cd econ-video-automation
python -m venv venv
venv\Scripts\activate        # Windows 기준. macOS/Linux는 source venv/bin/activate
pip install -r requirements.txt
```

### 1-2. ffmpeg 설치 (영상 합성용, 필수)
Windows라면 아래 중 편한 방법으로 설치하세요.
- [공식 빌드](https://www.gyan.dev/ffmpeg/builds/) 다운받아 압축 풀고 `bin` 폴더를 PATH에 추가
- 또는 `winget install ffmpeg` (winget 사용 가능한 경우)

설치 후 터미널에서 `ffmpeg -version`이 나오면 정상입니다.

### 1-3. Google Cloud TTS 설정
1. [Google Cloud Console](https://console.cloud.google.com)에서 새 프로젝트 생성
2. "Text-to-Speech API" 사용 설정
3. IAM > 서비스 계정 > 키 만들기(JSON) → 다운로드한 파일을 프로젝트 폴더에
   `service-account-key.json` 이름으로 저장
4. `.env.example`을 복사해 `.env`로 이름 바꾸고 값 채우기

   ```bash
   cp .env.example .env
   ```

> **비용 안내**: 신규 Google Cloud 계정은 $300 상당의 무료 크레딧을 받고,
> Text-to-Speech 자체도 월별 무료 사용량이 있습니다. 다만 무료 한도는
> 계속 바뀌므로 실제 사용 전에 반드시
> https://cloud.google.com/text-to-speech/pricing 에서 최신 기준을 확인하세요.
> 2분 대본(약 500~600자) 하나 만드는 데 드는 문자 수는 매우 적어서,
> 매일 하나씩 만들어도 대부분 무료 한도 안에서 해결될 가능성이 높습니다.

### 1-4. 배경 영상 준비
`assets/backgrounds/` 폴더에 세로형(9:16) 무료 스톡 영상을 몇 개 넣어두세요.
- [Pexels](https://pexels.com) 또는 [Pixabay](https://pixabay.com)에서
  "stock market", "city night", "finance" 등으로 검색 후 세로형 다운로드
- 여러 개 넣어두면 실행할 때마다 랜덤으로 하나를 골라 씁니다.

(선택) `assets/intro/intro.mp4`에 3초짜리 고정 인트로를 넣어두면
매 영상 앞에 자동으로 붙습니다.

---

## 2. 사용법

```bash
python run_pipeline.py sample_script.txt
```

`output/오늘날짜/` 폴더 안에 완성된 mp4가 생성됩니다.
그대로 인스타 릴스/유튜브 쇼츠에 업로드하면 됩니다.

### 매일 아침 루틴에 끼워 넣기
1. Claude Code에서 `daily-econ-news-video` 스킬로 오늘의 대본을 생성 →
   `script.txt`로 저장
2. `python run_pipeline.py script.txt` 실행
3. 나온 mp4를 업로드

여기까지 하면 Vrew/CapCut 창을 열 필요 없이 터미널 명령 한 줄로
영상이 완성됩니다.

---

## 3. 자막 스타일 바꾸고 싶을 때

`pipeline/render_video.py` 안의 `force_style` 부분을 수정하세요.
- `FontSize`: 자막 크기
- `PrimaryColour` / `OutlineColour`: 글자색/외곽선색 (BGR 16진수, `&H` 접두사)
- `MarginV`: 화면 하단에서 자막까지의 여백

---

## 4. 문제 해결

| 증상 | 원인/해결 |
|---|---|
| `google.auth.exceptions.DefaultCredentialsError` | `.env`의 `GOOGLE_APPLICATION_CREDENTIALS` 경로 확인, JSON 키 파일 위치 확인 |
| ffmpeg 관련 에러 | ffmpeg가 PATH에 잡혀있는지 `ffmpeg -version`으로 확인 |
| 자막이 밀려 보임 | `generate_captions.py`의 `MODEL_SIZE`를 `"medium"`으로 올리면 정확도 향상 (속도는 느려짐) |
| 배경 영상 없음 에러 | `assets/backgrounds/`에 mp4 파일이 있는지 확인 |

---

## 5. 다음 확장 아이디어 (여유 생기면)

- 썸네일도 자동 생성 (대본에서 핵심 수치 추출 → Canva API 또는 Pillow로 텍스트 합성)
- 유튜브/인스타 업로드까지 API로 자동화 (YouTube Data API, Instagram Graph API)
- 여러 개 배경음악 후보 중 대본 분위기(상승/하락)에 맞춰 자동 선택
