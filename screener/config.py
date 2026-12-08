"""Settings. All token limits are in one place."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parent.parent
JOBS_DIR = ROOT / "jobs"
CACHE_DIR = ROOT / ".cache"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

# Token savers. About 4 characters is 1 token.
MAX_JD_CHARS = 3000        # about 750 tokens
MAX_RESUME_CHARS = 3500    # about 900 tokens
MAX_OUTPUT_TOKENS = 200    # AI reply limit for one resume
MAX_JD_OUTPUT_TOKENS = 150 # AI reply limit for one job description
PAUSE_SECONDS = 1.0        # pause between calls. Free plans have rate limits.

# Score weights. Each set adds up to 1.
WEIGHTS_WITH_AI = {"skills": 0.50, "experience": 0.20, "text": 0.10, "ai": 0.20}
WEIGHTS_NO_AI = {"skills": 0.60, "experience": 0.20, "text": 0.20, "ai": 0.0}

STRONG_MATCH = 70
POSSIBLE_MATCH = 50
