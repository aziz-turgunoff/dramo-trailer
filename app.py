"""
Dramo Club Trailer Generator — Web Application
================================================
Flask-based UI for generating branded trailers from TV show episodes.

Each episode folder contains:
  - *_video_no_audio.mp4   (video without audio)
  - *_original_en.m4a      (English audio)
  - *_ru.m4a               (Russian audio)
  - *_uz.m4a               (Uzbek audio)

For each selected language the pipeline:
  1. Merges video + audio per episode
  2. Picks a random segment
  3. Horizontally mirror-flips the clip
  4. Burns in the "www.dramo.club" URL bar and logo
  5. Concatenates everything into a single trailer
"""

import os
import sys
import glob
import json
import random
import re
import shutil
import tempfile
import threading
import time
import traceback
import textwrap
from pathlib import Path

from flask import (
    Flask, render_template, request, jsonify, send_file, send_from_directory
)

# ── heavy deps ───────────────────────────────────────────────────────────────
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips
from moviepy.video.fx import MirrorX, MultiplySpeed

# ── local modules ────────────────────────────────────────────────────────────
import config
import cache_utils
import ffmpeg_utils

# ── Flask app ────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.jinja_env.auto_reload = True
app.jinja_env.cache = {}

BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH      = str(config.LOGO_PATH)
OUTPUT_DIR     = str(config.OUTPUT_DIR)
TEMP_DIR       = str(config.TEMP_DIR)
TARGET_SIZE    = config.RESOLUTION_MAP[config.DEFAULT_RESOLUTION]
FPS            = config.DEFAULT_FPS
CLIP_DURATION  = config.CLIP_DURATION
VIDEO_EXTS     = {".mp4", ".mkv", ".avi", ".mov", ".wmv"}
AUDIO_EXTS     = {".m4a", ".mp3", ".aac", ".wav", ".ogg"}

# language code → display name
LANG_MAP = {
    "original_en": "English",
    "en":          "English",
    "ru":          "Russian",
    "uz":          "Uzbek",
}

# End banner translations
END_BANNER_TEXT = {
    "en": "Watch full series in www.dramo.club",
    "original_en": "Watch full series in www.dramo.club",
    "ru": "Смотрите весь сериал на www.dramo.club",
    "uz": "To'liq serialni www.dramo.club saytida tomosha qiling",
}

# ── "Reup" mode settings ───────────────────────────────────────────────────
# CTA burned onto the final 10 seconds of the reup output. Only the Uzbek
# wording was specified by the client; EN/RU are best-effort equivalents —
# adjust the strings below if different phrasing is wanted per language.
REUP_HOOK_DURATION = 10.0     # seconds cut from the end and reused as the opening hook
REUP_ZOOM_FACTOR = 1.20       # 20% zoom in on the main portion
REUP_SLOW_FACTOR = 0.88       # quarters 1 & 3 play at 88% speed (12% slower)
REUP_DARKEN_FACTOR = 0.70     # final frame brightness multiplier (30% darker)
REUP_CTA_TEXT = {
    "en": "Watch the full episode at www.dramo.club",
    "original_en": "Watch the full episode at www.dramo.club",
    "ru": "Смотрите полную серию на www.dramo.club",
    "uz": "To'liq qismini www.dramo.club da tomosha qiling.",
}

# Global state for tracking progress
progress_state = {
    "running": False,
    "percent": 0,
    "message": "",
    "error": None,
    "result_files": [],
}

# ═════════════════════════════════════════════════════════════════════════════
#  Overlay helpers
# ═════════════════════════════════════════════════════════════════════════════

def make_url_bar_image(width: int, height: int = 60, use_cache: bool = True) -> np.ndarray:
    """Pill-shaped URL bar with 'www.dramo.club'. Uses cache by default."""
    if use_cache:
        return cache_utils.make_url_bar_cached(width, height, config.DEFAULT_RESOLUTION)
    scale = 2
    W, H = width * scale, height * scale

    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Semi-transparent dark backdrop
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

    # Text
    font_size = int(H * 0.38)
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    text = "www.dramo.club"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (W - tw) // 2
    ty = (H - th) // 2 - int(H * 0.03)
    draw.text((tx, ty), text, fill=(40, 40, 40, 255), font=font)

    # Small cursor / arrow icon on right side of pill
    arrow_x = W - pad_x - int(W * 0.04)
    arrow_y = H // 2
    arrow_s = int(H * 0.10)
    draw.polygon([
        (arrow_x, arrow_y - arrow_s),
        (arrow_x + arrow_s, arrow_y),
        (arrow_x, arrow_y + arrow_s),
    ], fill=(120, 120, 120, 200))

    img = img.resize((width, height), Image.LANCZOS)
    return np.array(img)


