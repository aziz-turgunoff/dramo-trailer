# AI-Trailer Generator — Полное описание проекта

---

## 📌 ЧАСТЬ 1: ЧТО ЭТО И КАК ЭТО РАБОТАЕТ

### 🎯 Назначение программы

**AI-Trailer Generator** — это автоматизированная система для создания трейлеров (рекламных видео) телесериалов с поддержкой нескольких языков, брендированными элементами и оптимизированной производительностью.

Программа берет видео-эпизоды сериала, вырезает из них случайные сегменты, добавляет фирменные элементы (логотип, URL-бар), и объединяет их в один готовый видеотрейлер.

---

### 🎬 Основной рабочий процесс

#### **Шаг 1: Подготовка исходных файлов**

В папке с сериалом должны быть эпизоды в такой структуре:
```
series_folder/
├── episode_1/
│   ├── episode_1_video_no_audio.mp4      (видео без звука)
│   ├── episode_1_original_en.m4a         (английский звук)
│   ├── episode_1_ru.m4a                  (русский звук)
│   └── episode_1_uz.m4a                  (узбекский звук)
├── episode_2/
│   ├── episode_2_video_no_audio.mp4
│   ├── episode_2_original_en.m4a
│   ├── episode_2_ru.m4a
│   └── episode_2_uz.m4a
└── ...
```

#### **Шаг 2: Слияние видео и аудио**

Для каждого выбранного эпизода:
- Берется видео БЕЗ звука (`_video_no_audio.mp4`)
- Берется аудиодорожка нужного языка (например, `_ru.m4a`)
- Они объединяются в один видеофайл с синхронизированным звуком

#### **Шаг 3: Обрезка и трансформация**

Для каждого объединенного видео:
- Случайный сегмент длиной 5 секунд (настраивается)
- **Горизонтальное зеркальное отражение** (видео переворачивается слева направо)
- Масштабирование и кадрирование до целевого размера (1080p × 1920px по умолчанию)

#### **Шаг 4: Добавление фирменных элементов**

На каждый клип добавляются два оверлея (слоя):

**1. URL-бар в верхней части:**
- Белая закругленная капсула с текстом "www.dramo.club"
- Темный полупрозрачный фон
- Маленькая стрелка справа

**2. Логотип внизу:**
- Логотип компании (PNG файл)
- Позиционируется в центре снизу с отступом

#### **Шаг 5: Объединение всех клипов**

Все обработанные видеосегменты склеиваются в один видеофайл.

#### **Шаг 6: Добавление финального баннера (опционально)**

В конце добавляется 2-секундный чёрный экран с:
- Текстом "Watch full series in www.dramo.club" (или переводом)
- Логотипом компании

#### **Шаг 7: Финальное кодирование**

Готовый трейлер кодируется с высоким качеством и сохраняется в папку `output/`.

---

### 🌍 Поддержка многоязычности

Программа автоматически генерирует трейлеры на разных языках:
- **English** (английский)
- **Russian** (русский)
- **Uzbek** (узбекский)

Каждый язык = отдельный видеофайл с соответствующей аудиодорожкой.

---

### 📊 Ключевые параметры и настройки

| Параметр | Значение | Назначение |
|----------|----------|-----------|
| **Разрешение** | 1080p (720×1280) | Размер видео на выходе |
| **FPS** | 30 | Кадров в секунду |
| **Длина клипа** | 5 секунд | Длина каждого вырезанного сегмента |
| **Max clips** | 10 | Максимальное количество клипов в трейлере |
| **Масштаб URL-бара** | 1.15× | URL-бар на 15% больше стандартного размера |
| **Ширина логотипа** | 45% ширины кадра | Размер логотипа относительно видео |

---

### 🖥️ Интерфейсы использования

#### **1. Web интерфейс (рекомендуется)**

```bash
python app.py
```

Открыть в браузере: `http://localhost:5000`

**Возможности:**
- Сканирование папки с эпизодами
- Выбор языка(-ов)
- Выбор количества клипов
- Генерация трейлера в реальном времени с прогрессбаром
- Добавление закадровой речи (TTS - Text-To-Speech)
- Скачивание готового видео

#### **2. Командная строка**

