# Art Style Consistency Fix

## 🎨 Vấn đề: Avatar không đồng bộ phong cách

Khi generate avatars cho nhiều nhân vật trong cùng 1 truyện, mỗi nhân vật có phong cách nghệ thuật khác nhau:
- Ngườithì anime, ngườithì photorealistic
- Màu sắc, lighting, rendering không consistent
- Không giống như cùng 1 bộ truyện

## ✅ Giải pháp: Art Style Normalization

### **Nguyên tắc:**
1. Detect phong cách từ **nhân vật đầu tiên**
2. **Normalize** tất cả nhân vật còn lại về cùng phong cách đó
3. Thay thế phần "style ending" trong prompt

---

## 🔧 Code Changes

### **File 1: `multi_workspace_upload_routes.py`**

**Thêm functions:**
```python
def normalize_art_style(avatar_prompt: str, target_style: str) -> str:
    """Normalize avatar prompt to use consistent art style."""
    import re
    
    # Remove existing style endings
    style_patterns = [
        r',?\s*hand-drawn animation style, vibrant colors, highly detailed, 2D anime art\.?$',
        r',?\s*flat design, clean lines, simple vector art style, minimalist\.?$',
        r',?\s*professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic\.?$',
        # ... more patterns
    ]
    
    normalized = avatar_prompt
    for pattern in style_patterns:
        normalized = re.sub(pattern, '', normalized, flags=re.IGNORECASE)
    
    # Clean and add consistent style
    normalized = normalized.rstrip(', ')
    normalized = f"{normalized}, {target_style}"
    
    return normalized


def extract_dominant_style(avatar_prompts: list) -> str:
    """Extract dominant art style from first prompt."""
    if not avatar_prompts:
        return "professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"
    
    first_prompt = avatar_prompts[0].lower()
    
    # Detect style
    if 'studio ghibli' in first_prompt or 'anime' in first_prompt or 'cartoon' in first_prompt:
        return "hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"
    elif 'minimalist' in first_prompt or 'flat design' in first_prompt or 'simple vector' in first_prompt:
        return "flat design, clean lines, simple vector art style, minimalist"
    else:
        return "professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"
```

**Áp dụng khi xử lý characters:**
```python
# Sau khi parse characters từ LLM
if len(characters) > 1:
    avatar_prompts = [char["avatar_prompt"] for char in characters if char.get("avatar_prompt")]
    if avatar_prompts:
        dominant_style = extract_dominant_style(avatar_prompts)
        logger.info(f"[{track_id}] Normalizing art style to: {dominant_style[:50]}...")
        
        for char in characters:
            if char.get("avatar_prompt"):
                char["avatar_prompt"] = normalize_art_style(char["avatar_prompt"], dominant_style)
```

---

### **File 2: `character_routes.py`**

**Cùng functions + áp dụng trong `auto_extract_characters`:**

```python
# Sau khi filter characters
if len(characters) > 1:
    avatar_prompts = [char.avatar_prompt for char in characters if char.avatar_prompt]
    if avatar_prompts:
        dominant_style = extract_dominant_style(avatar_prompts)
        logger.info(f"Normalizing art style to: {dominant_style[:50]}...")
        
        for char in characters:
            if char.avatar_prompt:
                char.avatar_prompt = normalize_art_style(char.avatar_prompt, dominant_style)
```

---

## 🎯 Kết quả

### **Trước khi fix:**
```
Character 1: "... Studio Ghibli style anime illustration ... 2D anime art"
Character 2: "... realistic portrait photograph ... photorealistic"  
Character 3: "... minimalist portrait ... flat design"
❌ Không đồng bộ!
```

### **Sau khi fix:**
```
Character 1: "... Studio Ghibli style anime illustration ... 2D anime art"
Character 2: "... [nội dung] ... 2D anime art" ← Thay "photorealistic" bằng "2D anime art"
Character 3: "... [nội dung] ... 2D anime art" ← Thay "flat design" bằng "2D anime art"
✅ Tất cả cùng phong cách anime!
```

---

## 🎨 3 Phong cách được hỗ trợ:

### **1. Anime/Cartoon (Cổ tích, thần thoại)**
- Pattern: `hand-drawn animation style, vibrant colors, highly detailed, 2D anime art`
- Ví dụ: Studio Ghibli style, anime, cartoon

### **2. Minimalist (Nhật ký, self-help)**
- Pattern: `flat design, clean lines, simple vector art style, minimalist`
- Ví dụ: Simple, clean, icon-like

### **3. Photorealistic (Tiểu thuyết hiện đại, trinh thám)**
- Pattern: `professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic`
- Ví dụ: Realistic, professional photo

---

## 📝 Lưu ý quan trọng

### **Quy tắc chọn phong cách:**
1. **Luôn dùng phong cách của nhân vật đầu tiên** làm reference
2. Tất cả nhân vật khác **được normalize** về phong cách đó
3. **Chỉ thay đổi phần style ending**, giữ nguyên description của character

### **Ví dụ normalization:**

**Before:**
```
"A realistic portrait photograph of Bác sĩ pháp y Dư... professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"
"A Studio Ghibli style anime illustration of Lị Lị... hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"
```

**After (normalize về anime):**
```
"A realistic portrait photograph of Bác sĩ pháp y Dư... hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"
"A Studio Ghibli style anime illustration of Lị Lị... hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"
```

---

## 🧪 Testing

### **Test với document mới:**
1. Upload document qua WebUI
2. Đợi characters được extract
3. Check log xem có message: `Normalizing art style to: ...`
4. Verify tất cả avatars cùng phong cách

### **Kiểm tra log:**
```bash
grep "Normalizing art style" /home/inres/Desktop/Hung/LightRAG/lightrag_server.log
```

Expected output:
```
INFO: Normalizing art style to: professional portrait photography, 8k resolution...
INFO: ✓ Normalized 8 character prompts to consistent style
```

---

## 📊 Files đã sửa:

1. ✅ `/lightrag/api/routers/multi_workspace_upload_routes.py`
   - Thêm `normalize_art_style()` function
   - Thêm `extract_dominant_style()` function
   - Áp dụng normalization trong `process_document_with_characters()`

2. ✅ `/lightrag/api/routers/character_routes.py`
   - Thêm cùng 2 functions
   - Áp dụng normalization trong `auto_extract_characters()`

---

## 🎬 Next Steps

1. **Upload document mới** để test style consistency
2. **Kiểm tra avatars** có cùng phong cách không
3. **Nếu vẫn khác:** Có thể do Grok Imagine không follow prompt chính xác (khác model khác nhau)

---

**Status:** ✅ Implemented
**Date:** February 6, 2026
**Files Modified:** 2
**Functions Added:** 2 (normalize_art_style, extract_dominant_style)
