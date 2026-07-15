# AI-Trailer Generator

Automated trailer generation system for TV series with multi-language support, branded overlays, and optimized performance.

## Features

- **Multi-language support**: Generate trailers in English, Russian, Uzbek, and more
- **Branded overlays**: Automatic URL bar and logo placement
- **Performance optimized**: Cached overlays, ffmpeg-based processing, parallel execution
- **Flexible output**: Configurable resolution (1080p, 720p, 480p), codec settings
- **Web interface**: Flask-based UI for easy trailer generation
- **Narration support** (coming soon): TTS-driven overview videos and narrated trailers

## Requirements

- Python 3.8+
- FFmpeg (required for optimized pipeline)
- Dependencies: `pip install -r requirements.txt`

### Installing FFmpeg

**Windows:**
```powershell
# Using Chocolatey
choco install ffmpeg

# Or download from https://ffmpeg.org/download.html
```

**Linux:**
```bash
sudo apt-get install ffmpeg  # Debian/Ubuntu
sudo yum install ffmpeg      # CentOS/RHEL
```

**macOS:**
```bash
brew install ffmpeg
```

## Quick Start

### 1. Install dependencies

```bash
pip install moviepy pillow opencv-python flask numpy
```

### 2. Configure settings

Edit `config.py` to customize:
- Default resolution (1080p, 720p, 480p)
- Encoding presets (speed vs quality)
- Hardware acceleration (NVIDIA GPU)
- Parallel processing jobs
- TTS provider (for narration features)

### 3. Run the web interface

```bash
python app.py
```

Open http://localhost:5000 in your browser.

### 4. Or use the command-line tool

```bash
python make_trailer.py
```

Edit the script to configure:
- `SERIES_ROOT`: Path to your series folder
- `MAX_CLIPS`: Number of clips in trailer
- `CLIP_DURATION`: Seconds per clip

## Performance Optimizations

### What's Been Optimized

1. **Overlay Caching**: URL bar and logo are pre-rendered once per resolution and reused across all clips (saves ~70% overlay generation time)

2. **FFmpeg Integration**: Heavy video operations use ffmpeg directly instead of frame-by-frame Python processing (2-3x faster)

3. **Efficient Encoding**: Two-pass strategy with fast intermediate encodes and single high-quality final encode

4. **Hardware Acceleration**: Optional NVIDIA GPU encoding support (`h264_nvenc`)

5. **Logo Color Preservation**: Cached overlays maintain exact original colors with verification

6. **Magnified URL Bar**: 15% larger "www.dramo.club" text for better visibility

### Benchmark Your Pipeline

```bash
python tools/benchmark.py "C:\path\to\series" --clips 5 --save results.json
```

Compare before/after optimizations:
```bash
python tools/benchmark.py --compare before.json after.json
```

### Performance Tips

- Enable hardware acceleration in `config.py` if you have an NVIDIA GPU
- Increase `MAX_PARALLEL_JOBS` for multi-core systems
- Use lower resolution (720p) for faster processing during testing
- Clear overlay cache if you change logo or URL bar settings: `python -c "import cache_utils; cache_utils.clear_overlay_cache()"`

## Project Structure

```
AI-trailer/
├── app.py                  # Flask web application
├── make_trailer.py         # Command-line trailer generator
├── config.py               # Centralized configuration
├── cache_utils.py          # Overlay caching system
├── ffmpeg_utils.py         # FFmpeg wrapper functions
├── tools/
│   └── benchmark.py        # Performance benchmarking tool
├── templates/
│   └── index.html          # Web UI
├── cache/                  # Cached overlays and preprocessed sources
│   ├── overlays/
│   └── sources/
├── output/                 # Generated trailers
└── DramoClub_logo.png      # Your logo file

```

## Copyright & Platform Safety

### Avoiding Copyright Strikes on YouTube, Instagram, Facebook

⚠️ **Important**: This tool processes video content. You are responsible for ensuring you have the rights to use source material.

#### Best Practices

1. **Use Licensed Content**
   - Only use videos you own or have explicit permission to use
   - Purchase royalty-free stock footage from licensed libraries
   - Use Creative Commons content with proper attribution

