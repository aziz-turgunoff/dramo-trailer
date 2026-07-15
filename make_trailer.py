"""
make_trailer.py
---------------
Creates a Dramo-Club–style trailer from TV-show clip folders.

What it does
============
1. Scans every series folder under SERIES_ROOT for video files.
2. Picks a random short segment (default: 5 s) from up to MAX_CLIPS clips.
3. Horizontally flips each segment (mirror effect, as in the reference photo).
4. Burns in:
      • A rounded "dramo.club" URL-bar at the top  (white pill on dark bg)
      • The Dramo Club logo PNG at the bottom-left corner
5. Concatenates all the clips and writes TRAILER_OUTPUT.

Requirements:  pip install moviepy Pillow opencv-python
Logo file   :  place DramoClub_logo.png next to this script
               (or change LOGO_PATH below).
"""

import os
import sys
import glob
import random
import textwrap
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

import config
import cache_utils
import ffmpeg_utils

# ── user-configurable ────────────────────────────────────────────────────────
SERIES_ROOT    = r"C:\Users\Media\Desktop\series"   # folder with all shows
LOGO_PATH      = str(config.LOGO_PATH)
TRAILER_OUTPUT = r"C:\Users\Media\Desktop\AI-trailer\dramo_trailer.mp4"

CLIP_DURATION  = config.CLIP_DURATION
MAX_CLIPS      = 10         # maximum number of clips in the trailer
TARGET_SIZE    = config.RESOLUTION_MAP[config.DEFAULT_RESOLUTION]
FPS            = config.DEFAULT_FPS
# ─────────────────────────────────────────────────────────────────────────────

VIDEO_EXTS = {".mp4", ".ts", ".mkv", ".avi", ".mov", ".wmv"}

# ── heavy imports (after dependency check) ───────────────────────────────────
try:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from moviepy import VideoFileClip, concatenate_videoclips
    from moviepy.video.fx import MirrorX
except ImportError as e:
    sys.exit(f"Missing dependency: {e}\nRun:  pip install moviepy Pillow opencv-python")


# ── helpers ──────────────────────────────────────────────────────────────────

def collect_video_files(root: str) -> list[str]:
    """Recursively find all video files under root."""
    found = []
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() in VIDEO_EXTS:
                found.append(os.path.join(dirpath, fn))
    return found


