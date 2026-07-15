# ✅ Narration Modes - UPDATED

## 🎯 Changes Made

### **1. Random Trailer (Clips) - WITH Narration ✅**
- Short trailer with clips from multiple episodes
- **Narration:** YES - automatically added if RU/UZ text provided
- **Duration:** Based on number of episodes × clip duration
- **Output:** `series_name_trailer_ru.mp4`, `series_name_trailer_uz.mp4`

### **2. Full Episodes (Individual) - NO Narration ❌**
- Individual full episodes exported separately
- **Narration:** NO - kept as original (as requested)
- **Duration:** Full episode length
- **Output:** `episode_name_ru.mp4`, `episode_name_uz.mp4`

### **3. 12-Minute Trailer - WITH Narration ✅ (NEW!)**
- Extended trailer for YouTube and Facebook (Meta) ads
- **Narration:** YES - automatically added if RU/UZ text provided
- **Duration:** 12 minutes (720 seconds)
- **Output:** `series_name_12min_trailer_ru.mp4`, `series_name_12min_trailer_uz.mp4`

---

## 🎬 How It Works

### **When You Generate a Random Trailer:**

The system will create **3 videos** (if both RU and UZ narration provided):

1. **Short Trailer (RU)** - with Russian narration
2. **Short Trailer (UZ)** - with Uzbek narration
3. **12-Minute Trailer (RU)** - with Russian narration (for ads)
4. **12-Minute Trailer (UZ)** - with Uzbek narration (for ads)

### **When You Generate Full Episodes:**

The system will create **individual episode videos** (NO narration):
- Each episode exported separately
- Original audio preserved
- No narration added

---

## 📊 Video Specifications

### **Short Trailer**
- **Clips:** 5-10 seconds per episode
- **Total Duration:** ~30-60 seconds (depends on settings)
- **Purpose:** Quick teaser for social media
- **Narration:** YES (if provided)

### **12-Minute Trailer**
- **Clips:** Longer clips from each episode (divided equally)
- **Total Duration:** Exactly 12 minutes (720 seconds)
- **Purpose:** YouTube ads, Facebook video ads, extended preview
- **Narration:** YES (if provided)
- **Calculation:** 720 seconds ÷ number of episodes = clip duration per episode

**Example:**
- 10 episodes selected → 72 seconds per episode
- 5 episodes selected → 144 seconds per episode

### **Full Episodes**
- **Duration:** Full episode length (no clipping)
- **Purpose:** Complete episodes for viewing
- **Narration:** NO

---

## 🎯 Use Cases

### **Short Trailer (30-60 sec)**
- ✅ Instagram Reels
- ✅ TikTok
- ✅ YouTube Shorts
- ✅ Facebook/Instagram Stories
- ✅ Quick social media posts

### **12-Minute Trailer**
- ✅ YouTube video ads (pre-roll, mid-roll)
- ✅ Facebook video ads
- ✅ Instagram video ads
- ✅ Extended preview on website
- ✅ Email marketing campaigns

### **Full Episodes**
- ✅ Complete viewing experience
- ✅ Upload to video platforms
- ✅ Distribution to partners
- ✅ Archive/backup

---

## 🚀 Workflow Example

### **Scenario: Generate Trailers for YouTube Ads**

1. **Scan Episodes Folder**
   - Path: `C:\Users\Media\Desktop\series\My Show`
   - Select: Russian ✓, Uzbek ✓

2. **Add Narration**
   - Russian: "Что произойдет, если вы влюбитесь в человека, которого никогда не сможете иметь? Смотрите полный сериал на Dramo Club."
   - Uzbek: "Agar siz hech qachon ega bo'lolmaydigan odamga oshiq bo'lsangiz nima bo'ladi? To'liq serialni Dramo Club da tomosha qiling."
   - Voice: Male

3. **Generate Random Trailer**
   - Mode: Random Trailer (Clips) ✓
   - Episodes: 10
   - Clip Duration: 5 seconds

4. **Wait for Processing** (~5-10 minutes)

5. **Download Results:**
   ```
   [RU] My Show/
     ├── my_show_trailer_ru.mp4          (Short trailer - 50 sec)
     └── my_show_12min_trailer_ru.mp4    (Long trailer - 12 min)
   
   [UZ] My Show/
     ├── my_show_trailer_uz.mp4          (Short trailer - 50 sec)
     └── my_show_12min_trailer_uz.mp4    (Long trailer - 12 min)
   ```

6. **Use Videos:**
   - Upload `my_show_12min_trailer_ru.mp4` to YouTube Ads
   - Upload `my_show_12min_trailer_uz.mp4` to Facebook Ads
   - Post short trailers on social media

---

## 📝 Technical Details

### **12-Minute Trailer Generation**

**Algorithm:**
```python
target_duration = 720  # 12 minutes in seconds
clip_duration_per_episode = 720 / number_of_episodes

For each episode:
  - Extract clip of calculated duration
  - Apply overlays (URL bar, logo)
  - Add to sequence

Concatenate all clips + end banner
Mix narration audio with video audio
Export final 12-minute video
```

**Audio Mixing:**
- Original video audio: 20% volume
- Narration audio: 100% volume
- Mixed using FFmpeg or MoviePy

**Quality:**
- Resolution: 720x1280 (portrait)
- FPS: 30
- Codec: H.264 (libx264)
- Audio: AAC

---

## ⚙️ Configuration

### **Adjust 12-Minute Duration**

Edit `app.py` line ~640:
```python
target_duration = 720  # Change to desired seconds
```

Examples:
- 5 minutes: `target_duration = 300`
- 10 minutes: `target_duration = 600`
- 15 minutes: `target_duration = 900`

### **Disable 12-Minute Trailer**

Comment out the 12-minute generation section in `app.py` (lines ~640-700)

---

## 🎯 Summary

| Mode | Narration | Duration | Output Files |
|------|-----------|----------|--------------|
| **Random Trailer** | ✅ YES | 30-60 sec | `trailer_ru.mp4`, `trailer_uz.mp4` |
| **12-Min Trailer** | ✅ YES | 12 min | `12min_trailer_ru.mp4`, `12min_trailer_uz.mp4` |
| **Full Episodes** | ❌ NO | Full length | `episode_name_ru.mp4`, `episode_name_uz.mp4` |

### **Key Points:**
- ✅ Short trailers: Perfect for social media
- ✅ 12-minute trailers: Perfect for YouTube/Facebook ads
- ✅ Full episodes: No narration, original audio preserved
- ✅ Narration only added when text is provided
- ✅ All videos generated in one click

---

## 📊 File Size Estimates

| Video Type | Duration | Estimated Size |
|------------|----------|----------------|
| Short Trailer | 30-60 sec | 5-15 MB |
| 12-Min Trailer | 12 min | 80-150 MB |
| Full Episode | 40-60 min | 300-600 MB |

---

## ✅ Status

**Updated:** 2026-04-17 20:03

**Features:**
- ✅ Random trailer with narration
- ✅ 12-minute trailer with narration (NEW!)
- ✅ Full episodes without narration
- ✅ Automatic TTS generation
- ✅ Automatic audio mixing
- ✅ One-click generation

**Access:** http://localhost:5001

**Ready for production use!** 🎉
