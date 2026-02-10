# Avatar Generation Prompt System - Complete Guide

## Overview

Professional avatar generation system with **9 genre-specific prompt templates** optimized for DALL-E 3, designed for Vietnamese reading app with circular avatar format.

**Module:** `/home/inres/Desktop/Hung/LightRAG/lightrag/api/avatar_prompts.py`

---

## Supported Genres

### 1. **Ngôn tình / Romance** (`ngon_tinh`)
**Style:** Cinematic photo-realistic, soft romantic tones  
**Best for:** Modern urban romance, historical romance, CEO romance  

**Keywords:** ngôn tình, romance, tình cảm, love, romantic, CEO, tổng tài  

**Prompt Features:**
- Attractive young adult (20-30 years old)
- Soft longing expression, sparkling eyes
- Elegant modern attire or hanfu/qipao
- Dreamy backgrounds: rainy city, vintage café, cherry blossoms, moonlit palace
- Balanced cool-warm tones (blue + golden light)

---

### 2. **Xuyên không / Time Travel** (`xuyen_khong`)
**Style:** Modern 2D anime-inspired illustration  
**Best for:** Transmigration, rebirth, portal fantasy  

**Keywords:** xuyên không, time travel, transmigration, rebirth, trọng sinh, portal  

**Prompt Features:**
- Fusion of modern + ancient clothing
- Confident or surprised expression
- Portal scene blending eras
- Vibrant yet elegant colors
- Expressive wide eyes showing wonder and determination

---

### 3. **Tiên hiệp / Cultivation & Xianxia** (`tien_hiep`)
**Style:** Epic fantasy illustration, semi-realistic anime  
**Best for:** Cultivation novels, immortal stories, wuxia  

**Keywords:** tiên hiệp, cultivation, xianxia, tu tiên, immortal, kim đan  

**Prompt Features:**
- Powerful cultivator in flowing immortal robes
- Holding glowing sword or spiritual orb
- Surrounded by energy particles, mist, celestial clouds
- Rich blues, purples, gold accents
- Eyes emitting subtle light

---

### 4. **Hệ thống / System & LitRPG** (`he_thong`)
**Style:** Futuristic game-like illustration  
**Best for:** System novels, LitRPG, gaming worlds  

**Keywords:** hệ thống, system, level, skill, quest, status, vô địch  

**Prompt Features:**
- Modern protagonist in streetwear or light armor
- Holographic interface (status bars, skill icons, blue panels)
- Confident, strategic expression
- Blended real-world + game environment
- Vibrant neon blue-cyan accents

---

### 5. **Đam mỹ / Boys' Love (BL)** (`dam_my`)
**Style:** Soft romantic illustrated, delicate anime  
**Best for:** BL novels, danmei, yaoi  

**Keywords:** đam mỹ, bl, boys love, yaoi, danmei  

**Prompt Features:**
- Young male characters in intimate composition
- Soft gazes, light blush, subtle smiles
- Modern stylish clothing or school uniforms
- Pastel tones (pink, lavender, soft blue)
- Warm and tender atmosphere

---

### 6. **Kinh dị / Horror & Mystery** (`kinh_di`)
**Style:** Dark realistic/semi-realistic, cinematic  
**Best for:** Horror, mystery, detective, thriller  

**Keywords:** kinh dị, horror, ghost, murder, thám tử, detective, điều tra, investigate  

**Prompt Features:**
- Intense, wary expression with shadowed eyes
- Dark coat or simple detective attire
- Dimly lit with eerie fog, abandoned mansion, rainy alley
- High contrast cool blue-gray + red accents
- Grainy texture for suspense

---

### 7. **Truyện teen / Youth & School Life** (`truyen_teen`)
**Style:** Bright cute anime illustration  
**Best for:** Teen romance, school life, coming-of-age  

**Keywords:** truyện teen, youth, teen, school life, học đường, thanh xuân, học sinh  

**Prompt Features:**
- Lively high-school-aged character
- Bright smile, energetic pose
- School uniform or casual trendy clothes
- Vibrant campus, cherry blossom path, city park
- Cute colorful chibi-anime style

---