def make_url_bar_image(width: int, height: int = 60, use_cache: bool = True) -> np.ndarray:
    """
    Create a pill-shaped URL bar with 'www.dramo.club' text.
    Returns an RGBA numpy array. Uses cache by default for performance.
    """
    if use_cache:
        return cache_utils.make_url_bar_cached(width, height, config.DEFAULT_RESOLUTION)
    
    # Fallback: generate without cache
    scale = 2  # render at 2× for anti-aliasing
    scale_factor = config.URL_BAR_SCALE_FACTOR
    height_scaled = int(height * scale_factor)
    W, H = width * scale, height_scaled * scale

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Semi-transparent dark backdrop (full width)
    draw.rectangle([0, 0, W, H], fill=(30, 30, 30, 180))

    # White rounded pill
    pad_x = int(W * 0.15)
    pad_y = int(H * 0.15)
    r = (H - 2 * pad_y) // 2
    draw.rounded_rectangle(
        [pad_x, pad_y, W - pad_x, H - pad_y],
        radius=r,
        fill=(255, 255, 255, 230),
        outline=(200, 200, 200, 200),
        width=2,
    )

    # Text with magnified font
    font_size = int(H * 0.38 * scale_factor)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except Exception:
        try:
            font = ImageFont.truetype("Arial.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

    text = "www.dramo.club"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (W - tw) // 2
    ty = (H - th) // 2 - int(H * 0.03)
    draw.text((tx, ty), text, fill=(40, 40, 40, 255), font=font)

    # Small cursor/arrow icon on right side of pill
    arrow_x = W - pad_x - int(W * 0.04)
    arrow_y = H // 2
    arrow_s = int(H * 0.10)
    draw.polygon([
        (arrow_x, arrow_y - arrow_s),
        (arrow_x + arrow_s, arrow_y),
        (arrow_x, arrow_y + arrow_s),
    ], fill=(120, 120, 120, 200))

    # Downscale to target size
    img = img.resize((width, height_scaled), Image.LANCZOS)
    return np.array(img)


def make_logo_image(logo_path: str, target_width: int, use_cache: bool = True) -> np.ndarray | None:
    """Load logo PNG, resize proportionally. Preserves original colors. Uses cache by default."""
    if use_cache:
        return cache_utils.make_logo_cached(logo_path, target_width, config.DEFAULT_RESOLUTION)
    
    if not os.path.exists(logo_path):
        print(f"[WARN] Logo not found at {logo_path} – skipping logo overlay.")
        return None
    # Preserve original colors by loading as RGBA and not applying transforms
    img = Image.open(logo_path).convert("RGBA")
    w, h = img.size
    new_w = target_width
    new_h = int(h * new_w / w)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    return np.array(img)


def alpha_composite_onto(base: np.ndarray, overlay_rgba: np.ndarray, x: int, y: int,
                         base_is_bgr: bool = False) -> np.ndarray:
    """Paste an RGBA overlay onto a frame at position (x, y).

    MoviePy image_transform frames are RGB (the default). Pass base_is_bgr=True
    only for OpenCV-style BGR frames so the overlay channels get swapped to match.
    """
    oh, ow = overlay_rgba.shape[:2]
    bh, bw = base.shape[:2]

    # Clamp to frame boundaries
    x1, y1 = max(x, 0), max(y, 0)
    x2, y2 = min(x + ow, bw), min(y + oh, bh)
    ox1, oy1 = x1 - x, y1 - y
    ox2, oy2 = ox1 + (x2 - x1), oy1 + (y2 - y1)

    if x2 <= x1 or y2 <= y1:
        return base

    roi = base[y1:y2, x1:x2].astype(np.float32)
    ov  = overlay_rgba[oy1:oy2, ox1:ox2]
    rgb = ov[..., :3].astype(np.float32)
    a   = ov[..., 3:4].astype(np.float32) / 255.0

    if base_is_bgr:
        rgb = rgb[..., ::-1]
    blended = roi * (1 - a) + rgb * a
    base[y1:y2, x1:x2] = blended.astype(np.uint8)
    return base


def make_end_banner_clip(logo: np.ndarray | None, target_w: int, target_h: int, duration: float = 2.0):
    """Create a 2-second black end banner with logo and text."""
    from moviepy import ImageClip
    
    frame = np.zeros((target_h, target_w, 3), dtype=np.uint8)
    pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)
    
    text = "Watch full series in www.dramo.club"
    
    try:
        font_size = int(target_w * 0.055)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
        
    lines = textwrap.wrap(text, width=25)
    total_h = 0
    line_data = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        line_data.append((line, w, h))
        total_h += h + 20
        
    curr_y = (target_h - total_h) // 2
    for line, w, h in line_data:
        tx = (target_w - w) // 2
        draw.text((tx, curr_y), line, font=font, fill=(255, 255, 255))
        curr_y += h + 20
        
    banner_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    if logo is not None:
        lh, lw = logo.shape[:2]
        pad_bottom = 40
        lx = (target_w - lw) // 2
        ly = target_h - lh - pad_bottom
        alpha_composite_onto(banner_bgr, logo, lx, ly, base_is_bgr=True)
        
    banner_rgb = cv2.cvtColor(banner_bgr, cv2.COLOR_BGR2RGB)
    return ImageClip(banner_rgb).with_duration(duration).with_fps(30)


# ── main pipeline ─────────────────────────────────────────────────────────────