def make_logo_image(logo_path: str, target_width: int, use_cache: bool = True) -> np.ndarray | None:
    """Load logo PNG, resize proportionally. No colour changes. Uses cache by default."""
    if use_cache:
        return cache_utils.make_logo_cached(logo_path, target_width, config.DEFAULT_RESOLUTION)
    
    if not os.path.exists(logo_path):
        return None
    # Preserve original colors by loading as RGBA and not applying transforms
    img = Image.open(logo_path).convert("RGBA")
    w, h = img.size
    new_w = target_width
    new_h = int(h * new_w / w)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    return np.array(img)


def resize_cover(clip, target_w: int, target_h: int):
    """Resize + center-crop a clip to exactly (target_w, target_h), cropping overflow (cover mode)."""
    cw, ch = clip.size
    scale = max(target_w / cw, target_h / ch)
    new_w, new_h = int(cw * scale), int(ch * scale)
    clip = clip.resized((new_w, new_h))
    x_off = (new_w - target_w) // 2
    y_off = (new_h - target_h) // 2
    return clip.cropped(x1=x_off, y1=y_off, width=target_w, height=target_h)


def alpha_composite_onto(base: np.ndarray, overlay_rgba: np.ndarray,
                         x: int, y: int, base_is_bgr: bool = False) -> np.ndarray:
    """Paste RGBA overlay onto a frame at (x, y).

    MoviePy image_transform frames are RGB (the default). Pass base_is_bgr=True
    only for OpenCV-style BGR frames so the overlay channels get swapped to match.
    """
    oh, ow = overlay_rgba.shape[:2]
    bh, bw = base.shape[:2]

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


def make_end_banner_clip(lang: str, logo: np.ndarray | None,
                         target_w: int, target_h: int, duration: float = 2.0):
    """Create a 2-second black end banner with translated text and logo."""
    from moviepy import ImageClip
    
    # Create black frame
    frame = np.zeros((target_h, target_w, 3), dtype=np.uint8)
    
    # Convert to PIL for drawing text
    pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(pil_img)
    
    text = END_BANNER_TEXT.get(lang, END_BANNER_TEXT["en"])
    
    try:
        font_size = int(target_w * 0.055)
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()
        
    # Wrap text
    lines = textwrap.wrap(text, width=25)
    
    # Calculate total height
    total_h = 0
    line_data = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        w = bbox[2] - bbox[0]
        h = bbox[3] - bbox[1]
        line_data.append((line, w, h))
        total_h += h + 20
        
    curr_y = (target_h - total_h) // 2
    for line, w, h in line_data:
        tx = (target_w - w) // 2
        draw.text((tx, curr_y), line, font=font, fill=(255, 255, 255))
        curr_y += h + 20
        
    # Convert back to BGR to apply logo
    banner_bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    
    if logo is not None:
        lh, lw = logo.shape[:2]
        pad_bottom = 40
        lx = (target_w - lw) // 2
        ly = target_h - lh - pad_bottom
        banner_bgr = alpha_composite_onto(banner_bgr, logo, lx, ly, base_is_bgr=True)
        
    # Convert back to RGB for MoviePy
    banner_rgb = cv2.cvtColor(banner_bgr, cv2.COLOR_BGR2RGB)
    clip = ImageClip(banner_rgb).with_duration(duration)
    return clip


# ═════════════════════════════════════════════════════════════════════════════
#  Episode discovery
# ═════════════════════════════════════════════════════════════════════════════

def natural_sort_key(s):
    """Sort strings with embedded numbers naturally."""
    return [int(c) if c.isdigit() else c.lower()
            for c in re.split(r'(\d+)', s)]


def discover_episodes(folder_path: str) -> list[dict]:
    """
    Scan folder_path for episode sub-folders.
    Returns a list of dicts: {name, path, video, audios: {lang_code: path}}.
    """
    episodes = []
    if not os.path.isdir(folder_path):
        return episodes

    for entry in sorted(os.listdir(folder_path), key=natural_sort_key):
        ep_dir = os.path.join(folder_path, entry)
        if not os.path.isdir(ep_dir):
            continue

        video_file = None
        audios = {}

        for fname in os.listdir(ep_dir):
            fpath = os.path.join(ep_dir, fname)
            ext = os.path.splitext(fname)[1].lower()

            if ext in VIDEO_EXTS and "_video_no_audio" in fname.lower():
                video_file = fpath
            elif ext in AUDIO_EXTS:
                # Detect language from filename
                base = os.path.splitext(fname)[0].lower()
                if base.endswith("_original_en"):
                    audios["original_en"] = fpath
                elif base.endswith("_ru"):
                    audios["ru"] = fpath
                elif base.endswith("_uz"):
                    audios["uz"] = fpath
                elif base.endswith("_en"):
                    audios["en"] = fpath
                else:
                    # Unknown language; use the suffix after the last _
                    parts = base.rsplit("_", 1)
                    if len(parts) == 2:
                        audios[parts[1]] = fpath

        if video_file:
            episodes.append({
                "name": entry,
                "path": ep_dir,
                "video": video_file,
                "audios": audios,
            })

    return episodes