```bash
python make_trailer.py
```

**Требует редактирования:**
- `SERIES_ROOT` — путь к папке с сериалами
- `MAX_CLIPS` — количество клипов

---

### ⚡ Оптимизация производительности

#### **1. Кеширование оверлеев**

URL-бар и логотип генерируются один раз и сохраняются в кеш (`cache/overlays/`). При следующих запусках они загружаются из памяти вместо повторного создания.

**Результат:** экономия ~70% времени на создание оверлеев.

#### **2. FFmpeg интеграция**

Вместо обработки видео кадр-за-кадром на Python, используется FFmpeg — специализированный инструмент для работы с видео.

**Результат:** 2-3× ускорение обработки видео.

#### **3. Параллельная обработка**

Если указано несколько языков, их трейлеры генерируются параллельно (одновременно).

---

### 📁 Структура папок проекта

```
AI-trailer/
├── app.py                    # Web интерфейс (Flask)
├── make_trailer.py           # Командная строка версия
├── config.py                 # Конфигурация (пути, параметры)
├── cache_utils.py            # Управление кешем оверлеев
├── ffmpeg_utils.py           # Обертки для FFmpeg команд
├── tts_utils.py              # Text-To-Speech (закадровая речь)
├── narration_templates.json   # Шаблоны текстов для речи
│
├── cache/                    # Папка с кешированными файлами
│   ├── overlays/            # Кешированные оверлеи (URL-бар, логотип)
│   ├── sources/             # Кешированные исходные видео
│   └── tts/                 # Кешированные аудиодорожки TTS
│
├── output/                   # Готовые трейлеры (выходной результат)
├── temp_work/               # Временные файлы во время обработки
├── templates/               # HTML шаблоны для Web интерфейса
│
├── DramoClub_logo.png       # Логотип компании (JPEG)
├── requirements.txt         # Python зависимости
├── run.bat                  # Батник для запуска на Windows
│
└── *_GUIDE.md              # Документация по различным функциям
```

---

### 🚀 Примеры использования

#### **Пример 1: Быстро создать короткий трейлер**

1. Откыть Web интерфейс: `python app.py`
2. Указать путь к папке сериала
3. Выбрать 5-10 эпизодов
4. Выбрать язык (например, Русский)
5. Нажать "Generate Trailer"
6. Дождаться завершения и скачать видео

#### **Пример 2: Создать трейлеры на все языки одновременно**

1. В Web интерфейсе выбрать несколько языков (EN, RU, UZ)
2. Система создаст 3 трейлера параллельно
3. Каждый трейлер с собственной аудиодорожкой

#### **Пример 3: Добавить закадровую речь**

1. В разделе "Add Narration" написать текст трейлера
2. Система сгенерирует синтетическую речь (TTS)
3. Речь будет смешана с видео звуком (речь громче)
4. Результат: профессиональный трейлер с описанием

---

### 🎙️ Поддержка закадровой речи (Narration)

**Технология:** Edge-TTS (Text-To-Speech от Microsoft)

**Процесс:**
1. Пользователь пишет текст описания сериала
2. Система конвертирует текст в речь автоматически
3. Речь добавляется поверх видео с клипами
4. Исходный звук видео снижается в громкости, чтобы речь была слышна

**Доступные голоса:**
- Английский: мужские и женские голоса
- Русский: мужские и женские голоса
- Узбекский: мужские и женские голоса

---

### 📝 Поддерживаемые форматы

| Тип | Форматы | Примеры |
|-----|---------|---------|
| **Видео** | MP4, MKV, AVI, MOV, WMV | `.mp4`, `.mkv` |
| **Аудио** | M4A, MP3, AAC, WAV, OGG | `.m4a`, `.m4b` |
| **Изображения** | PNG, JPG, GIF | `.png`, `.jpg` |
| **Выход** | MP4 (H.264 или NVIDIA) | `.mp4` |

---

### ✅ Что требуется установить

```bash
# Python 3.8+ обязателен

# Зависимости Python:
pip install moviepy pillow opencv-python flask numpy edge-tts

# Зависимость ОС:
# Windows: choco install ffmpeg
# Linux: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg
```

---

### 🔒 Защита от авторских прав

