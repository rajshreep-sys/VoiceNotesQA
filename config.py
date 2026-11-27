
import os

# =====================================
# AI PROVIDER CONFIGURATION
# =====================================

AI_PROVIDER = "google"

# Fixed Gemini model identifier
GEMINI_MODEL = "gemini-3.1-flash-lite"
GEMINI_BACKUP_MODEL = "gemini-3.8-flash"
# =====================================
# API KEY
# =====================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# =====================================
# REQUEST CONFIGURATION
# =====================================

GEMINI_TIMEOUT = 60000
GEMINI_MAX_RETRIES = 3

# =====================================
# VALIDATION
# =====================================

if not GEMINI_API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. "
        "Check your Windows environment variables."
    )