# ═════════════════════════════════════════════════════════════════════════════
#  Video processing pipeline
# ═════════════════════════════════════════════════════════════════════════════

def merge_video_audio(video_path: str, audio_path: str, out_path: str, use_ffmpeg: bool = True):
    """Combine a silent video with an audio track. Uses ffmpeg by default for speed."""
    if use_ffmpeg and ffmpeg_utils.check_ffmpeg():
        success = ffmpeg_utils.merge_video_audio_ffmpeg(video_path, audio_path, out_path)
        if success:
            return
    
    # Fallback to moviepy
    video = VideoFileClip(video_path)
    audio = AudioFileClip(audio_path)
    # Trim to shorter of the two
    dur = min(video.duration, audio.duration)
    video = video.subclipped(0, dur)
    audio = audio.subclipped(0, dur)
    final = video.with_audio(audio)
    final.write_videofile(out_path, codec="libx264", audio_codec="aac",
                          logger=None, threads=2)
    video.close()
    audio.close()
    final.close()


def add_narration_to_video(video_path: str, narration_audio_path: str, out_path: str):
    """Mix narration audio with existing video audio (lower video volume, add narration on top)."""
    try:
        # Use ffmpeg for audio mixing if available
        if ffmpeg_utils.check_ffmpeg():
            import subprocess
            # Mix: lower original audio to 20%, narration at 100%
            cmd = [
                'ffmpeg', '-y', '-i', video_path, '-i', narration_audio_path,
                '-filter_complex', '[0:a]volume=0.2[a0];[1:a]volume=1.0[a1];[a0][a1]amix=inputs=2:duration=first',
                '-c:v', 'copy', '-c:a', 'aac', '-shortest', out_path
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return
        
        # Fallback to moviepy
        video = VideoFileClip(video_path)
        narration = AudioFileClip(narration_audio_path)
        
        # Lower original audio volume to 20%
        if video.audio:
            original_audio = video.audio.with_volume_scaled(0.2)
        else:
            original_audio = None
        
        # Mix narration (100% volume) with lowered original audio
        if original_audio:
            from moviepy.audio.AudioClip import CompositeAudioClip
            mixed_audio = CompositeAudioClip([original_audio, narration])
        else:
            mixed_audio = narration
        
        # Set duration to video duration
        mixed_audio = mixed_audio.with_duration(video.duration)
        final = video.with_audio(mixed_audio)
        
        final.write_videofile(out_path, codec="libx264", audio_codec="aac",
                            logger=None, threads=4)
        
        video.close()
        narration.close()
        if original_audio:
            original_audio.close()
        mixed_audio.close()
        final.close()
        
    except Exception as e:
        print(f"Error adding narration: {e}")
        # If mixing fails, just copy the original video
        import shutil
        shutil.copy2(video_path, out_path)


def process_single_clip(merged_path: str, url_bar: np.ndarray,
                        logo: np.ndarray | None,
                        target_w: int, target_h: int,
                        clip_duration: float | None = None) -> VideoFileClip | None:
    """Load merged video, (optional: clip segment), flip, overlay."""
    try:
        clip = VideoFileClip(merged_path)
    except Exception:
        return None

    total = clip.duration
    if clip_duration:
        if total < clip_duration + 1:
            start = 0.0
            end = min(clip_duration, total)
        else:
            start = random.uniform(0, total - clip_duration - 1)
            end = start + clip_duration
        clip = clip.subclipped(start, end)

    # Resize + centre-crop (cover)
    clip = resize_cover(clip, target_w, target_h)

    # Horizontal flip
    clip = clip.with_effects([MirrorX()])

    logo_h = logo.shape[0] if logo is not None else 0
    logo_w = logo.shape[1] if logo is not None else 0

    def add_overlays(frame):
        frame = frame.copy()
        # URL bar at top
        alpha_composite_onto(frame, url_bar, 0, 0)
        # Logo bottom-center
        if logo is not None:
            pad_bottom = 40
            lx = (target_w - logo_w) // 2
            ly = target_h - logo_h - pad_bottom
            alpha_composite_onto(frame, logo, lx, ly)
        return frame

    clip = clip.image_transform(add_overlays)
    return clip


def make_cta_overlay(text: str, target_w: int) -> np.ndarray:
    """Build a translucent rounded bar with wrapped white CTA text. Returns RGBA, sized to fit the text."""
    font_size = max(20, int(target_w * 0.052))
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    probe = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    lines = textwrap.wrap(text, width=26) or [text]
    line_sizes = []
    for line in lines:
        bbox = probe.textbbox((0, 0), line, font=font)
        line_sizes.append((bbox[2] - bbox[0], bbox[3] - bbox[1]))

    pad_x, pad_y, line_gap = 30, 20, 10
    max_line_w = max(w for w, h in line_sizes)
    bar_w = min(target_w - 40, max_line_w + pad_x * 2)
    bar_h = sum(h for w, h in line_sizes) + line_gap * (len(lines) - 1) + pad_y * 2

    img = Image.new("RGBA", (bar_w, bar_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([0, 0, bar_w, bar_h], radius=18, fill=(15, 15, 15, 195))

    cy = pad_y
    for line, (lw, lh) in zip(lines, line_sizes):
        tx = (bar_w - lw) // 2
        draw.text((tx, cy), line, font=font, fill=(255, 255, 255, 255))
        cy += lh + line_gap

    return np.array(img)


def process_reup_episode(merged_path: str, url_bar: np.ndarray,
                         logo: np.ndarray | None, lang: str,
                         target_w: int, target_h: int):
    """
    "Reup" mode — heavily transformed repost of a full episode:
      1. Cut the last REUP_HOOK_DURATION seconds off the end.
      2. Zoom in REUP_ZOOM_FACTOR on the remaining (main) portion.
      3-6. Split the main portion into 4 equal quarters; quarters 1 & 3 are
           slowed by REUP_SLOW_FACTOR, quarters 2 & 4 stay at normal speed.
      7. Darken the whole assembled video by REUP_DARKEN_FACTOR.
      8. Prepend the (unprocessed) cut segment to the front as an opening hook.
      9. Mirror the entire assembled video horizontally.
      10. Burn in the standard dramo.club URL bar + logo.
      11. Burn a CTA line onto the last REUP_HOOK_DURATION seconds of the timeline.

    Returns (result_clip, source_clip) — the caller must close BOTH (concatenate_videoclips
    builds a CompositeVideoClip whose close() does not cascade into source_clip's reader).
    Returns (None, None) if the source file can't be opened.
    """
    try:
        clip = VideoFileClip(merged_path)
    except Exception:
        return None, None

    total = clip.duration
    hook_dur = REUP_HOOK_DURATION
    if total <= hook_dur * 2:
        # Very short source: keep the hook proportionate instead of eating the whole clip.
        hook_dur = max(0.5, total * 0.15)
    # Defensive clamp: guarantee a positive main_dur even for pathologically short sources
    # (e.g. a corrupted/truncated merge) instead of feeding a negative subclip bound downstream.
    hook_dur = min(hook_dur, max(0.0, total - 0.5))
    main_dur = total - hook_dur

    if hook_dur > 0:
        hook_clip = clip.subclipped(main_dur, total)
    else:
        hook_clip = None
    main_clip = clip.subclipped(0, main_dur)

    # Step 2: zoom in on the main portion only (native resolution, before quartering)
    cw, ch = main_clip.size
    zoomed = main_clip.resized(REUP_ZOOM_FACTOR)
    zw, zh = zoomed.size
    zoomed = zoomed.cropped(width=cw, height=ch, x_center=zw / 2, y_center=zh / 2)

    # Steps 3-6: quarter split with alternating slow/normal speed
    q_dur = main_dur / 4.0
    if q_dur > 0.2:
        bounds = [0, q_dur, 2 * q_dur, 3 * q_dur, main_dur]
        quarters = [zoomed.subclipped(bounds[i], bounds[i + 1]) for i in range(4)]
        quarters[0] = quarters[0].with_effects([MultiplySpeed(REUP_SLOW_FACTOR)])
        quarters[2] = quarters[2].with_effects([MultiplySpeed(REUP_SLOW_FACTOR)])
        main_processed = concatenate_videoclips(quarters, method="compose")
    else:
        main_processed = zoomed

    # Step 8: prepend the raw cut segment as the opening hook
    if hook_clip is not None:
        assembled = concatenate_videoclips([hook_clip, main_processed], method="compose")
    else:
        assembled = main_processed

    # Resize + centre-crop to the target frame (cover mode), uniformly
    assembled = resize_cover(assembled, target_w, target_h)

    # Step 9: mirror the whole assembled video
    assembled = assembled.with_effects([MirrorX()])

    # Step 7 + Step 10: darken 30% and burn in URL bar / logo (unchanged from full-episode mode)
    logo_h = logo.shape[0] if logo is not None else 0
    logo_w = logo.shape[1] if logo is not None else 0

    def add_dark_and_branding(frame):
        frame = (frame.astype(np.float32) * REUP_DARKEN_FACTOR).astype(np.uint8)
        alpha_composite_onto(frame, url_bar, 0, 0)
        if logo is not None:
            pad_bottom = 40
            lx = (target_w - logo_w) // 2
            ly = target_h - logo_h - pad_bottom
            alpha_composite_onto(frame, logo, lx, ly)
        return frame

    assembled = assembled.image_transform(add_dark_and_branding)

    # Step 11: burn the CTA text onto the last REUP_HOOK_DURATION seconds of the final timeline
    final_dur = assembled.duration
    cta_dur = min(REUP_HOOK_DURATION, final_dur)
    cta_text = REUP_CTA_TEXT.get(lang, REUP_CTA_TEXT["en"])
    cta_overlay = make_cta_overlay(cta_text, target_w)
    cta_x = (target_w - cta_overlay.shape[1]) // 2
    cta_y = int(target_h * 0.46)

    def add_cta(frame):
        frame = frame.copy()
        alpha_composite_onto(frame, cta_overlay, cta_x, cta_y)
        return frame

    body = assembled.subclipped(0, final_dur - cta_dur)
    tail = assembled.subclipped(final_dur - cta_dur, final_dur).image_transform(add_cta)
    result = concatenate_videoclips([body, tail], method="compose")
    return result, clip


def generate_trailer(folder_path: str, num_episodes: int,
                     languages: list[str], clip_duration: int = 5, mode: str = "trailer",
                     narration_ru: str = "", narration_uz: str = "", narration_gender: str = "Male"):
    """Main pipeline: discover → merge → (clip if trailer mode) → concat/individual → export."""
    global progress_state
    progress_state["running"] = True
    progress_state["percent"] = 0
    progress_state["message"] = "Scanning episodes..."
    progress_state["error"] = None
    progress_state["result_files"] = []

    try:
        # Generate TTS narration files if provided
        narration_files = {}
        if narration_ru or narration_uz:
            from tts_utils import TrailerTTS
            progress_state["message"] = "Generating narration voiceovers..."
            tts = TrailerTTS()
            
            if narration_ru:
                narration_ru_path = os.path.join(config.TTS_CACHE_DIR, "narration_ru.mp3")
                if tts.generate_speech(narration_ru, narration_ru_path, lang='ru', gender=narration_gender):
                    narration_files['ru'] = narration_ru_path
            
            if narration_uz:
                narration_uz_path = os.path.join(config.TTS_CACHE_DIR, "narration_uz.mp3")
                if tts.generate_speech(narration_uz, narration_uz_path, lang='uz', gender=narration_gender):
                    narration_files['uz'] = narration_uz_path

        episodes = discover_episodes(folder_path)
        if not episodes:
            raise ValueError(f"No episode folders found in: {folder_path}")

        # Detect available languages from the first episode
        available_langs = set()
        for ep in episodes:
            available_langs.update(ep["audios"].keys())

        # Filter requested languages
        if not languages:
            languages = sorted(available_langs)
        else:
            languages = [l for l in languages if l in available_langs]
            if not languages:
                raise ValueError(
                    f"None of the selected languages found. "
                    f"Available: {sorted(available_langs)}"
                )

        # Pick episodes
        if mode == "trailer":
            # For random trailer, pick a subset
            if num_episodes > 0 and num_episodes < len(episodes):
                selected = random.sample(episodes, num_episodes)
                selected.sort(key=lambda e: natural_sort_key(e["name"]))
            else:
                selected = episodes
        else:
            # Full episodes mode: usually use first 'num_episodes'
            selected = episodes[:num_episodes] if num_episodes > 0 else episodes

        total_steps = len(selected) * len(languages) + (len(languages) if mode == "trailer" else 0)
        step = 0

        os.makedirs(OUTPUT_DIR, exist_ok=True)
        os.makedirs(TEMP_DIR, exist_ok=True)
        config.ensure_dirs()

        target_w, target_h = TARGET_SIZE
        url_bar_h = max(55, int(target_h * 0.055))
        # Use cached overlays for performance
        url_bar = make_url_bar_image(target_w, url_bar_h, use_cache=True)
        logo_w_px = int(target_w * config.LOGO_WIDTH_PERCENT)
        logo = make_logo_image(LOGO_PATH, logo_w_px, use_cache=True)

        series_name = os.path.basename(folder_path.rstrip("/\\"))
        result_files = []

        is_trailer = (mode == "trailer")
        is_reup = (mode == "reup")

        for lang in languages:
            lang_display = LANG_MAP.get(lang, lang.upper())
            progress_state["message"] = f"Processing {lang_display}..."

            # Create language-specific folder
            lang_code_fixed = "EN" if lang.lower().endswith("en") else lang.upper()
            lang_dir_name = f"[{lang_code_fixed}] {series_name}"
            lang_dir_path = os.path.join(OUTPUT_DIR, lang_dir_name)
            os.makedirs(lang_dir_path, exist_ok=True)

            processed_clips = []

            for i, ep in enumerate(selected):
                step += 1
                pct = int(step / total_steps * 95)
                progress_state["percent"] = pct
                progress_state["message"] = (
                    f"[{lang_display}] Episode {i+1}/{len(selected)}: "
                    f"{ep['name']}"
                )

                audio_path = ep["audios"].get(lang)
                if not audio_path:
                    continue

                # Merge video + audio into temp file
                merged_fn = f"merged_{lang}_{i}.mp4"
                merged_path = os.path.join(TEMP_DIR, merged_fn)

                try:
                    merge_video_audio(ep["video"], audio_path, merged_path)
                except Exception as exc:
                    print(f"[SKIP] merge failed {ep['name']}: {exc}")
                    continue

                if is_reup:
                    # Reup mode: fully self-contained transform, written per-episode
                    try:
                        reup_clip, reup_source = process_reup_episode(
                            merged_path, url_bar, logo, lang, target_w, target_h
                        )
                        if reup_clip is not None:
                            out_fn = f"reup_{ep['name'].lower().replace(' ', '_')}_{lang}.mp4"
                            out_path = os.path.join(lang_dir_path, out_fn)

                            progress_state["message"] = f"[{lang_display}] Writing {ep['name']} (Reup)..."
                            reup_clip.write_videofile(
                                out_path, fps=FPS, codec="libx264",
                                audio_codec="aac", threads=4, logger=None,
                            )
                            reup_clip.close()
                            reup_source.close()

                            rel_fn = os.path.join(lang_dir_name, out_fn)
                            result_files.append({
                                "language": f"{lang_display} (Reup) - {ep['name']}",
                                "filename": rel_fn,
                                "path": out_path,
                                "size_mb": round(os.path.getsize(out_path) / (1024*1024), 1),
                            })
                    except Exception as exc:
                        print(f"[SKIP] reup failed {ep['name']}: {exc}")
                    continue

                # Process the clip (Pass 0 to duration if full episode mode)
                clip_dur_actual = float(clip_duration) if is_trailer else None
                clip = process_single_clip(
                    merged_path, url_bar, logo,
                    target_w, target_h, clip_dur_actual
                )

                if clip is not None:
                    if is_trailer:
                        processed_clips.append(clip) # Add to trailer sequence
                    else:
                        # Full episode mode: Add end banner (2 sec) to each episode (NO NARRATION)
                        end_banner = make_end_banner_clip(lang, logo, target_w, target_h, duration=2.0).with_fps(FPS)
                        final_ep_clip = concatenate_videoclips([clip, end_banner], method="compose")

                        # Full episode mode: generate individual video right now.
                        out_fn = f"episode_{ep['name'].lower().replace(' ', '_')}_{lang}.mp4"
                        out_path = os.path.join(lang_dir_path, out_fn)

                        progress_state["message"] = f"[{lang_display}] Writing {ep['name']}..."
                        final_ep_clip.write_videofile(
                            out_path, fps=FPS, codec="libx264",
                            audio_codec="aac", threads=4, logger=None,
                        )
                        final_ep_clip.close()
                        clip.close()
                        end_banner.close()

                        rel_fn = os.path.join(lang_dir_name, out_fn)
                        result_files.append({
                            "language": f"{lang_display} - {ep['name']}",
                            "filename": rel_fn,
                            "path": out_path,
                            "size_mb": round(os.path.getsize(out_path) / (1024*1024), 1),
                        })

            if is_trailer and processed_clips:
                # Concatenate for trailer mode
                step += 1
                pct = int(step / total_steps * 95)
                progress_state["percent"] = pct
                progress_state["message"] = (
                    f"[{lang_display}] Concatenating {len(processed_clips)} clips..."
                )

                # Add ONE end banner at the very end of the trailer
                end_banner = make_end_banner_clip(lang, logo, target_w, target_h, duration=2.0).with_fps(FPS)
                final = concatenate_videoclips(processed_clips + [end_banner], method="compose")

                out_fn = f"{series_name}_trailer_{lang}.mp4"
                out_path = os.path.join(lang_dir_path, out_fn)

                progress_state["message"] = f"[{lang_display}] Writing trailer..."
                
                # Add narration if available for this language
                if lang in narration_files:
                    temp_video_path = os.path.join(TEMP_DIR, f"temp_trailer_no_narration_{lang}.mp4")
                    final.write_videofile(
                        temp_video_path, fps=FPS, codec="libx264",
                        audio_codec="aac", threads=4, logger=None,
                    )
                    final.close()
                    
                    # Mix narration with video audio
                    add_narration_to_video(temp_video_path, narration_files[lang], out_path)
                    os.remove(temp_video_path)
                else:
                    final.write_videofile(
                        out_path, fps=FPS, codec="libx264",
                        audio_codec="aac", threads=4, logger=None,
                    )
                    final.close()
                
                for c in processed_clips:
                    c.close()
                end_banner.close()

                rel_fn = os.path.join(lang_dir_name, out_fn)
                result_files.append({
                    "language": f"{lang_display} (Full Trailer)",
                    "filename": rel_fn,
                    "path": out_path,
                    "size_mb": round(os.path.getsize(out_path) / (1024*1024), 1),
                })
                
                # Generate 12-minute trailer for YouTube/Facebook ads (with narration)
                if lang in narration_files:
                    progress_state["message"] = f"[{lang_display}] Creating 12-minute trailer..."
                    
                    # Create longer clips (12 minutes = 720 seconds total)
                    # Use all episodes and create longer clips
                    long_clips = []
                    target_duration = 720  # 12 minutes
                    clip_duration_long = target_duration / len(selected)  # Divide equally
                    
                    for i, ep in enumerate(selected):
                        audio_path = ep["audios"].get(lang)
                        if not audio_path:
                            continue
                        
                        merged_fn = f"merged_12min_{lang}_{i}.mp4"
                        merged_path = os.path.join(TEMP_DIR, merged_fn)
                        
                        try:
                            merge_video_audio(ep["video"], audio_path, merged_path)
                            clip_long = process_single_clip(
                                merged_path, url_bar, logo,
                                target_w, target_h, clip_duration_long
                            )
                            if clip_long is not None:
                                long_clips.append(clip_long)
                        except Exception as exc:
                            print(f"[SKIP] 12min clip failed {ep['name']}: {exc}")
                            continue
                    
                    if long_clips:
                        # Concatenate long clips
                        end_banner_long = make_end_banner_clip(lang, logo, target_w, target_h, duration=2.0).with_fps(FPS)
                        final_long = concatenate_videoclips(long_clips + [end_banner_long], method="compose")
                        
                        out_fn_long = f"{series_name}_12min_trailer_{lang}.mp4"
                        out_path_long = os.path.join(lang_dir_path, out_fn_long)
                        
                        progress_state["message"] = f"[{lang_display}] Writing 12-minute trailer..."
                        
                        # Write temp video then add narration
                        temp_video_path_long = os.path.join(TEMP_DIR, f"temp_12min_no_narration_{lang}.mp4")
                        final_long.write_videofile(
                            temp_video_path_long, fps=FPS, codec="libx264",
                            audio_codec="aac", threads=4, logger=None,
                        )
                        final_long.close()
                        
                        # Mix narration with video audio
                        add_narration_to_video(temp_video_path_long, narration_files[lang], out_path_long)
                        os.remove(temp_video_path_long)
                        
                        for c in long_clips:
                            c.close()
                        end_banner_long.close()
                        
                        rel_fn_long = os.path.join(lang_dir_name, out_fn_long)
                        result_files.append({
                            "language": f"{lang_display} (12-Minute Trailer)",
                            "filename": rel_fn_long,
                            "path": out_path_long,
                            "size_mb": round(os.path.getsize(out_path_long) / (1024*1024), 1),
                        })

        # Cleanup temp
        progress_state["percent"] = 95
        progress_state["message"] = "Cleaning up temporary files..."
        shutil.rmtree(TEMP_DIR, ignore_errors=True)

        progress_state["percent"] = 100
        progress_state["message"] = "Done!"
        progress_state["result_files"] = result_files

    except Exception as e:
        progress_state["error"] = str(e)
        progress_state["message"] = f"Error: {e}"
        traceback.print_exc()
    finally:
        progress_state["running"] = False


# ═════════════════════════════════════════════════════════════════════════════
#  Flask routes
# ═════════════════════════════════════════════════════════════════════════════

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/test-reload")
def test_reload():
    """Test route to force template reload."""
    import os
    template_path = os.path.join(app.root_path, 'templates', 'index.html')
    with open(template_path, 'r', encoding='utf-8') as f:
        content = f.read()
    return content


@app.route("/api/scan", methods=["POST"])
def api_scan():
    """Scan a folder for episodes and return the structure."""
    data = request.get_json()
    folder = data.get("folder", "").strip()
    if not folder or not os.path.isdir(folder):
        return jsonify({"error": "Invalid folder path"}), 400

    episodes = discover_episodes(folder)
    if not episodes:
        return jsonify({"error": "No episode folders found in the given path"}), 400

    # Collect available languages
    all_langs = set()
    for ep in episodes:
        all_langs.update(ep["audios"].keys())

    lang_list = []
    for lc in sorted(all_langs):
        lang_list.append({
            "code": lc,
            "name": LANG_MAP.get(lc, lc.upper()),
        })

    return jsonify({
        "series_name": os.path.basename(folder.rstrip("/\\")),
        "total_episodes": len(episodes),
        "episodes": [{"name": e["name"], "has_video": bool(e["video"]),
                       "languages": list(e["audios"].keys())} for e in episodes],
        "available_languages": lang_list,
    })


@app.route("/api/generate", methods=["POST"])
def api_generate():
    """Start trailer generation in a background thread."""
    global progress_state
    if progress_state["running"]:
        return jsonify({"error": "Generation already in progress"}), 409

    data = request.get_json()
    folder = data.get("folder", "").strip()
    num_eps = int(data.get("num_episodes", 0))
    languages = data.get("languages", [])
    clip_dur = int(data.get("clip_duration", CLIP_DURATION))
    mode = data.get("mode", "trailer")
    
    # Get narration parameters
    narration_ru = data.get("narration_ru", "").strip()
    narration_uz = data.get("narration_uz", "").strip()
    narration_gender = data.get("narration_gender", "Male")

    if not folder or not os.path.isdir(folder):
        return jsonify({"error": "Invalid folder path"}), 400

    thread = threading.Thread(
        target=generate_trailer,
        args=(folder, num_eps, languages, clip_dur, mode, narration_ru, narration_uz, narration_gender),
        daemon=True,
    )
    thread.start()

    return jsonify({"status": "started"})


@app.route("/api/progress")
def api_progress():
    """Return current generation progress."""
    return jsonify(progress_state)


@app.route("/api/download/<path:filename>")
def api_download(filename):
    """Download a generated trailer (handles nested folders)."""
    return send_from_directory(OUTPUT_DIR, filename, as_attachment=True)


@app.route("/logo")
def serve_logo():
    """Serve the logo image for preview."""
    if os.path.exists(LOGO_PATH):
        return send_file(LOGO_PATH, mimetype="image/png")
    return "", 404


@app.route("/api/tts/test", methods=["POST"])
def api_tts_test():
    """Test TTS narration generation."""
    try:
        from tts_utils import TrailerTTS
        
        data = request.get_json()
        text = data.get("text", "").strip()
        lang = data.get("lang", "en")
        gender = data.get("gender", "Male")
        
        if not text:
            return jsonify({"error": "No text provided"}), 400
        
        # Generate TTS
        tts = TrailerTTS()
        output_path = os.path.join(config.TTS_CACHE_DIR, "web_test.mp3")
        
        result = tts.generate_speech(
            text=text,
            output_path=output_path,
            lang=lang,
            gender=gender
        )
        
        if not result:
            return jsonify({"error": "TTS generation failed"}), 500
        
        # Return URL to audio file
        return jsonify({
            "success": True,
            "audio_url": "/api/tts/audio/web_test.mp3"
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tts/generate-all", methods=["POST"])
def api_tts_generate_all():
    """Generate TTS narration for all 3 languages at once."""
    try:
        from tts_utils import TrailerTTS
        
        data = request.get_json()
        text_en = data.get("text_en", "").strip()
        text_ru = data.get("text_ru", "").strip()
        text_uz = data.get("text_uz", "").strip()
        gender = data.get("gender", "Male")
        
        if not text_en and not text_ru and not text_uz:
            return jsonify({"error": "No text provided for any language"}), 400
        
        tts = TrailerTTS()
        results = {}
        
        # Generate English
        if text_en:
            output_path_en = os.path.join(config.TTS_CACHE_DIR, "web_narration_en.mp3")
            result_en = tts.generate_speech(
                text=text_en,
                output_path=output_path_en,
                lang='en',
                gender=gender
            )
            if result_en:
                results["audio_en"] = "/api/tts/audio/web_narration_en.mp3"
        
        # Generate Russian
        if text_ru:
            output_path_ru = os.path.join(config.TTS_CACHE_DIR, "web_narration_ru.mp3")
            result_ru = tts.generate_speech(
                text=text_ru,
                output_path=output_path_ru,
                lang='ru',
                gender=gender
            )
            if result_ru:
                results["audio_ru"] = "/api/tts/audio/web_narration_ru.mp3"
        
        # Generate Uzbek
        if text_uz:
            output_path_uz = os.path.join(config.TTS_CACHE_DIR, "web_narration_uz.mp3")
            result_uz = tts.generate_speech(
                text=text_uz,
                output_path=output_path_uz,
                lang='uz',
                gender=gender
            )
            if result_uz:
                results["audio_uz"] = "/api/tts/audio/web_narration_uz.mp3"
        
        if not results:
            return jsonify({"error": "All TTS generations failed"}), 500
        
        results["success"] = True
        return jsonify(results)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/tts/audio/<filename>")
def api_tts_audio(filename):
    """Serve generated TTS audio files."""
    try:
        audio_path = os.path.join(config.TTS_CACHE_DIR, filename)
        if os.path.exists(audio_path):
            return send_file(audio_path, mimetype="audio/mpeg")
        return "", 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/copyright/check")
def api_copyright_check():
    """Check copyright safety of generated trailers."""
    try:
        from copyright_mitigation import CopyrightMitigation
        
        cm = CopyrightMitigation()
        unsafe = cm.list_unsafe_trailers()
        total = len(cm.manifest.get("trailers", []))
        safe = total - len(unsafe)
        
        return jsonify({
            "success": True,
            "total_trailers": total,
            "safe_count": safe,
            "unsafe_count": len(unsafe),
            "unsafe_trailers": unsafe
        })
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    config.ensure_dirs()
    print("="*60)
    print("  Dramo Club Trailer Generator")
    print("  http://localhost:5001")
    print("="*60)
    app.run(debug=True, host="0.0.0.0", port=5001)