**Риски:**
- Музыка в видео может быть захвачена Content ID (YouTube, Facebook)
- Это может привести к блокировке видео или штрафам

**Рекомендации:**
- Используйте лицензированную музыку (Royalty-Free)
- Добавьте закадровую речь (это делает видео более трансформативным)
- Используйте короткие клипы (5-10 секунд)

---

---

## 📋 ЧАСТЬ 2: ТЕХНИЧЕСКИЕ ДЕТАЛИ И АРХИТЕКТУРА

### Для восстановления программы с нуля

---

### 🏗️ Архитектура приложения

```
┌─────────────────────────────────────────────────────────────┐
│                      USER INTERFACE                         │
│  ┌──────────────────────────┐      ┌──────────────────────┐ │
│  │   Web Interface (Flask)  │      │  CLI (make_trailer)  │ │
│  │      (app.py)            │      │     (make_trailer)   │ │
│  └────────────┬─────────────┘      └──────────┬───────────┘ │
└───────────────┼──────────────────────────────┼───────────────┘
                │                              │
                └──────────────┬───────────────┘
                               │
        ┌──────────────────────▼──────────────────────┐
        │        PROCESSING PIPELINE                   │
        │                                              │
        │  1. Episode Discovery                       │
        │     discover_episodes(folder)               │
        │                                              │
        │  2. Audio Merging                           │
        │     merge_video_audio(video, audio)         │
        │                                              │
        │  3. Clip Processing                         │
        │     process_single_clip(merged, overlays)   │
        │     - Random segment extraction             │
        │     - Horizontal mirror (MirrorX)           │
        │     - Scaling & cropping                    │
        │     - Alpha compositing overlays            │
        │                                              │
        │  4. Clip Concatenation                      │
        │     concatenate_videoclips([c1, c2, ...])   │
        │                                              │
        │  5. Optional: Add Narration (TTS)           │
        │     generate_speech(text) → audio           │
        │     mix narration + video audio             │
        │                                              │
        │  6. Final Encoding                          │
        │     write_videofile(output.mp4)             │
        │                                              │
        └──────────────┬───────────────────────────────┘
                       │
        ┌──────────────▼───────────────┐
        │   UTILITY MODULES            │
        │                              │
        │  • config.py                 │
        │    - Paths                   │
        │    - Resolution settings     │
        │    - Encoding presets        │
        │    - Performance parameters  │
        │                              │
        │  • cache_utils.py            │
        │    - URL bar overlay cache   │
        │    - Logo cache              │
        │    - Color verification      │
        │                              │
        │  • ffmpeg_utils.py           │
        │    - FFmpeg wrapper          │
        │    - Hardware acceleration   │
        │    - Video metadata (ffprobe)│
        │                              │
        │  • tts_utils.py              │
        │    - Edge-TTS integration    │
        │    - Voice selection         │
        │    - Audio generation        │
        │                              │
        └──────────────────────────────┘
                       │
        ┌──────────────▼────────────────────┐
        │   OUTPUT & CACHING                │
        │                                   │
        │  • output/                        │
        │    Generated video files          │
        │                                   │
        │  • cache/overlays/                │
        │    Pre-rendered overlays          │
        │                                   │
        │  • cache/tts/                     │
        │    Generated speech audio         │
        │                                   │
        │  • temp_work/                     │
        │    Temporary intermediate files   │
        │                                   │
        └───────────────────────────────────┘
```

---

### 📦 Основные зависимости

```python
# Video processing
from moviepy import VideoFileClip, AudioFileClip, concatenate_videoclips
from moviepy.video.fx import MirrorX

# Image processing
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np

# Web framework
from flask import Flask, render_template, request, jsonify

# Audio generation
import edge_tts
import asyncio

# System
import os, sys, glob, json, subprocess
from pathlib import Path
```

---

### 🔧 Ключевые модули и функции

#### **config.py** — Центральная конфигурация