### 8. **Cổ tích / Fairy Tale & Mythology** (`co_tich`)
**Style:** Studio Ghibli anime illustration  
**Best for:** Fairy tales, mythology, legends, fables  

**Keywords:** cổ tích, fairy tale, thần thoại, mythology, truyền thuyết, legend, ngụ ngôn  

**Prompt Features:**
- Big expressive eyes
- Traditional ancient Vietnamese clothing
- Warm village or nature background
- Hand-drawn animation style
- Vibrant nostalgic colors

---

### 9. **Hiện đại / Modern Realistic** (`hien_dai`)
**Style:** Professional portrait photography  
**Best for:** Modern novels, contemporary stories  

**Prompt Features:**
- Photorealistic portrait
- Modern casual or professional attire
- Soft blurred background
- Natural lighting, sharp focus
- 8K resolution, cinematic quality

---

## Genre Detection Algorithm

### Priority Order (High to Low)

1. **System/LitRPG** - Very specific keywords (hệ thống, system, level, skill)
2. **Time Travel** - Transmigration keywords (xuyên không, trọng sinh)
3. **Cultivation** - Xianxia keywords (tu tiên, kim đan, immortal)
4. **Horror/Mystery** - Detective/horror context (NOT fairy tale monsters)
5. **Teen/School** - School keywords (học sinh, student, school)
6. **BL/Danmei** - Specific BL keywords
7. **Romance vs Fairy Tale** - Context-based decision:
   - Modern indicators → Romance
   - Ancient + monsters → Fairy Tale
8. **Fallback** - Ancient → Fairy Tale, else → Modern Realistic

### Smart Detection Features

✅ **Context-aware**: Distinguishes "yêu quái" (fairy tale monster) from "ma quỷ" (horror ghost)  
✅ **Modern vs Ancient**: Detects time period from keywords  
✅ **Composite genres**: Handles BL teen, ancient romance, etc.  
✅ **Fallback logic**: Always returns a valid genre  

---

## Usage Examples

### Example 1: Basic Usage

```python
from lightrag.api.avatar_prompts import generate_avatar_prompt

prompt = generate_avatar_prompt(
    character_name="Thạch Sanh",
    character_description="a brave young hero",
    age="young adult",
    gender="male",
    physical_features="strong build, determined eyes, short black hair",
    expression="confident and courageous",
    story_context="Thạch Sanh cứu công chúa khỏi yêu quái"
)

# Auto-detects: co_tich (fairy tale)
# Returns: "A Studio Ghibli style anime illustration of..."
```

### Example 2: Pre-detected Genre

```python
from lightrag.api.avatar_prompts import generate_avatar_prompt, detect_genre_from_text

# Detect first
genre = detect_genre_from_text("CEO lạnh lùng phải lòng cô thư ký")
# Returns: "ngon_tinh"

# Generate with pre-detected genre
prompt = generate_avatar_prompt(
    character_name="Lý Hạo Thiên",
    character_description="a cold CEO",
    age="30-year-old",
    gender="male",
    physical_features="sharp jawline, piercing eyes, perfectly styled hair",
    expression="cold yet gentle when looking at her",
    detected_genre=genre  # Skip auto-detection
)

# Returns: "Create an avatar for a romance (ngôn tình) novel..."
```

### Example 3: Custom Attire & Background

```python
prompt = generate_avatar_prompt(
    character_name="Linh Nhi",
    character_description="a powerful cultivator",
    age="young adult",
    gender="female",
    physical_features="flowing white hair, glowing purple eyes",
    expression="transcendent and focused",
    attire="white immortal robes with golden phoenix embroidery",
    background="floating above misty jade mountains at sunset",
    story_context="Tu tiên giả Linh Nhi đạt cảnh giới kim đan"
)

# Uses custom attire/background instead of defaults
```

---

## Testing Results

### Genre Detection Accuracy

