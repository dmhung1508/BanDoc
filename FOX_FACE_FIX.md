# Fox Face Fix - No More Animal Features on Humans

## 🦊 Vấn đề: Lý Thông có "mặt cáo" thật

**Prompt bị lỗi:**
```
"A Studio Ghibli style anime illustration of a cunning Vietnamese man Lý Thông... 
fox-like expression with scheming eyes..."
```

**Kết quả:** AI generate ảnh ngườicó mặt cáo thật 🦊❌

**Nguyên nhân:**
- LLM dùng từ "fox-like" để miêu tả tính cách xảo quyệt
- Grok Imagine hiểu theo nghĩa đen → tạo mặt cáo

---

## ✅ Giải pháp: 2 Lớp bảo vệ

### **Lớp 1: Cập nhật Prompt (Preventive)**

Thêm vào `CHARACTER_ANALYSIS_PROMPT`:

```
=== CẤM TUYỆT ĐỐI - KHÔNG ĐƯỢC SỬ DỤNG ===
❌ CÁC TỪ CẤM để miêu tả ngườitrong avatar_prompt:
- "fox-like", "cunning like a fox", "sly fox" (sẽ tạo mặt cáo thật)
- "cat-like", "feline features" (sẽ tạo mặt mèo)
- "wolf-like", "lupine" (sẽ tạo mặt sói)
- "bird-like", "avian" (sẽ tạo mặt chim)
- "reptilian", "snake-like" (sẽ tạo mặt rắn)
- "bear-like", "leonine" (sẽ tạo mặt gấu/sư tử)

✅ THAY THẾ BẰNG từ miêu tả ngườithật:
- Thay "fox-like expression" → "cunning expression with narrowed eyes"
- Thay "cat-like eyes" → "almond-shaped eyes with sharp gaze"
- Thay "wolf-like features" → "strong angular facial features"

QUY TẮC VÀNG: Tất cả nhân vật phải là ngườithật 100%!
```

---

### **Lớp 2: Sanitize Function (Corrective)**

**Function:** `sanitize_avatar_prompt()`

**Xử lý các trường hợp:**

| ❌ Từ cấm | ✅ Thay thế |
|-----------|-------------|
| fox-like expression | cunning expression with narrowed eyes |
| fox-like | sharp |
| sly fox | cunning person |
| cat-like eyes | almond-shaped eyes with sharp gaze |
| cat-like | graceful |
| feline features | elegant features |
| wolf-like | fierce |
| lupine features | strong angular features |
| bird-like | sharp |
| avian features | delicate features |
| snake-like | sinuous |
| reptilian features | cold sharp features |
| bear-like | strong burly |
| leonine features | noble strong features |
| mouse-like | small timid |
| rat-like | sneaky small |
| weasel-like | sneaky |
| owl-like | wise observant |
| eagle-like | sharp fierce |

**Xử lý thêm:**
- Remove phrases: "with a fox face", "with cat eyes", etc.
- Clean up double spaces
- Remove trailing commas

---

## 🔧 Code Changes

### **File 1: `character_routes.py`**

```python
def sanitize_avatar_prompt(avatar_prompt: str) -> str:
    """Remove animal-like comparisons from prompts."""
    import re
    
    animal_replacements = {
        r'fox-like\s+expression': 'cunning expression with narrowed eyes',
        r'fox[-\s]like': 'sharp',
        r'sly\s+fox': 'cunning person',
        # ... more patterns
    }
    
    sanitized = avatar_prompt
    for pattern, replacement in animal_replacements.items():
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)
    
    # Remove "with a/an [animal] face/expression/eyes" phrases
    sanitized = re.sub(
        r',?\s*with\s+(a\s+)?(fox|cat|wolf|...)\s+(face|expression|eyes|...)',
        '', sanitized, flags=re.IGNORECASE
    )
    
    return sanitized

# Áp dụng khi parse characters:
for char in parsed:
    name = char.get("name", "").strip()
    if name and len(name) >= 2:
        # Sanitize để loại bỏ từ miêu tả động vật
        avatar_prompt = sanitize_avatar_prompt(char.get("avatar_prompt", ""))
        
        characters.append(CharacterInfo(
            name=name,
            avatar_prompt=avatar_prompt,  # Đã làm sạch
            ...
        ))
```

### **File 2: `multi_workspace_upload_routes.py`**

- Thêm cùng `sanitize_avatar_prompt()` function
- Áp dụng khi parse characters trong `process_document_with_characters()`

---

## 🎯 Kết quả

### **Trước khi fix:**
```
Prompt: "fox-like expression with scheming eyes"
Result: 🦊 Mặt cáo thật
```

### **Sau khi fix:**
```
Prompt: "cunning expression with narrowed eyes"
Result: 😏 Ngườicó vẻ mặt xảo quyệt (vẫn là ngườithật)
```

---

## 📝 Danh sách động vật bị cấm

**Bị cấm hoàn toàn trong miêu tả khuôn mặt:**
- 🦊 Fox / Cáo
- 🐱 Cat / Mèo
- 🐺 Wolf / Sói
- 🐦 Bird / Chim
- 🐍 Snake / Rắn
- 🐻 Bear / Gấu
- 🦁 Lion / Sư tử
- 🐭 Mouse / Chuột
- 🐀 Rat / Chuột cống
- 🦉 Owl / Cú
- 🦅 Eagle / Đại bàng
- Weasel / Chồn

---

## 🧪 Testing

### **Test prompt bị lỗi:**
```python
test_prompt = "A Studio Ghibli style anime illustration of Lý Thông, fox-like expression with scheming eyes, thin mustache..."

sanitized = sanitize_avatar_prompt(test_prompt)
print(sanitized)
```

**Expected output:**
```
"A Studio Ghibli style anime illustration of Lý Thông, cunning expression with narrowed eyes, thin mustache..."
```

✅ Đã remove "fox-like", thay bằng "cunning"

---

## 📊 Files đã sửa:

1. ✅ `/lightrag/api/routers/character_routes.py`
   - Thêm `sanitize_avatar_prompt()` function
   - Cập nhật `CHARACTER_ANALYSIS_PROMPT` với rules cấm
   - Áp dụng sanitization khi parse characters

2. ✅ `/lightrag/api/routers/multi_workspace_upload_routes.py`
   - Thêm `sanitize_avatar_prompt()` function
   - Áp dụng sanitization trong `process_document_with_characters()`

---

## 🎬 Next Steps

1. **Upload document mới** có nhân vật "xảo quyệt"
2. **Kiểm tra log** xem có "Sanitized avatar prompt" không
3. **Verify** avatar là ngườithật, không có tai/mũi động vật

---

## 💡 Lưu ý

**Vẫn có thể bị lỗi nếu:**
- Grok Imagine không follow prompt chính xác (model khác nhau)
- Dùng từ quá sáng tạo mà chưa có trong blacklist
- Nhân vật là yêu tinh/ngườisói (thì đúng là phải có đặc điểm động vật)

**Giải pháp backup:**
- Luôn kiểm tra avatar sau khi generate
- Nếu vẫn có mặt động vật, regenerate với prompt đã làm sạch thủ công

---

**Status:** ✅ Implemented
**Date:** February 6, 2026
**Files Modified:** 2
**Functions Added:** 1 (sanitize_avatar_prompt)
**Prompt Rules Added:** Cấm 12+ loại động vật
