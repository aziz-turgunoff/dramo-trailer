"""
FFmpeg utility wrappers for efficient video processing
=======================================================
Provides high-performance video operations using ffmpeg directly.
"""

import os
import subprocess
import json
from pathlib import Path
from typing import Optional, List, Tuple
import config


def check_ffmpeg() -> bool:
    """Check if ffmpeg is available."""
    try:
        subprocess.run(
            [config.FFMPEG_PATH, "-version"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def check_hwaccel() -> bool:
    """Check if hardware acceleration is available."""
    if not config.USE_HARDWARE_ACCEL:
        return False
    try:
        result = subprocess.run(
            [config.FFMPEG_PATH, "-encoders"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return config.HWACCEL_ENCODER in result.stdout
    except:
        return False


def get_video_info(video_path: str) -> Optional[dict]:
    """Get video metadata using ffprobe."""
    try:
        result = subprocess.run(
            [
                config.FFPROBE_PATH,
                "-v", "quiet",
                "-print_format", "json",
                "-show_format",
                "-show_streams",
                video_path
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        return json.loads(result.stdout)
    except:
        return None


def apply_overlays_ffmpeg(
    input_path: str,
    output_path: str,
    url_bar_path: str,
    logo_path: Optional[str],
    target_w: int,
    target_h: int,
    start_time: float = 0,
    duration: Optional[float] = None,
    mirror: bool = True
) -> bool:
    """
    Apply overlays using ffmpeg filter_complex.
    Much faster than frame-by-frame Python processing.
    """
    filters = []
    
    # Scale and crop to target size (cover mode)
    filters.append(f"scale=w={target_w}:h={target_h}:force_original_aspect_ratio=increase")
    filters.append(f"crop={target_w}:{target_h}")
    
    # Mirror horizontally if requested
    if mirror:
        filters.append("hflip")
    
    # Build filter chain
    filter_str = ",".join(filters)
    
    # Overlay URL bar at top
    filter_str += f"[v];[v][1:v]overlay=0:0[v2]"
    
    # Overlay logo if provided
    if logo_path and os.path.exists(logo_path):
        filter_str += f";[v2][2:v]overlay=(W-w)/2:H-h-40"
        inputs = ["-i", input_path, "-i", url_bar_path, "-i", logo_path]
    else:
        filter_str = filter_str.replace("[v2]", "")
        inputs = ["-i", input_path, "-i", url_bar_path]
    
    # Build command
    cmd = [config.FFMPEG_PATH, "-y"]
    
    # Input seeking (faster than output seeking)
    if start_time > 0:
        cmd.extend(["-ss", str(start_time)])
    
    cmd.extend(inputs)
    
    if duration:
        cmd.extend(["-t", str(duration)])
    
    # Encoder selection
    if config.USE_HARDWARE_ACCEL and check_hwaccel():
        encoder = config.HWACCEL_ENCODER
        cmd.extend([
            "-filter_complex", filter_str,
            "-c:v", encoder,
            "-preset", "fast",
            "-b:v", "5M"
        ])
    else:
        encoder = "libx264"
        cmd.extend([
            "-filter_complex", filter_str,
            "-c:v", encoder,
            "-preset", config.INTERMEDIATE_PRESET,
            "-crf", str(config.INTERMEDIATE_CRF)
        ])
    
    cmd.extend([
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        output_path
    ])
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError as e:
        print(f"FFmpeg error: {e}")
        return False


def concat_videos_ffmpeg(
    input_paths: List[str],
    output_path: str,
    use_concat_demuxer: bool = True
) -> bool:
    """
    Concatenate videos using ffmpeg.
    If use_concat_demuxer=True, uses concat demuxer (no re-encode if same codec).
    Otherwise uses concat filter (re-encodes).
    """
    if not input_paths:
        return False
    
    if use_concat_demuxer:
        # Create concat file
        concat_file = Path(output_path).parent / "concat_list.txt"
        with open(concat_file, "w") as f:
            for p in input_paths:
                # Escape single quotes and wrap in quotes
                escaped = str(p).replace("'", "'\\''")
                f.write(f"file '{escaped}'\n")
        
        cmd = [
            config.FFMPEG_PATH, "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-c", "copy",
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            concat_file.unlink()
            return True
        except subprocess.CalledProcessError:
            concat_file.unlink(missing_ok=True)
            return False
    else:
        # Use concat filter (re-encodes)
        inputs = []
        for p in input_paths:
            inputs.extend(["-i", p])
        
        filter_str = "".join([f"[{i}:v:0][{i}:a:0]" for i in range(len(input_paths))])
        filter_str += f"concat=n={len(input_paths)}:v=1:a=1[outv][outa]"
        
        cmd = [config.FFMPEG_PATH, "-y"] + inputs + [
            "-filter_complex", filter_str,
            "-map", "[outv]",
            "-map", "[outa]",
            "-c:v", "libx264",
            "-preset", config.FINAL_PRESET,
            "-crf", str(config.FINAL_CRF),
            "-c:a", "aac",
            "-b:a", "192k",
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            return True
        except subprocess.CalledProcessError:
            return False


def merge_video_audio_ffmpeg(
    video_path: str,
    audio_path: str,
    output_path: str,
    duration: Optional[float] = None
) -> bool:
    """Merge video and audio using ffmpeg (fast, no re-encode if possible)."""
    cmd = [
        config.FFMPEG_PATH, "-y",
        "-i", video_path,
        "-i", audio_path,
    ]
    
    if duration:
        cmd.extend(["-t", str(duration)])
    
    cmd.extend([
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_path
    ])
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError:
        return False


def extract_segment_ffmpeg(
    input_path: str,
    output_path: str,
    start_time: float,
    duration: float
) -> bool:
    """Extract a segment from video using ffmpeg."""
    cmd = [
        config.FFMPEG_PATH, "-y",
        "-ss", str(start_time),
        "-i", input_path,
        "-t", str(duration),
        "-c", "copy",
        output_path
    ]
    
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError:
        return False


if __name__ == "__main__":
    print("FFmpeg utilities module")
    print(f"FFmpeg available: {check_ffmpeg()}")
    print(f"Hardware acceleration available: {check_hwaccel()}")