```python
# Paths
BASE_DIR, CACHE_DIR, OUTPUT_DIR, TEMP_DIR, LOGO_PATH

# Resolution (portrait 9:16)
RESOLUTION_MAP = {
    "1080p": (720, 1280),    # width × height
    "720p":  (480, 854),
    "480p":  (320, 568),
}

# Encoding
DEFAULT_FPS = 30
CLIP_DURATION = 5           # seconds
INTERMEDIATE_PRESET = "ultrafast"
INTERMEDIATE_CRF = 28
FINAL_PRESET = "slow"
FINAL_CRF = 20

# Hardware
USE_HARDWARE_ACCEL = False
HWACCEL_ENCODER = "h264_nvenc"

# Overlays
URL_BAR_SCALE_FACTOR = 1.15
LOGO_WIDTH_PERCENT = 0.45
```

---

#### **cache_utils.py** — Кеширование оверлеев

```python
def make_url_bar_cached(width, height, resolution):
    """
    1. Check if URL bar overlay exists in cache
    2. If yes: load and return
    3. If no: 
       - Generate rounded white pill with text
       - Add semi-transparent dark background
       - Draw "www.dramo.club" text with font
       - Add small arrow icon
       - Save to cache
       - Return
    """

def make_logo_cached(logo_path, target_width, resolution):
    """
    1. Check if logo exists in cache
    2. If yes: load and return
    3. If no:
       - Load PNG image preserving RGBA
       - Resize proportionally to target width
       - Save to cache
       - Return
    """

def verify_logo_color(cached_logo, original_logo):
    """Verify cached logo colors match original"""
```

---

#### **ffmpeg_utils.py** — Обертки FFmpeg

```python
def check_ffmpeg():
    """Verify ffmpeg is installed and accessible"""

def check_hwaccel():
    """Check if GPU acceleration is available"""

def get_video_info(video_path):
    """Use ffprobe to get video metadata (duration, codec, etc)"""

def apply_overlays_ffmpeg(input_path, output_path, url_bar_path, logo_path, ...):
    """
    Apply overlays using FFmpeg filter_complex (very fast)
    
    Steps:
    1. Build ffmpeg filter chain:
       - Scale to target resolution (cover mode)
       - Crop center
       - Horizontal flip (hflip)
       - Overlay URL bar at (0,0)
       - Overlay logo at bottom-center
    2. Execute ffmpeg command
    3. Handle hardware acceleration if enabled
    """

def merge_video_audio_ffmpeg(video_path, audio_path, output_path):
    """Merge silent video with audio track"""
```

---

#### **app.py** — Web интерфейс (Flask)

```python
def discover_episodes(folder_path):
    """
    Scan folder recursively for episode subdirectories
    Return: [{name, path, video, audios: {lang: path}}]
    """

def natural_sort_key(s):
    """Sort filenames with numbers naturally (ep1, ep2, ep10 not ep1, ep10, ep2)"""

def make_url_bar_image(width, height):
    """Create URL bar overlay (with caching)"""

def make_logo_image(logo_path, target_width):
    """Load and resize logo (with caching)"""

def alpha_composite_onto(base_frame, overlay_rgba, x, y):
    """Alpha blend RGBA overlay onto BGR frame using OpenCV"""

def process_single_clip(merged_path, url_bar, logo, ...):
    """
    1. Load merged video
    2. Random segment extraction
    3. Horizontal mirror (MoviePy MirrorX effect)
    4. Resize & crop to target
    5. Alpha composite overlays per frame
    6. Return VideoFileClip
    """

def make_end_banner_clip(lang, logo, target_w, target_h):
    """Create 2-second black banner with end text and logo"""

@app.route('/api/trailer', methods=['POST'])
def generate_trailer():
    """
    Web API endpoint
    1. Parse request JSON (folder, languages, clip count, narration)
    2. Discover episodes
    3. For each language:
       a. For each episode: merge_video_audio()
       b. Process clips: process_single_clip()
       c. Concatenate: concatenate_videoclips()
       d. If narration: generate_speech() + mix audio
       e. Write to file with high-quality encoding
    4. Return progress JSON
    """
```

---

#### **make_trailer.py** — CLI версия

