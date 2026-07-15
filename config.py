"""
Configuration for AI-trailer pipeline
======================================
Centralized settings for performance, paths, and encoding.
"""

import os
from pathlib import Path

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent.resolve()
CACHE_DIR = BASE_DIR / "cache"
CACHE_OVERLAYS_DIR = CACHE_DIR / "overlays"
CACHE_SOURCES_DIR = CACHE_DIR / "sources"
OUTPUT_DIR = BASE_DIR / "output"
TEMP_DIR = BASE_DIR / "temp_work"
LOGO_PATH = BASE_DIR / "DramoClub_logo.png"

# ── Video Settings ───────────────────────────────────────────────────────────
DEFAULT_RESOLUTION = "1080p"  # Options: "1080p", "720p", "480p"
RESOLUTION_MAP = {
    "1080p": (720, 1280),   # width × height (9:16 portrait)
    "720p": (480, 854),
    "480p": (320, 568),
}
DEFAULT_FPS = 30
CLIP_DURATION = 5  # seconds per episode clip

# ── Encoding Settings ────────────────────────────────────────────────────────
# Intermediate encoding (fast, lower quality for temp files)
INTERMEDIATE_PRESET = "ultrafast"
INTERMEDIATE_CRF = 28

# Final encoding (high quality for delivery)
FINAL_PRESET = "slow"
FINAL_CRF = 20

# Hardware acceleration (set to True to use NVIDIA GPU if available)
USE_HARDWARE_ACCEL = False
HWACCEL_ENCODER = "h264_nvenc"  # or "hevc_nvenc"

# ── Performance Settings ─────────────────────────────────────────────────────
# Number of parallel jobs (0 = auto-detect CPU cores - 1)
MAX_PARALLEL_JOBS = 0

# ── FFmpeg ───────────────────────────────────────────────────────────────────
FFMPEG_PATH = "ffmpeg"  # Use system PATH, or specify full path if needed
FFPROBE_PATH = "ffprobe"

# ── Overlay Settings ─────────────────────────────────────────────────────────
# URL bar magnification factor (1.0 = original, 1.15 = 15% larger)
URL_BAR_SCALE_FACTOR = 1.15

# Logo width as percentage of frame width
LOGO_WIDTH_PERCENT = 0.45

# ── TTS Settings (for Option B) ──────────────────────────────────────────────
TTS_PROVIDER = "local"  # Options: "local", "gtts", "google_cloud", "amazon_polly"
TTS_LOCAL_PATH = r"C:\Users\Media\Desktop\AI v2\AAAZiz"
TTS_CACHE_DIR = CACHE_DIR / "tts"

# ── Copyright / Asset Tracking ───────────────────────────────────────────────
ASSET_MANIFEST_ENABLED = True
ASSET_MANIFEST_PATH = OUTPUT_DIR / "asset_manifest.json"

# ── Ensure directories exist ─────────────────────────────────────────────────
def ensure_dirs():
    """Create necessary directories if they don't exist."""
    for d in [CACHE_DIR, CACHE_OVERLAYS_DIR, CACHE_SOURCES_DIR, 
              OUTPUT_DIR, TEMP_DIR, TTS_CACHE_DIR]:
        d.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    ensure_dirs()
    print("Configuration loaded successfully.")
    print(f"Base directory: {BASE_DIR}")
    print(f"Cache directory: {CACHE_DIR}")
    print(f"Default resolution: {DEFAULT_RESOLUTION} → {RESOLUTION_MAP[DEFAULT_RESOLUTION]}")