def process_clip(path: str, url_bar: np.ndarray, logo: np.ndarray | None,
                 target_w: int, target_h: int, duration: float) -> VideoFileClip | None:
    """
    Load one video, pick a random segment, flip horizontally, add overlays.
    Returns a processed VideoFileClip or None on error.
    """
    try:
        clip = VideoFileClip(path)
    except Exception as exc:
        print(f"  [SKIP] Cannot open {path}: {exc}")
        return None

    total = clip.duration
    if total < duration + 1:
        start = 0.0
    else:
        start = random.uniform(0, total - duration - 1)

    clip = clip.subclipped(start, start + duration)

    # ── resize to target (cover, then crop) ──
    cw, ch = clip.size
    scale = max(target_w / cw, target_h / ch)
    new_w, new_h = int(cw * scale), int(ch * scale)

    clip = clip.resized((new_w, new_h))

    # Centre-crop
    x_off = (new_w - target_w) // 2
    y_off = (new_h - target_h) // 2
    clip = clip.cropped(x1=x_off, y1=y_off, width=target_w, height=target_h)

    # ── horizontal flip ──
    clip = clip.with_effects([MirrorX()])

    bar_h = url_bar.shape[0]
    logo_h = logo.shape[0] if logo is not None else 0
    logo_w = logo.shape[1] if logo is not None else 0

    def add_overlays(frame: np.ndarray) -> np.ndarray:
        frame = frame.copy()
        # URL bar at the very top
        frame = alpha_composite_onto(frame, url_bar, 0, 0)
        # Logo bottom-center (updated to match app.py)
        if logo is not None:
            pad_bottom = 40
            lx = (target_w - logo_w) // 2
            ly = target_h - logo_h - pad_bottom
            frame = alpha_composite_onto(frame, logo, lx, ly)
        return frame

    clip = clip.image_transform(add_overlays)
    return clip


def main():
    print("=" * 60)
    print("  Dramo Club Trailer Generator")
    print("=" * 60)

    # Collect videos
    all_videos = collect_video_files(SERIES_ROOT)
    if not all_videos:
        sys.exit(f"No video files found under {SERIES_ROOT}")
    print(f"Found {len(all_videos)} video files.")

    random.shuffle(all_videos)
    selected = all_videos[:MAX_CLIPS]
    print(f"Selected {len(selected)} clips for the trailer.")

    target_w, target_h = TARGET_SIZE

    # Ensure cache directories exist
    config.ensure_dirs()

    # Build overlays using cache for performance
    url_bar_h = max(55, int(target_h * 0.055))
    url_bar = make_url_bar_image(target_w, url_bar_h, use_cache=True)

    logo_w_px = int(target_w * config.LOGO_WIDTH_PERCENT)
    logo = make_logo_image(LOGO_PATH, logo_w_px, use_cache=True)

    # Process clips
    processed = []
    for i, vid in enumerate(selected, 1):
        show_name = os.path.basename(os.path.dirname(vid))
        print(f"  [{i}/{len(selected)}] {show_name} – {os.path.basename(vid)}")
        clip = process_clip(vid, url_bar, logo, target_w, target_h, float(CLIP_DURATION))
        if clip is not None:
            processed.append(clip)

    if not processed:
        sys.exit("All clips failed to load. Check your series folder paths.")

    print(f"\nConcatenating {len(processed)} clips …")

    # Add end banner
    end_banner = make_end_banner_clip(logo, target_w, target_h)
    
    final = concatenate_videoclips(processed + [end_banner], method="compose")

    print(f"Writing trailer to: {TRAILER_OUTPUT}")
    os.makedirs(os.path.dirname(TRAILER_OUTPUT), exist_ok=True)
    final.write_videofile(
        TRAILER_OUTPUT,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        threads=4,
        logger="bar",
    )
    print("\n[DONE] Trailer saved to:", TRAILER_OUTPUT)


if __name__ == "__main__":
    main()
