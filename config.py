import os
from dotenv import load_dotenv

load_dotenv()

# ─── API Keys ───────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")  # 무료 가입 후 발급

# ─── Model Settings ─────────────────────────────────────────
CLAUDE_MODEL = "claude-sonnet-4-5"

# 이미지 생성 백엔드: "huggingface" | "local_sd" | "replicate"
IMAGE_BACKEND = os.getenv("IMAGE_BACKEND", "huggingface")

# HuggingFace 무료 모델 (FLUX.1-schnell: 빠르고 무료)
HF_IMAGE_MODEL = "black-forest-labs/FLUX.1-schnell"

# 로컬 Stable Diffusion WebUI URL (로컬 쓸 때만)
LOCAL_SD_URL = "http://127.0.0.1:7860"

# ─── Video Settings ─────────────────────────────────────────
VIDEO_MODE = os.getenv("VIDEO_MODE", "slideshow")
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
FPS = 30
IMAGE_DURATION_SEC = 3.0

# ─── TTS Settings ────────────────────────────────────────────
# "ko-KR-SunHiNeural" (여성) | "ko-KR-InJoonNeural" (남성)
TTS_VOICE = "ko-KR-SunHiNeural"

# ─── Output ──────────────────────────────────────────────────
OUTPUT_DIR = "outputs"
