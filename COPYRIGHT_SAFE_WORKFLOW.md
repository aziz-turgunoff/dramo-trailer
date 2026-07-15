# Making Copyright-Safe Trailers - Complete Guide

## 🚨 CRITICAL: You Are Using Copyrighted Videos

Since you're using copyrighted TV show episodes, you MUST take these steps to avoid copyright strikes:

---

## ✅ Required Steps Before Uploading

### 1. **Replace ALL Audio with Licensed Music**

**Why**: Audio fingerprinting is the #1 cause of copyright blocks on YouTube/Instagram/Facebook.

**How to Replace Audio**:

```python
# In your trailer generation, after creating clips:
from moviepy import AudioFileClip

# Remove original copyrighted audio
clip = clip.without_audio()

# Add licensed background music
licensed_music = AudioFileClip("path/to/licensed_music.mp3")
licensed_music = licensed_music.volumex(0.3)  # Lower volume for background

# Loop if needed
if licensed_music.duration < clip.duration:
    licensed_music = licensed_music.loop(duration=clip.duration)

clip = clip.with_audio(licensed_music)
```

**Safe Music Sources**:
- **YouTube Audio Library** (Free) - https://studio.youtube.com/channel/UC/music
- **Epidemic Sound** ($15/month) - All platforms cleared
- **Artlist** ($199/year) - Unlimited downloads
- **Incompetech** (Free with attribution) - https://incompetech.com

---

### 2. **Add Narration/Commentary (CRITICAL for Transformative Use)**

**Why**: Narration makes your trailer "transformative" - you're adding commentary/educational value, not just redistributing copyrighted content.

**How to Add Narration**:

```python
from tts_utils import TrailerTTS

# Initialize TTS
tts = TrailerTTS()

# Generate narration
narration_text = """
Welcome to this exciting series on Dramo Club. 
In this episode, we see the main characters face their biggest challenge yet.
Watch the full series with high-quality dubbing at www.dramo.club
"""

# Generate speech
audio_path = tts.generate_speech(
    text=narration_text,
    output_path="narration.mp3",
    lang='en',
    gender='Male'
)

# Mix narration with video
from moviepy import CompositeAudioClip

# Lower original audio when narration plays
original_audio = clip.audio.volumex(0.2)  # 20% volume
narration_audio = AudioFileClip(audio_path)

# Combine
final_audio = CompositeAudioClip([original_audio, narration_audio])
clip = clip.with_audio(final_audio)
```

---

### 3. **Use Short Clips Only (5-10 seconds per episode)**

✅ **Current setting is good**: 5 seconds per clip
❌ **Don't use**: Full scenes or episodes

---

### 4. **Add Heavy Visual Transformation**

✅ **Already implemented**:
- Horizontal flip (mirror effect)
- URL bar overlay
- Logo overlay
- Cropping and resizing

✅ **Consider adding**:
- Text overlays with episode info
- Color grading/filters
- Transition effects

---

### 5. **Track Your Sources**

```python
from copyright_mitigation import CopyrightMitigation

cm = CopyrightMitigation()

# Record each trailer
cm.add_trailer_record(
    trailer_name="series_trailer_en.mp4",
    source_clips=["episode1.mp4", "episode2.mp4"],
    music_file="licensed_track.mp3",
    music_license="Epidemic Sound - License #12345",
    narration_added=True,
    transformation_level="high"
)

# Check safety before upload
status = cm.check_trailer_safety("series_trailer_en.mp4")
print(status)
```

---

## 🎬 Complete Workflow for Copyright-Safe Trailers

### Step 1: Generate Trailer with Narration

```python
# Example: Generate a narrated trailer
from tts_utils import TrailerTTS
from copyright_mitigation import CopyrightMitigation

# 1. Create narration script
narration_segments = [
    {
        "id": "intro",
        "text": "Welcome to the most exciting series of the year on Dramo Club.",
        "duration": 5
    },
    {
        "id": "plot",
        "text": "Follow the journey of our heroes as they face incredible challenges.",
        "duration": 5
    },
    {
        "id": "outro",
        "text": "Watch the full series with premium dubbing at www.dramo.club",
        "duration": 5
    }
]

# 2. Generate TTS for each segment
tts = TrailerTTS()
narrated_segments = tts.generate_narration_segments(
    segments=narration_segments,
    output_dir="cache/tts",
    lang='en',
    gender='Male'
)

# 3. Generate trailer (use app.py or make_trailer.py)
# 4. Replace audio with licensed music
# 5. Mix in narration
# 6. Record in manifest
```