```
✓ 'Thạch Sanh cứu công chúa khỏi yêu quái' → co_tich
✓ 'Cô gái xuyên vào thế giới cổ đại' → xuyen_khong
✓ 'Tu tiên giả đạt đến cảnh giới kim đan' → tien_hiep
✓ 'Nhận được hệ thống vô địch sau khi trọng sinh' → he_thong
✓ 'Thám tử điều tra vụ án giết người bí ẩn' → kinh_di
✓ 'Học sinh cấp 3 yêu thầm bạn cùng lớp' → truyen_teen
✓ 'CEO lạnh lùng phải lòng cô thư ký' → ngon_tinh
```

**Accuracy: 7/7 (100%)**

---

## Integration with Character Routes

### Current System
File: `/home/inres/Desktop/Hung/LightRAG/lightrag/api/routers/character_routes.py`

The current system uses a simpler prompt in `CHARACTER_ANALYSIS_PROMPT` (lines 46-110).

### Migration Plan (Optional)

To use the new professional prompts:

```python
from lightrag.api.avatar_prompts import generate_avatar_prompt, detect_genre_from_text

# In character analysis LLM response processing:
genre = detect_genre_from_text(
    text=document_content,
    entities=[char["name"] for char in characters],
    relationships=graph_edges
)

for character in characters:
    avatar_prompt = generate_avatar_prompt(
        character_name=character["name"],
        character_description=character["description"],
        age=character.get("age", "young adult"),
        gender=character.get("gender", "person"),
        physical_features=character.get("features", ""),
        expression=character.get("personality", "confident"),
        story_context=document_content[:500],
        detected_genre=genre
    )
    
    character["avatar_prompt"] = avatar_prompt
```

---

## API Parameters

### `detect_genre_from_text()`

```python
def detect_genre_from_text(
    text: str,                    # Story content or description
    entities: list = None,        # List of entity names/descriptions  
    relationships: list = None    # List of relationship descriptions
) -> str:                         # Returns genre key
```

### `generate_avatar_prompt()`

```python
def generate_avatar_prompt(
    character_name: str,              # Required: Character name
    character_description: str,       # Required: Description from story
    age: str = "young adult",         # Age descriptor
    gender: str = "person",           # Gender: male/female/person
    physical_features: str = "",      # Hair, eyes, face details
    expression: str = "confident...", # Facial expression
    attire: str = None,               # Clothing (uses genre default if None)
    background: str = None,           # Background (uses genre default if None)
    story_context: str = "",          # Full story for genre detection
    detected_genre: str = None        # Pre-detected genre (skips auto-detect)
) -> str:                             # Returns complete DALL-E 3 prompt
```

---

## Performance Considerations

### Speed
- **Genre detection**: ~0.001s (keyword matching)
- **Prompt generation**: ~0.001s (string formatting)
- **Total overhead**: Negligible (<1ms)

### Memory
- **Template storage**: ~15KB (9 templates)
- **Runtime**: Minimal (no ML models, pure Python)

---

## Future Enhancements

### Planned Features
1. ✅ **Genre-specific prompts** (DONE)
2. ✅ **Auto genre detection** (DONE)
3. ✅ **Smart fairy tale vs horror detection** (DONE)
4. 🔄 **Integration with character_routes.py** (TODO)
5. 🔄 **A/B testing framework** for prompt quality
6. 🔄 **Multilingual support** (Chinese, English prompts)
7. 🔄 **Custom genre templates** via config file

### Customization Options
- Add new genres to `GENRE_AVATAR_PROMPTS` dict
- Modify detection keywords for better accuracy
- Adjust priority order in `detect_genre_from_text()`
- Override templates per workspace via config

---

## Troubleshooting

### Issue: Wrong Genre Detected

**Solution:** Add more specific keywords to `story_context` parameter or pass `detected_genre` explicitly.

### Issue: Template Formatting Error

**Solution:** Ensure all required placeholders are in format_args dict. The system has fallback handling.

### Issue: Generic Prompts

**Solution:** Provide detailed `physical_features`, `attire`, and `background` parameters for more specific results.

---

## Credits

**Prompt Templates:** Based on professional reading app avatar design patterns  
**Genre System:** Optimized for Vietnamese web novel genres  
**Implementation:** LightRAG team  

**Version:** 1.0  
**Date:** February 5, 2026  
**Status:** ✅ Production Ready
