"""
Cache management for overlays and preprocessed sources
=======================================================
Handles pre-rendering and caching of static overlays to avoid repeated generation.
"""

import os
import hashlib
import json
from pathlib import Path
from typing import Optional, Tuple
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import config


def get_cache_key(*args) -> str:
    """Generate a cache key from arguments."""
    key_str = "_".join(str(a) for a in args)
    return hashlib.md5(key_str.encode()).hexdigest()


def get_overlay_cache_path(resolution: str, overlay_type: str) -> Path:
    """Get the cache path for a specific overlay."""
    res_dir = config.CACHE_OVERLAYS_DIR / resolution
    res_dir.mkdir(parents=True, exist_ok=True)
    return res_dir / f"{overlay_type}.png"


def make_url_bar_cached(width: int, height: int, resolution: str = "1080p") -> np.ndarray:
    """
    Create or load cached URL bar overlay.
    Applies URL_BAR_SCALE_FACTOR for magnification.
    """
    cache_path = get_overlay_cache_path(resolution, "url_bar")
    
    if cache_path.exists():
        # Load from cache
        img = Image.open(cache_path).convert("RGBA")
        return np.array(img)
    
    # Generate new overlay with magnification
    scale = 2  # Render at 2× for anti-aliasing
    scale_factor = config.URL_BAR_SCALE_FACTOR
    
    # Apply magnification to height and font
    height_scaled = int(height * scale_factor)
    W, H = width * scale, height_scaled * scale
    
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
    
    # Save to cache
    img.save(cache_path, "PNG")
    
    return np.array(img)


def make_logo_cached(logo_path: str, target_width: int, resolution: str = "1080p") -> Optional[np.ndarray]:
    """
    Create or load cached logo overlay.
    Preserves original colors by loading as RGBA and not applying transforms.
    """
    if not os.path.exists(logo_path):
        print(f"[WARN] Logo not found at {logo_path}")
        return None
    
    cache_path = get_overlay_cache_path(resolution, f"logo_{target_width}")
    
    if cache_path.exists():
        # Load from cache
        img = Image.open(cache_path).convert("RGBA")
        return np.array(img)
    
    # Load original logo and preserve colors
    img = Image.open(logo_path).convert("RGBA")
    w, h = img.size
    new_w = target_width
    new_h = int(h * new_w / w)
    
    # Resize without color changes
    img = img.resize((new_w, new_h), Image.LANCZOS)
    
    # Save to cache
    img.save(cache_path, "PNG")
    
    return np.array(img)


def verify_logo_color(cached_logo_path: Path, original_logo_path: Path) -> bool:
    """
    Verify that cached logo has same dominant color as original.
    Returns True if colors match within tolerance.
    """
    if not cached_logo_path.exists() or not original_logo_path.exists():
        return False
    
    try:
        orig = Image.open(original_logo_path).convert("RGB")
        cached = Image.open(cached_logo_path).convert("RGB")
        
        # Get dominant colors (simple average)
        orig_arr = np.array(orig)
        cached_arr = np.array(cached)
        
        orig_mean = orig_arr.mean(axis=(0, 1))
        cached_mean = cached_arr.mean(axis=(0, 1))
        
        # Check if colors are within tolerance (10 units per channel)
        diff = np.abs(orig_mean - cached_mean)
        return np.all(diff < 10)
    except Exception as e:
        print(f"[WARN] Color verification failed: {e}")
        return False


def clear_overlay_cache(resolution: Optional[str] = None):
    """Clear overlay cache for a specific resolution or all."""
    if resolution:
        res_dir = config.CACHE_OVERLAYS_DIR / resolution
        if res_dir.exists():
            for f in res_dir.glob("*.png"):
                f.unlink()
            print(f"Cleared overlay cache for {resolution}")
    else:
        if config.CACHE_OVERLAYS_DIR.exists():
            for res_dir in config.CACHE_OVERLAYS_DIR.iterdir():
                if res_dir.is_dir():
                    for f in res_dir.glob("*.png"):
                        f.unlink()
            print("Cleared all overlay caches")


def get_cache_stats() -> dict:
    """Get statistics about cached overlays."""
    stats = {
        "resolutions": {},
        "total_files": 0,
        "total_size_mb": 0.0
    }
    
    if not config.CACHE_OVERLAYS_DIR.exists():
        return stats
    
    for res_dir in config.CACHE_OVERLAYS_DIR.iterdir():
        if res_dir.is_dir():
            files = list(res_dir.glob("*.png"))
            size = sum(f.stat().st_size for f in files)
            stats["resolutions"][res_dir.name] = {
                "files": len(files),
                "size_mb": round(size / (1024 * 1024), 2)
            }
            stats["total_files"] += len(files)
            stats["total_size_mb"] += size / (1024 * 1024)
    
    stats["total_size_mb"] = round(stats["total_size_mb"], 2)
    return stats


if __name__ == "__main__":
    config.ensure_dirs()
    print("Cache utilities module")
    print(f"Cache directory: {config.CACHE_OVERLAYS_DIR}")
    print(f"Cache stats: {json.dumps(get_cache_stats(), indent=2)}")