```python
def collect_video_files(root):
    """Recursively find all video files"""

def process_clip(path, url_bar, logo, target_w, target_h, duration):
    """
    1. Load video clip
    2. Random segment
    3. Resize & crop
    4. Apply MirrorX effect
    5. Alpha composite overlays
    6. Return VideoFileClip
    """

def main():
    """
    1. Collect all video files from SERIES_ROOT
    2. Shuffle and select MAX_CLIPS
    3. Build URL bar and logo overlays (with cache)
    4. For each video:
       - process_clip() 
    5. Concatenate all clips
    6. Add optional end banner
    7. Write final video with high-quality encoding
    """
```

---

#### **tts_utils.py** — Text-To-Speech

```python
class TrailerTTS:
    def __init__(self):
        """Initialize voice pools for EN, RU, UZ"""
        # Male voices: en-US-ChristopherNeural, ru-RU-DmitryNeural, uz-UZ-SardorNeural
        # Female voices: en-US-JennyNeural, ru-RU-SvetlanaNeural, uz-UZ-MadinaNeural
    
    def get_voice(self, lang, gender, voice_index):
        """Return voice identifier for language + gender"""
    
    async def generate_speech_async(self, text, output_path, lang, gender, ...):
        """
        1. Get voice for language/gender
        2. Create Edge-TTS Communicate object
        3. Save audio to file
        4. Return file path
        """
    
    def generate_speech(self, text, ...):
        """Synchronous wrapper around async function"""
```

---

### 🎬 Основной рабочий процесс (детально)

#### **1. Сканирование эпизодов**

```
Input: folder path (e.g., "C:\series\MyShow")

Process:
  - os.walk() по папке
  - для каждой папки (episode folder):
    - найти *_video_no_audio.mp4
    - найти *_ru.m4a, *_uz.m4a, *_original_en.m4a
    - сохранить в dict: {name, path, video, audios}

Output: list of episodes with paths
```

#### **2. Слияние видео и аудио**

```
Input: video_path, audio_path, output_path

Process:
  if ffmpeg available:
    - ffmpeg -i video -i audio -c:v copy -c:a aac output.mp4
  else (fallback):
    - VideoFileClip(video)
    - AudioFileClip(audio)
    - video.with_audio(audio)
    - write_videofile()

Output: merged video file
```

#### **3. Обработка одного клипа**

```
Input: merged_video_path, url_bar_overlay, logo_overlay

Process:
  1. VideoFileClip.from_path(merged_video_path)
  2. total_duration = clip.duration
  3. random_start = random.uniform(0, total - CLIP_DURATION)
  4. clip = clip.subclipped(random_start, random_start + CLIP_DURATION)
  
  5. Resize to target (cover mode):
     - current_w, current_h = clip.size
     - scale = max(target_w / current_w, target_h / current_h)
     - resized_w = int(current_w * scale)
     - resized_h = int(current_h * scale)
     - clip.resized((resized_w, resized_h))
  
  6. Center crop:
     - x_offset = (resized_w - target_w) // 2
     - y_offset = (resized_h - target_h) // 2
     - clip.cropped(x1=x_offset, y1=y_offset, width=target_w, height=target_h)
  
  7. Horizontal flip:
     - clip.with_effects([MirrorX()])
  
  8. Alpha composite overlays on each frame:
     - def add_overlays(frame):
         alpha_composite_onto(frame, url_bar, 0, 0)
         alpha_composite_onto(frame, logo, center_x, bottom_y)
         return frame
     - clip.image_transform(add_overlays)

Output: processed VideoFileClip
```

#### **4. Альфа-композирование**

```
Input: base_frame (BGR, numpy array)
       overlay (RGBA, numpy array)
       position (x, y)

Process:
  1. Get overlay dimensions: oh, ow
  2. Get base frame dimensions: bh, bw
  3. Clamp coordinates to frame boundaries
  4. Extract ROI (region of interest) from base
  5. Extract overlay region
  6. Separate RGB and Alpha channels:
     rgb = overlay[..., :3]
     alpha = overlay[..., 3] / 255.0
  7. Convert RGB to BGR (OpenCV format)
  8. Blend: result = base * (1 - alpha) + overlay * alpha
  9. Put blended ROI back into base frame

Output: blended frame (BGR, numpy array)
```

#### **5. Объединение клипов**

```
Input: [clip1, clip2, clip3, ...]

Process:
  - concatenate_videoclips([c1, c2, c3, ...])

Output: single VideoFileClip
```