2. **Audio/Music**
   - Replace copyrighted music with royalty-free tracks
   - Use YouTube Audio Library, Epidemic Sound, Artlist, or similar
   - Facebook/Instagram Content ID systems are very aggressive with audio fingerprinting
   - **Critical**: Remove or replace all copyrighted music before uploading

3. **Transformative Use**
   - Add substantial commentary/narration (use TTS features)
   - Heavy editing with overlays, effects, and branding
   - Short excerpts only (5-10 seconds per clip)
   - Note: Transformation helps but doesn't guarantee immunity

4. **Asset Tracking**
   - Enable `ASSET_MANIFEST_ENABLED` in `config.py`
   - Maintains a JSON log of all source files and their licenses
   - Attach manifest metadata to generated videos

5. **Platform-Specific Tips**
   - **YouTube**: Use Content ID dispute system if you have rights; avoid full-length copyrighted songs
   - **Instagram/Facebook**: Most aggressive audio detection; replace music entirely
   - **TikTok**: Similar to Instagram; focus on short clips with heavy transformation

6. **Manual Review**
   - Always review generated trailers before uploading
   - Check for visible watermarks or copyrighted logos
   - Test with private/unlisted uploads first

### Asset Manifest

When enabled, the system creates `output/asset_manifest.json`:

```json
{
  "trailer_name": "Series_trailer_en.mp4",
  "generated": "2026-04-17T12:00:00",
  "sources": [
    {
      "file": "episode_01.mp4",
      "license": "owned",
      "duration_used": 5.0
    }
  ],
  "music": {
    "file": "background_music.mp3",
    "license": "Epidemic Sound",
    "license_url": "https://..."
  }
}
```

## Upcoming Features (Option B)

### 1. 12-Minute Overview Videos

Generate longer overview videos with narrated voiceover:

- Reads narration script (text provided by you)
- Sequences clips to match narration timing
- Synthesizes voiceover using local TTS (`C:\Users\Media\Desktop\AI v2\AAAZiz`)
- Mixes narration with background music
- Outputs 12-minute overview suitable for YouTube

**Usage** (coming soon):
```python
python app.py --mode overview --narration script.txt
```

### 2. Narrated Random Trailers

Add voiceover commentary to random trailers:

- Generates narration script from clip metadata
- Synthesizes TTS audio
- Mixes with original audio (ducking)
- Creates engaging narrated trailers

## Configuration Reference

### Resolution Settings

```python
DEFAULT_RESOLUTION = "1080p"  # Options: "1080p", "720p", "480p"
```

### Encoding Quality

```python
# Fast intermediate encodes
INTERMEDIATE_PRESET = "ultrafast"  # ultrafast, veryfast, fast
INTERMEDIATE_CRF = 28              # Higher = smaller/lower quality

# High-quality final encode
FINAL_PRESET = "slow"              # slow, medium, fast
FINAL_CRF = 20                     # Lower = larger/higher quality
```

### Hardware Acceleration

```python
USE_HARDWARE_ACCEL = False         # Set True for NVIDIA GPU
HWACCEL_ENCODER = "h264_nvenc"     # or "hevc_nvenc"
```

### Overlay Customization

```python
URL_BAR_SCALE_FACTOR = 1.15        # 1.0 = original, 1.15 = 15% larger
LOGO_WIDTH_PERCENT = 0.45          # Logo width as % of frame width
```

## Troubleshooting

### FFmpeg not found
```bash
# Check if ffmpeg is in PATH
ffmpeg -version

# If not, install or set FFMPEG_PATH in config.py
```

### Logo colors changed
```bash
# Clear cache and regenerate
python -c "import cache_utils; cache_utils.clear_overlay_cache()"
```

### Slow performance
- Enable hardware acceleration if you have NVIDIA GPU
- Increase `MAX_PARALLEL_JOBS` in config.py
- Use lower resolution for testing
- Check that ffmpeg is being used (not moviepy fallback)

### Out of memory
- Reduce `MAX_PARALLEL_JOBS`
- Process fewer clips at once
- Use lower resolution

## License

[Your License Here]

## Support

For issues, questions, or feature requests, please contact [your contact info].

---

**Note**: Always ensure you have proper rights and licenses for source content before generating and distributing trailers.
