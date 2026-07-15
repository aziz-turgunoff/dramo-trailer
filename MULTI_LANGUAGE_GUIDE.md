# Multi-Language Voiceover Feature Guide

## 🌍 Generate All 3 Languages at Once!

**New Feature**: You can now provide narration text in English, Russian, and Uzbek, and generate all 3 voiceovers simultaneously!

---

## 🎯 How to Use

### **Step 1: Open Web Interface**
```powershell
python app.py
```
Open http://localhost:5000

### **Step 2: Navigate to Narration Section**
Scroll to **"🎙️ Add Narration"** section

### **Step 3: Enter Text for All 3 Languages**

You'll see 3 text boxes:

```
┌─────────────────────────────────────────┐
│ English Narration                       │
│ ┌─────────────────────────────────────┐ │
│ │ Enter English text here...          │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ Russian Narration (Русский)             │
│ ┌─────────────────────────────────────┐ │
│ │ Введите текст на русском...         │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ Uzbek Narration (O'zbek)                │
│ ┌─────────────────────────────────────┐ │
│ │ O'zbek tilida matn kiriting...      │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ Voice Gender: [Male ▼]                  │
│                                         │
│ [🎙️ Generate All 3 Voiceovers]         │
└─────────────────────────────────────────┘
```

### **Step 4: Click "Generate All 3 Voiceovers"**

The system will:
1. Generate English voiceover
2. Generate Russian voiceover
3. Generate Uzbek voiceover
4. Display all 3 audio players

### **Step 5: Preview All Voiceovers**

```
✓ All voiceovers generated successfully!

┌─────────────────────────────────────────┐
│ 🇬🇧 English                              │
│ [▶ Audio Player ═══════════════════]    │
│                                         │
│ 🇷🇺 Russian                              │
│ [▶ Audio Player ═══════════════════]    │
│                                         │
│ 🇺🇿 Uzbek                                │
│ [▶ Audio Player ═══════════════════]    │
└─────────────────────────────────────────┘
```

---

## 📝 Example Usage

### **Example 1: Romance Series**

**English:**
```
What would you do if you fell in love with someone you could never have? 
Meet Emma, a talented artist struggling in the big city. When she meets 
Alex, everything changes. But there's one problem: he's engaged to someone 
else. Watch the complete series on Dramo Club.
```

**Russian:**
```
Что бы вы сделали, если бы влюбились в человека, которого никогда не 
сможете иметь? Познакомьтесь с Эммой, талантливой художницей, которая 
борется в большом городе. Когда она встречает Алекса, все меняется. 
Но есть одна проблема: он помолвлен с другой. Смотрите полный сериал 
на Dramo Club.
```

**Uzbek:**
```
Agar siz hech qachon ega bo'lolmaydigan odamga oshiq bo'lsangiz nima 
qilardingiz? Emma bilan tanishing, katta shaharda kurashayotgan iste'dodli 
rassom. U Aleks bilan uchrashganda hamma narsa o'zgaradi. Lekin bitta 
muammo bor: u boshqasi bilan unashtirilgan. To'liq serialni Dramo Club 
da tomosha qiling.
```

**Then click**: "🎙️ Generate All 3 Voiceovers"

---

## 💡 Tips & Best Practices

### **Translation Tips:**
1. ✅ **Keep the same structure** across all languages
2. ✅ **Maintain similar length** (within 10-20% difference)
3. ✅ **Preserve emotional tone** in translation
4. ✅ **Keep "Dramo Club" in English** (brand name)
5. ✅ **Adapt cultural references** if needed

### **Voice Selection:**
- **Male voice**: Better for action, thriller, crime genres
- **Female voice**: Better for romance, drama, family genres
- **Consistent across languages**: Use same gender for all 3

### **Quality Check:**
1. Listen to all 3 voiceovers
2. Check pronunciation (especially names)
3. Verify timing matches video length
4. Ensure emotional tone is consistent

---

## 🚀 Quick Workflow

### **Option 1: Use Template + Translate**
1. Click a template button (e.g., "❤️ Romance")
2. English text auto-fills
3. Translate to Russian and Uzbek
4. Paste translations in respective boxes
5. Click "Generate All 3 Voiceovers"