#### **6. Добавление закадровой речи (опционально)**

```
Input: final_video.mp4, narration_text

Process:
  1. TrailerTTS.generate_speech(text, output_audio.wav)
     - Uses Edge-TTS to convert text to speech
  2. Load video and extract audio
  3. Lower original audio volume to 20%
  4. Create CompositeAudioClip([original_lowered, narration])
  5. Mix two audio tracks
  6. Attach mixed audio to video

Output: video with mixed audio (narration + original sound)
```

#### **7. Финальное кодирование**

```
Input: final_clip (VideoFileClip)

Process:
  write_videofile(
    output_path,
    codec="libx264",
    audio_codec="aac",
    fps=30,
    preset="slow",        # slow = high quality
    crf=20,              # 0-51, lower = better quality
    pixelformat="yuv420p"  # compatibility
  )

Output: output.mp4 (H.264 video, AAC audio)
```

---

### 💾 Структура кеша

```
cache/
├── overlays/
│   ├── 1080p/
│   │   ├── url_bar.png
│   │   └── logo_324.png  (324 = target width in pixels)
│   ├── 720p/
│   │   ├── url_bar.png
│   │   └── logo_216.png
│   └── 480p/
│       ├── url_bar.png
│       └── logo_144.png
│
├── sources/
│   └── (if preprocessing is implemented)
│
└── tts/
    ├── ru_text_hash.wav
    ├── uz_text_hash.wav
    └── en_text_hash.wav
```

---

### 🎨 Детали генерации оверлеев

#### **URL-бар**

```
Layout (example for 1080p = 720×1280):
┌─────────────────────────────────────────────┐
│  [30,30,30,180] dark semi-transparent bg    │
│                                             │
│      ┌──────────────────────────────┐      │  ↑ height = 69px
│      │  www.dramo.club           → │      │  (5.5% of width)
│      └──────────────────────────────┘      │
│                                             │
│  white rounded pill (230 alpha)             │
└─────────────────────────────────────────────┘

Text: "www.dramo.club"
  - Font: Arial
  - Size: 38% of pill height (scaled by URL_BAR_SCALE_FACTOR = 1.15)
  - Color: (40, 40, 40) dark gray
  - Centered horizontally

Arrow icon:
  - Small polygon on right side of pill
  - Color: (120, 120, 120) medium gray
```

#### **Логотип**

```
Layout:
┌────────────────────────────────┐
│                                │
│                                │
│                                │
│                                │
│         PNG Logo Image         │
│       (scaled to target width) │
│       padded_bottom = 40px     │
│                                │
└────────────────────────────────┘

Positioning:
  - x = (frame_width - logo_width) / 2  (centered horizontally)
  - y = frame_height - logo_height - 40  (40px padding from bottom)

Aspect ratio:
  - Preserved during scaling
  - Width = 45% of frame width (LOGO_WIDTH_PERCENT)
```

---

### 🔄 Параллельная обработка нескольких языков

```
Input: episodes, selected_languages = ["ru", "uz"]

Process:
  for language in selected_languages (in parallel):
    
    # Thread/Process for RU
    ├── discover_episodes()
    ├── for each episode:
    │   ├── merge_video_audio(video, audio_ru)
    │   ├── process_single_clip()
    ├── concatenate_videoclips()
    ├── [optional] generate_speech() + mix
    └── write_videofile(output_ru.mp4)
    
    # Thread/Process for UZ (running simultaneously)
    ├── discover_episodes()
    ├── for each episode:
    │   ├── merge_video_audio(video, audio_uz)
    │   ├── process_single_clip()
    ├── concatenate_videoclips()
    ├── [optional] generate_speech() + mix
    └── write_videofile(output_uz.mp4)

Output: Multiple language files created in parallel
```

---

### 📐 Математика масштабирования (Cover режим)

