# 🎬 ScentoVideo

웹소설 텍스트를 숏폼 영상(YouTube Shorts / TikTok / Reels)으로 자동 변환하는 Python 파이프라인입니다.

## 주요 기능

- **씬 분석** — Claude API가 웹소설 장면을 4~8개 컷으로 자동 분할, 이미지 프롬프트 생성
- **캐릭터 카드** — 캐릭터별 영문 외형 프롬프트를 매 컷에 주입해 일관성 유지
- **다중 캐릭터 지원** — ComfyUI Regional Prompter로 좌/우 영역 분리 생성 (`side_by_side`, `over_the_shoulder`)
- **이미지 생성** — HuggingFace 무료 API / 로컬 SD / Replicate 백엔드 선택 가능
- **TTS 나레이션** — edge-tts (Microsoft, 완전 무료) 한국어 음성 생성
- **영상 조합** — FFmpeg으로 이미지 + 음성 + 자막 → 9:16 MP4 출력

## 파이프라인 구조

```
웹소설 텍스트 입력
    ↓
① Claude API — 씬 분석 & 컷별 이미지 프롬프트 생성
    ↓
② AI 이미지 생성 (HuggingFace 무료 / 로컬 SD / Replicate)
   단독 컷: 일반 생성 | 다중 캐릭터 컷: ComfyUI Regional Prompter
    ↓
③ edge-tts — 한국어 나레이션 MP3 생성
    ↓
④ FFmpeg — 클립 조합 + 자막 + BGM → MP4
    ↓
숏폼 영상 완성 (1080x1920, 30fps)
```

## 설치

```bash
git clone https://github.com/Duruduck/ScentoVideo.git
cd ScentoVideo
pip install -r requirements.txt
```

**ffmpeg 설치 (필수)**
```bash
# Mac
brew install ffmpeg
# Ubuntu
sudo apt install ffmpeg
# Windows: https://ffmpeg.org/download.html
```

## 설정

```bash
cp .env.example .env
# .env 파일에서 API 키 입력
```

| 변수 | 설명 | 필수 |
|---|---|---|
| `ANTHROPIC_API_KEY` | Claude API 키 | ✅ |
| `HUGGINGFACE_API_KEY` | HuggingFace 무료 API 키 | 이미지 생성 시 |
| `IMAGE_BACKEND` | `huggingface` / `local_sd` / `replicate` | |
| `VIDEO_MODE` | `slideshow` / `ai_video` | |

## 사용법

```bash
# 대화형 모드 (단계 선택 가능, 추천)
python main.py

# 전체 자동 실행
python main.py --full

# 씬 분석만 (프롬프트 확인 후 결정)
python main.py --step analyze
```

## 캐릭터 카드 설정

`main.py`의 `EXAMPLE_CHARACTERS`를 소설 캐릭터로 교체하세요.
`appearance` 영문 문자열이 **모든 컷 이미지 프롬프트에 자동으로 삽입**되어 일관성을 유지합니다.

```python
characters = [
    {
        "name": "이제온",
        "description": "냉혹한 황제",
        "appearance": "silver long hair, ice blue eyes, black emperor robe with gold trim"
    },
    {
        "name": "서하린",
        "description": "황후",
        "appearance": "long black hair, dark brown eyes, white and gold hanbok-style dress"
    },
]
```

## 다중 캐릭터 (ComfyUI Regional Prompter)

두 캐릭터가 같은 컷에 등장할 때 화면을 좌/우로 분리해 각각 생성합니다.

```
┌─────────────┬─────────────┐
│  캐릭터 A   │  캐릭터 B   │
│  (좌측 50%) │  (우측 50%) │
└─────────────┴─────────────┘
```

ComfyUI 없이도 동작합니다. 다중 캐릭터 컷은 자동으로 폴백 프롬프트로 처리됩니다.

## 프로젝트 구조

```
ScentoVideo/
├── main.py                    # 실행 진입점
├── config.py                  # API 키 및 설정
├── requirements.txt
├── .env.example
└── modules/
    ├── scene_analyzer.py      # Claude API 씬 분석
    ├── image_generator.py     # 이미지 생성 (백엔드 교체 가능)
    ├── comfyui_regional.py    # ComfyUI Regional Prompter 연동
    ├── tts_generator.py       # edge-tts 나레이션
    └── assembler.py           # FFmpeg 영상 조합
```

## 예상 비용 (영상 1편 기준)

| 항목 | 비용 |
|---|---|
| Claude API (씬 분석) | ~$0.01 |
| 이미지 생성 (HF 무료) | 무료 |
| TTS (edge-tts) | 무료 |
| FFmpeg | 무료 |
| **합계** | **~$0.01** |

## License

MIT