### Step 2: Replace Audio

```python
# Remove copyrighted audio and add licensed music
from moviepy import AudioFileClip

# Load your trailer
trailer = VideoFileClip("output/trailer.mp4")

# Remove original audio
trailer = trailer.without_audio()

# Add licensed music
music = AudioFileClip("licensed_music.mp3")
music = music.volumex(0.3)  # Background level

if music.duration < trailer.duration:
    music = music.loop(duration=trailer.duration)

trailer = trailer.with_audio(music)

# Save
trailer.write_videofile("output/trailer_safe.mp4")
```

### Step 3: Check Safety

```python
from copyright_mitigation import CopyrightMitigation

cm = CopyrightMitigation()

# Generate safety report
print(cm.generate_safety_report())

# Check specific trailer
status = cm.check_trailer_safety("trailer_safe.mp4")

if status["safe_for_upload"]:
    print("✓ Safe to upload!")
else:
    print("⚠ Issues found:")
    for issue in status["risk_factors"]:
        print(f"  - {issue}")
```

### Step 4: Add Disclaimer to Video Description

```python
from copyright_mitigation import CopyrightMitigation

cm = CopyrightMitigation()
disclaimer = cm.generate_disclaimer_text(lang='en')

print(disclaimer)
# Copy this to your video description
```

---

## 📋 Pre-Upload Checklist

Before uploading ANY trailer to YouTube/Instagram/Facebook:

- [ ] **Audio replaced** with licensed music (NOT original audio)
- [ ] **Narration added** (voiceover commentary)
- [ ] **Short clips only** (5-10 seconds per episode)
- [ ] **Heavy transformation** (overlays, flip, effects)
- [ ] **Disclaimer added** to video description
- [ ] **Sources documented** in asset manifest
- [ ] **Safety check passed** (run copyright_mitigation.py)
- [ ] **Test upload** as private/unlisted first
- [ ] **Music license** documented and valid

---

## 🎯 Platform-Specific Tips

### YouTube
- Upload as **Unlisted** first to check for Content ID claims
- Add substantial narration/commentary
- Use YouTube Audio Library music
- Be prepared to dispute claims with evidence

### Instagram/Facebook
- **MOST AGGRESSIVE** audio detection
- Remove ALL copyrighted audio - even 3 seconds triggers blocks
- Use Instagram's built-in music library for Reels
- Keep videos very short (15-30 seconds)

### TikTok
- Use TikTok's sound library when possible
- Similar to Instagram - very aggressive detection
- Heavy transformation essential

---

## ⚠️ What Happens If You Get a Claim

### YouTube Content ID Claim
1. Review in YouTube Studio
2. Options: Accept, Dispute, Remove audio, Delete
3. Most claims are NOT strikes (video stays up, revenue goes to claimant)

### Instagram/Facebook Block
1. Video blocked immediately
2. No appeal process usually
3. Must remove and re-upload with licensed audio

### Best Response
- Don't panic
- If you don't have rights, remove content
- Replace audio with licensed music
- Add more narration/commentary
- Re-upload

---

## 🛡️ Summary: The Safest Approach

1. ✅ **Use licensed music ONLY** (Epidemic Sound, Artlist, YouTube Audio Library)
2. ✅ **Add narration/commentary** (use TTS features - already implemented!)
3. ✅ **Keep clips short** (5 seconds - already set)
4. ✅ **Heavy transformation** (overlays, flip - already done)
5. ✅ **Document everything** (use copyright_mitigation.py)
6. ✅ **Test privately first** (unlisted/private uploads)
7. ✅ **Add disclaimers** (in video description)

---

## 🚀 Quick Commands

```powershell
# Test TTS
python tts_utils.py

# Check copyright safety
python copyright_mitigation.py

# Generate trailer (web interface)
python app.py

# Generate trailer (command line)
python make_trailer.py
```

---

## 📞 Need Help?

1. Read `COPYRIGHT_GUIDE.md` for detailed platform rules
2. Check `README.md` for technical setup
3. Run `python copyright_mitigation.py` for safety report

---

**Remember**: The goal is to create ORIGINAL, TRANSFORMATIVE content that adds value, not just redistribute copyrighted material. Narration + licensed music + heavy editing = much safer!