```
Goal: Resize video to target size (e.g., 720×1280)
      while maintaining aspect ratio and filling entire frame

Input:
  - original_width = 1920, original_height = 1080 (16:9)
  - target_width = 720, target_height = 1280 (9:16)

Process:
  1. Calculate scale for each dimension:
     scale_w = target_width / original_width = 720 / 1920 = 0.375
     scale_h = target_height / original_height = 1280 / 1080 = 1.185
  
  2. Take maximum scale (to fill frame without empty space):
     scale = max(0.375, 1.185) = 1.185
  
  3. Calculate new dimensions (preserving aspect ratio):
     new_width = 1920 * 1.185 = 2275
     new_height = 1080 * 1.185 = 1280
  
  4. Center-crop to target size:
     crop_x = (2275 - 720) / 2 = 777
     crop_y = (1280 - 1280) / 2 = 0
     Crop region: [777:1497, 0:1280]

Result: 720×1280 video, aspect ratio preserved, no empty space
```

---

### 🎬 MoviePy эффекты и трансформации

```python
# Horizontal flip
from moviepy.video.fx import MirrorX
clip = clip.with_effects([MirrorX()])
# Equivalent to: np.fliplr(frame) on each frame

# Subclip (extract segment)
clip = clip.subclipped(start_time, end_time)

# Resize
clip = clip.resized((new_width, new_height))

# Crop
clip = clip.cropped(x1=start_x, y1=start_y, width=w, height=h)

# Image transform (apply function to each frame)
clip = clip.image_transform(func)  # func: numpy array → numpy array

# Concatenate
final = concatenate_videoclips([clip1, clip2, clip3, ...])

# Set duration
clip = clip.with_duration(seconds)

# Set FPS
clip = clip.with_fps(fps)

# Add audio
clip = clip.with_audio(audio_clip)

# Write to file
clip.write_videofile(
    filename,
    codec="libx264",
    audio_codec="aac",
    fps=30,
    preset="slow",
    crf=20,
    verbose=False,
    logger=None
)
```

---

### 🛠️ FFmpeg команды (используемые)

```bash
# Merge video and audio
ffmpeg -i video.mp4 -i audio.m4a -c:v copy -c:a aac output.mp4

# Apply overlays and effects
ffmpeg -ss START_TIME -t DURATION \
  -i input.mp4 -i url_bar.png -i logo.png \
  -filter_complex "scale=720:1280,crop=720:1280,hflip,[v][1:v]overlay=0:0[v2],[v2][2:v]overlay=X:Y" \
  -c:v libx264 -preset slow -crf 20 \
  -c:a aac -b:a 192k \
  -pix_fmt yuv420p \
  output.mp4

# Check encoders (for GPU acceleration)
ffmpeg -encoders | grep nvenc

# Get video info
ffprobe -v quiet -print_format json -show_format -show_streams input.mp4
```

---

### 🔌 HTTP API (Web интерфейс)

#### **POST /api/trailer**

```json
Request Body:
{
  "folder_path": "C:\\series\\MyShow",
  "languages": ["ru", "uz"],
  "max_clips": 10,
  "resolution": "1080p",
  "narration": {
    "text_ru": "Смотрите весь сериал...",
    "text_uz": "To'liq serialni tomosha qiling...",
    "gender": "Male"
  }
}

Response:
{
  "status": "processing|completed|error",
  "percent": 45,
  "message": "Processing episode 5 of 10",
  "result_files": ["output_ru.mp4", "output_uz.mp4"],
  "error": null
}
```

---

### 🎯 Проверочный список для воссоздания

```
CORE MODULES:
  ✓ config.py — все пути и параметры
  ✓ cache_utils.py — кеш оверлеев
  ✓ ffmpeg_utils.py — FFmpeg обертки
  ✓ tts_utils.py — Edge-TTS интеграция
  
PROCESSING:
  ✓ make_trailer.py — основной процесс
  ✓ app.py — Flask Web интерфейс
  
UTILITIES:
  ✓ narration_templates.json — шаблоны текстов
  ✓ requirements.txt — Python зависимости
  
MEDIA:
  ✓ DramoClub_logo.png — логотип компании
  
FRONTEND:
  ✓ templates/index.html — Web UI HTML
  ✓ templates/style.css — стили
  
DOCUMENTATION:
  ✓ README.md — краткое описание
  ✓ COPYRIGHT_GUIDE.md — по авторским правам
  ✓ MULTI_LANGUAGE_GUIDE.md — многоязычность
  ✓ NARRATION_MODES.md — режимы закадра
```

---