### **Option 2: Write Custom Text**
1. Write your own English narration
2. Translate to Russian and Uzbek
3. Paste all 3 texts
4. Click "Generate All 3 Voiceovers"

### **Option 3: Partial Generation**
- You can leave any language blank
- Only filled languages will be generated
- Example: Only English + Russian (skip Uzbek)

---

## 🎬 Integration with Trailers

### **After Generating Voiceovers:**

1. **Download audio files** (right-click audio player → Save)
   - `web_narration_en.mp3`
   - `web_narration_ru.mp3`
   - `web_narration_uz.mp3`

2. **Mix with video** (use video editor):
   - Remove original audio (or lower to 10-20%)
   - Add licensed background music (20-30% volume)
   - Add narration voiceover (100% volume)
   - Export final video

3. **Generate separate trailers**:
   - English trailer → Use English voiceover
   - Russian trailer → Use Russian voiceover
   - Uzbek trailer → Use Uzbek voiceover

---

## 📊 Benefits

### **Time Saving:**
- **Before**: Generate 3 voiceovers separately (3 clicks, 3 waits)
- **After**: Generate all 3 at once (1 click, 1 wait)
- **Saved**: ~70% time reduction

### **Consistency:**
- Same voice gender across all languages
- Same emotional tone
- Same timing and pacing
- Professional quality

### **Convenience:**
- All audio players in one place
- Easy comparison between languages
- Quick preview before downloading

---

## 🛠️ Troubleshooting

### **"All TTS generations failed"**
- Check internet connection (Edge-TTS needs connection)
- Verify text is not too long (max ~500 characters per language)
- Try generating one language at a time

### **One language failed**
- Check if text contains special characters
- Verify language-specific text is correct
- Try shorter text for that language

### **Audio not playing**
- Check browser compatibility (Chrome, Firefox, Edge)
- Verify audio files generated in `cache/tts/`
- Try refreshing the page

---

## 📝 Example Narration Scripts (All 3 Languages)

### **Short Teaser (30 seconds)**

**English:**
```
One moment. One choice. Everything changes. Watch as ordinary people face 
extraordinary circumstances. Love, betrayal, secrets, and lies. This is 
the series everyone's obsessed with. Stream now on Dramo Club.
```

**Russian:**
```
Один момент. Один выбор. Все меняется. Смотрите, как обычные люди 
сталкиваются с необычными обстоятельствами. Любовь, предательство, 
секреты и ложь. Это сериал, которым все одержимы. Смотрите сейчас 
на Dramo Club.
```

**Uzbek:**
```
Bir lahza. Bir tanlov. Hamma narsa o'zgaradi. Oddiy odamlar g'ayrioddiy 
vaziyatlarga duch kelishini tomosha qiling. Sevgi, xiyonat, sirlar va 
yolg'on. Bu hamma sevib tomosha qilayotgan serial. Dramo Club da hozir 
tomosha qiling.
```

---

## ✅ Checklist

Before generating voiceovers:

- [ ] English text entered (or leave blank to skip)
- [ ] Russian text entered (or leave blank to skip)
- [ ] Uzbek text entered (or leave blank to skip)
- [ ] Voice gender selected (Male/Female)
- [ ] Text length is reasonable (~100-500 characters)
- [ ] Translations maintain similar structure
- [ ] "Dramo Club" kept in English across all languages

After generating:

- [ ] All 3 audio players loaded successfully
- [ ] Listened to each voiceover
- [ ] Pronunciation is correct
- [ ] Emotional tone is consistent
- [ ] Ready to download and use

---

## 🎉 Summary

**New Multi-Language Feature:**
- ✅ Enter text for EN, RU, UZ simultaneously
- ✅ Generate all 3 voiceovers with one click
- ✅ Preview all 3 audio players in one place
- ✅ Save time and ensure consistency
- ✅ Professional quality for all languages

**Start using now:**
```powershell
python app.py
```

Open http://localhost:5000 and scroll to "🎙️ Add Narration" section!

---

*Feature added: April 17, 2026*
