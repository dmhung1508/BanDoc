# 📚 LightRAG API - Hướng Dẫn Sử Dụng Đầy Đủ

## 🎯 Mục Lục

1. [Giới Thiệu](#giới-thiệu)
2. [Quick Start - 3 Bước Đơn Giản](#quick-start)
3. [API Endpoints Chi Tiết](#api-endpoints-chi-tiết)
   - [1. Upload Sách & Tự Động Tạo Workspace](#1-upload-sách--tự-động-tạo-workspace)
   - [2. Lấy Danh Sách Nhân Vật](#2-lấy-danh-sách-nhân-vật)
   - [3. Chat Với Nhân Vật](#3-chat-với-nhân-vật)
4. [Code Examples](#code-examples)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)

---

## Giới Thiệu

LightRAG API cho phép bạn:
- ✅ Upload sách/tài liệu (PDF, TXT, DOCX, MD)
- ✅ Tự động trích xuất nhân vật với AI
- ✅ Tạo avatar cho nhân vật bằng DALL-E 3
- ✅ Chat với nhân vật theo roleplay
- ✅ Quản lý đa workspace (mỗi sách = 1 workspace)

**Base URL:** `https://graph.8am.vn` hoặc `http://localhost:8503`

---

## Quick Start

### Bước 1: Upload Sách (Tự Động Tạo Workspace)

```bash
curl -X POST https://graph.8am.vn/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -F "file=@truyen_kiem_hiep.pdf"
```

**Phản hồi:**
```json
{
  "status": "success",
  "message": "File uploaded. Processing in background (will auto-extract characters and generate avatars).",
  "track_id": "upload_1738024567_abc123",
  "workspace": "truyen_kiem_hiep_2024"
}
```

⏳ **Đợi 2-3 phút** để hệ thống xử lý: index → trích xuất nhân vật → tạo avatar

### Bước 2: Lấy Danh Sách Nhân Vật

```bash
curl https://graph.8am.vn/graphs/workspace/main-characters \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024"
```

**Phản hồi:**
```json
{
  "nodes": [
    {
      "name": "Trương Tam Phong",
      "description": "Kỳ tài võ học, sáng lập Võ Đang phái...",
      "avatar_url": "/avatars/truyen_kiem_hiep_2024/Trương_Tam_Phong.png",
      "avatar_prompt": "...",
      "roleplay_prompt": "Bạn là Trương Tam Phong...",
      "degree": 45,
      "rank": 1
    }
  ]
}
```

### Bước 3: Chat Với Nhân Vật

```bash
curl -X POST https://graph.8am.vn/query/data \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Thưa sư phụ, đệ tử muốn học Thái Cực Quyền",
    "mode": "global",
    "character_name": "Trương Tam Phong"
  }'
```

**Phản hồi:**
```json
{
  "status": "success",
  "data": {
    "response": "Ta thấy ngươi tư chất không tệ. Thái Cực Quyền chú trọng ý không trọng hình, ngươi phải tĩnh tâm tu luyện..."
  }
}
```

---

## API Endpoints Chi Tiết

### 1. Upload Sách & Tự Động Tạo Workspace

#### Endpoint
```
POST /documents/upload/workspace
```

#### Headers
```
LIGHTRAG-WORKSPACE: {tên_workspace}
```

**Lưu ý:** 
- Workspace name sẽ được tự động tạo nếu chưa tồn tại
- Nên dùng tên có ý nghĩa: `kiem_hiep_2024`, `truyen_co_tich`, etc.
- Không dùng ký tự đặc biệt, dùng `_` thay vì space

#### Body (multipart/form-data)
```
file: {file_binary}
```

#### Định Dạng File Hỗ Trợ
- ✅ PDF (`.pdf`)
- ✅ Text (`.txt`)
- ✅ Markdown (`.md`)
- ✅ Word (`.docx`)
- ✅ EPUB (`.epub`)

#### Response

**Success (200):**
```json
{
  "status": "success",
  "message": "File 'truyen.pdf' uploaded to workspace 'kiem_hiep_2024'. Processing in background (will auto-extract characters and generate avatars).",
  "track_id": "upload_1738024567_abc123",
  "workspace": "kiem_hiep_2024"
}
```

**Duplicate (200):**
```json
{
  "status": "duplicated",
  "message": "File 'truyen.pdf' already exists in workspace 'kiem_hiep_2024' (Status: completed).",
  "track_id": "upload_1738020000_old123",
  "workspace": "kiem_hiep_2024"
}
```

**Error (400/500):**
```json
{
  "detail": "Unsupported file type. Supported types: ['.pdf', '.txt', '.md', '.docx', '.epub']"
}
```

#### Background Processing Timeline

| Bước | Thời Gian | Mô Tả |
|------|-----------|-------|
| 1. Index Document | 30-60s | Phân tích và lưu nội dung vào vector DB |
| 2. Extract Characters | 10-20s | LLM trích xuất nhân vật từ nội dung |
| 3. Generate Avatars | 10-30s/avatar | DALL-E 3 tạo ảnh cho từng nhân vật |
| 4. Download Avatars | 5-10s/avatar | Tải và lưu avatar về local storage |
| **Tổng** | **2-5 phút** | Tùy số lượng nhân vật |

#### Ví Dụ Curl

```bash
# Upload PDF
curl -X POST https://graph.8am.vn/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -F "file=@/path/to/truyen_kiem_hiep.pdf"

# Upload TXT
curl -X POST https://graph.8am.vn/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: sach_van_hoc" \
  -F "file=@truyen_kieu.txt"

# Upload với tên workspace tự động
WORKSPACE="book_$(date +%s)"
curl -X POST https://graph.8am.vn/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE" \
  -F "file=@my_book.pdf"
```

---

### 2. Lấy Danh Sách Nhân Vật

#### Endpoint
```
GET /graphs/workspace/main-characters
```

#### Headers
```
LIGHTRAG-WORKSPACE: {tên_workspace}
```

#### Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_nodes` | integer | 50 | Số lượng nhân vật tối đa trả về |
| `include_edges` | boolean | true | Có trả về quan hệ giữa nhân vật không |

#### Response

```json
{
  "nodes": [
    {
      "id": "Trương Tam Phong",
      "name": "Trương Tam Phong",
      "description": "Kỳ tài võ học thế kỷ, sáng lập Võ Đang phái, nội công siêu phàm...",
      "avatar_url": "/avatars/truyen_kiem_hiep_2024/Trương_Tam_Phong.png",
      "avatar_prompt": "old wise Chinese martial arts master, long white beard, calm gentle eyes, wearing traditional Taoist robes...",
      "roleplay_prompt": "Bạn là Trương Tam Phong, kỳ tài võ học, sư phụ Võ Đang. Phong cách: ôn hòa trầm tĩnh, dùng 'ta' và 'ngươi', hay dạy đạo lý võ học...",
      "degree": 45,
      "rank": 1
    },
    {
      "id": "Trương Vô Kỵ",
      "name": "Trương Vô Kỵ",
      "description": "Đệ tử Minh Giáo, thông minh nhân từ, thạo Cửu Dương Thần Công...",
      "avatar_url": "/avatars/truyen_kiem_hiep_2024/Trương_Vô_Kỵ.png",
      "avatar_prompt": "young Chinese hero, 20s, handsome face, determined eyes...",
      "roleplay_prompt": "Bạn là Trương Vô Kỵ...",
      "degree": 52,
      "rank": 2
    }
  ],
  "edges": [
    {
      "source": "Trương Tam Phong",
      "target": "Trương Vô Kỵ",
      "description": "sư đồ, dạy võ"
    }
  ],
  "count": 2,
  "edge_count": 1,
  "filters": {
    "max_nodes": 50,
    "include_edges": true
  },
  "workspace": "truyen_kiem_hiep_2024"
}
```

#### Avatar URL Format

Avatars được lưu tại local storage và có thể truy cập qua:

```
https://graph.8am.vn/avatars/{workspace}/{character_name}.png
```

**Ví dụ:**
```
https://graph.8am.vn/avatars/truyen_kiem_hiep_2024/Trương_Tam_Phong.png
```

**Lưu ý:**
- ✅ URL này **KHÔNG BAO GIỜ HẾT HẠN** (lưu local)
- ✅ Ảnh chất lượng cao 1024x1024 PNG
- ⚠️ Một số nhân vật có thể có `avatar_url: null` nếu generation thất bại

#### Ví Dụ Curl

```bash
# Lấy top 10 nhân vật chính
curl "https://graph.8am.vn/graphs/workspace/main-characters?max_nodes=10" \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024"

# Lấy tất cả nhân vật không cần edges
curl "https://graph.8am.vn/graphs/workspace/main-characters?max_nodes=100&include_edges=false" \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024"

# Lưu kết quả vào file
curl "https://graph.8am.vn/graphs/workspace/main-characters" \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -o characters.json
```

---

### 3. Chat Với Nhân Vật

#### Endpoint
```
POST /query
```

#### Headers
```
LIGHTRAG-WORKSPACE: {tên_workspace}
Content-Type: application/json
```

#### Body (JSON)

```json
{
  "query": "Câu hỏi hoặc tin nhắn của bạn",
  "mode": "global",
  "character_name": "Tên nhân vật"
}
```

#### Parameters Chi Tiết

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `query` | string | ✅ | Câu hỏi/tin nhắn gửi đến nhân vật |
| `mode` | string | ✅ | Chế độ query: `"global"`, `"local"`, `"hybrid"`, `"naive"` |
| `character_name` | string | ❌ | Tên nhân vật để chat roleplay. Nếu không có, trả lời bình thường |
| `only_need_context` | boolean | ❌ | `true` = chỉ lấy context, không generate response |
| `top_k` | integer | ❌ | Số lượng chunks liên quan tối đa (default: 60) |

#### Query Modes

| Mode | Mô Tả | Khi Nào Dùng |
|------|-------|--------------|
| `global` | Tìm kiếm toàn bộ knowledge graph | Chat chung, hỏi về tổng quan |
| `local` | Tìm kiếm local chunks | Hỏi chi tiết cụ thể |
| `hybrid` | Kết hợp global + local | Cân bằng tổng quan & chi tiết |
| `naive` | Tìm kiếm vector thuần túy | So sánh performance |

**Khuyến nghị:** Dùng `"global"` cho chat với nhân vật

#### Response

**Success:**
```json
{
  "status": "success",
  "message": "Query processed successfully",
  "data": {
    "response": "Ta thấy ngươi tư chất không tệ, có thể tu luyện Thái Cực Quyền. Nhưng ngươi phải nhớ, võ học chân chính không phải ở chiêu thức mà ở tâm pháp. Ta sẽ dạy ngươi từ cơ bản...",
    "context_used": 850
  },
  "metadata": {
    "workspace": "truyen_kiem_hiep_2024",
    "mode": "global",
    "character_name": "Trương Tam Phong",
    "processing_time": 2.34
  }
}
```

**Error:**
```json
{
  "status": "failure",
  "message": "Character 'Tên Sai' not found in workspace",
  "data": {},
  "metadata": {}
}
```

#### Roleplay System

Khi có `character_name`, hệ thống sẽ:
1. ✅ Tìm nhân vật trong database
2. ✅ Lấy `roleplay_prompt` (hướng dẫn AI đóng vai)
3. ✅ Inject vào system prompt
4. ✅ AI sẽ trả lời theo tính cách nhân vật

**Ví dụ roleplay_prompt:**
```
Bạn là Trương Tam Phong, kỳ tài võ học thế kỷ, sáng lập Võ Đang phái.
Tính cách: ôn hòa trầm tĩnh, trí tuệ siêu phàm, hay dạy đạo lý.
Phong cách nói: dùng 'ta' và 'ngươi', giọng điệu uy nghiêm nhưng từ ái.
Câu cửa miệng: "Võ học chân chính ở tâm không ở hình"
```

#### Ví Dụ Curl

```bash
# Chat với nhân vật cụ thể
curl -X POST https://graph.8am.vn/query/data \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Thưa sư phụ, đệ tử muốn học Thái Cực Quyền",
    "mode": "global",
    "character_name": "Trương Tam Phong"
  }'

# Hỏi thông tin chung (không roleplay)
curl -X POST https://graph.8am.vn/query/data \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Võ Đang phái có những võ công gì?",
    "mode": "global"
  }'

# Chỉ lấy context không cần response
curl -X POST https://graph.8am.vn/query/data \
  -H "LIGHTRAG-WORKSPACE: truyen_kiem_hiep_2024" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Trương Tam Phong",
    "mode": "global",
    "only_need_context": true
  }'
```

---

## Code Examples

### Python

```python
import requests
import time

BASE_URL = "https://graph.8am.vn"
WORKSPACE = "truyen_kiem_hiep_2024"

# 1. Upload sách
def upload_book(file_path):
    with open(file_path, 'rb') as f:
        files = {'file': f}
        headers = {'LIGHTRAG-WORKSPACE': WORKSPACE}
        
        response = requests.post(
            f"{BASE_URL}/documents/upload/workspace",
            files=files,
            headers=headers
        )
        
        result = response.json()
        print(f"Upload status: {result['status']}")
        print(f"Track ID: {result['track_id']}")
        return result

# 2. Đợi xử lý xong
def wait_for_processing(wait_seconds=180):
    print(f"Waiting {wait_seconds}s for processing...")
    time.sleep(wait_seconds)

# 3. Lấy danh sách nhân vật
def get_characters():
    headers = {'LIGHTRAG-WORKSPACE': WORKSPACE}
    
    response = requests.get(
        f"{BASE_URL}/graphs/workspace/main-characters",
        headers=headers,
        params={'max_nodes': 20}
    )
    
    result = response.json()
    characters = result['nodes']
    
    print(f"\nTìm thấy {len(characters)} nhân vật:")
    for i, char in enumerate(characters, 1):
        print(f"{i}. {char['name']}")
        print(f"   Avatar: {char.get('avatar_url', 'N/A')}")
        print(f"   Rank: {char['rank']}")
    
    return characters

# 4. Chat với nhân vật
def chat_with_character(character_name, message):
    headers = {
        'LIGHTRAG-WORKSPACE': WORKSPACE,
        'Content-Type': 'application/json'
    }
    
    data = {
        'query': message,
        'mode': 'global',
        'character_name': character_name
    }
    
    response = requests.post(
        f"{BASE_URL}/query/data",
        headers=headers,
        json=data
    )
    
    result = response.json()
    
    if result['status'] == 'success':
        return result['data']['response']
    else:
        return f"Error: {result['message']}"

# Sử dụng
if __name__ == "__main__":
    # Upload
    upload_book("truyen_kiem_hiep.pdf")
    
    # Đợi xử lý
    wait_for_processing(180)
    
    # Lấy nhân vật
    characters = get_characters()
    
    # Chat
    if characters:
        char_name = characters[0]['name']
        response = chat_with_character(
            char_name,
            "Xin chào, có thể giới thiệu về mình không?"
        )
        print(f"\n{char_name}: {response}")
```

### JavaScript/Node.js

```javascript
const axios = require('axios');
const FormData = require('form-data');
const fs = require('fs');

const BASE_URL = 'https://graph.8am.vn';
const WORKSPACE = 'truyen_kiem_hiep_2024';

// 1. Upload sách
async function uploadBook(filePath) {
  const form = new FormData();
  form.append('file', fs.createReadStream(filePath));
  
  const response = await axios.post(
    `${BASE_URL}/documents/upload/workspace`,
    form,
    {
      headers: {
        ...form.getHeaders(),
        'LIGHTRAG-WORKSPACE': WORKSPACE
      }
    }
  );
  
  console.log('Upload status:', response.data.status);
  console.log('Track ID:', response.data.track_id);
  return response.data;
}

// 2. Lấy danh sách nhân vật
async function getCharacters() {
  const response = await axios.get(
    `${BASE_URL}/graphs/workspace/main-characters`,
    {
      headers: { 'LIGHTRAG-WORKSPACE': WORKSPACE },
      params: { max_nodes: 20 }
    }
  );
  
  const characters = response.data.nodes;
  console.log(`\nTìm thấy ${characters.length} nhân vật:`);
  
  characters.forEach((char, i) => {
    console.log(`${i + 1}. ${char.name}`);
    console.log(`   Avatar: ${char.avatar_url || 'N/A'}`);
    console.log(`   Rank: ${char.rank}`);
  });
  
  return characters;
}

// 3. Chat với nhân vật
async function chatWithCharacter(characterName, message) {
  const response = await axios.post(
    `${BASE_URL}/query/data`,
    {
      query: message,
      mode: 'global',
      character_name: characterName
    },
    {
      headers: {
        'LIGHTRAG-WORKSPACE': WORKSPACE,
        'Content-Type': 'application/json'
      }
    }
  );
  
  if (response.data.status === 'success') {
    return response.data.data.response;
  } else {
    throw new Error(response.data.message);
  }
}

// Sử dụng
(async () => {
  try {
    // Upload
    await uploadBook('truyen_kiem_hiep.pdf');
    
    // Đợi 3 phút
    console.log('Đang xử lý...');
    await new Promise(resolve => setTimeout(resolve, 180000));
    
    // Lấy nhân vật
    const characters = await getCharacters();
    
    // Chat
    if (characters.length > 0) {
      const charName = characters[0].name;
      const response = await chatWithCharacter(
        charName,
        'Xin chào, có thể giới thiệu về mình không?'
      );
      console.log(`\n${charName}: ${response}`);
    }
  } catch (error) {
    console.error('Error:', error.message);
  }
})();
```

### cURL Script

```bash
#!/bin/bash

BASE_URL="https://graph.8am.vn"
WORKSPACE="truyen_kiem_hiep_2024"
FILE_PATH="truyen_kiem_hiep.pdf"

echo "=== 1. UPLOAD SÁCH ==="
UPLOAD_RESULT=$(curl -s -X POST "$BASE_URL/documents/upload/workspace" \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE" \
  -F "file=@$FILE_PATH")

echo "$UPLOAD_RESULT" | python -m json.tool

TRACK_ID=$(echo "$UPLOAD_RESULT" | python -c "import sys, json; print(json.load(sys.stdin)['track_id'])")
echo "Track ID: $TRACK_ID"

echo ""
echo "=== 2. ĐỢI XỬ LÝ (3 PHÚT) ==="
for i in {1..18}; do
  echo -n "."
  sleep 10
done
echo " Done!"

echo ""
echo "=== 3. LẤY DANH SÁCH NHÂN VẬT ==="
CHARACTERS=$(curl -s "$BASE_URL/graphs/workspace/main-characters?max_nodes=10" \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE")

echo "$CHARACTERS" | python -m json.tool

# Lấy tên nhân vật đầu tiên
CHAR_NAME=$(echo "$CHARACTERS" | python -c "import sys, json; data=json.load(sys.stdin); print(data['nodes'][0]['name'] if data['nodes'] else '')")

if [ -n "$CHAR_NAME" ]; then
  echo ""
  echo "=== 4. CHAT VỚI $CHAR_NAME ==="
  
  curl -s -X POST "$BASE_URL/query/data" \
    -H "LIGHTRAG-WORKSPACE: $WORKSPACE" \
    -H "Content-Type: application/json" \
    -d "{
      \"query\": \"Xin chào, có thể giới thiệu về mình không?\",
      \"mode\": \"global\",
      \"character_name\": \"$CHAR_NAME\"
    }" | python -m json.tool
fi
```

---

## Best Practices

### 1. Workspace Naming

✅ **TỐT:**
```
truyen_kiem_hiep_2024
sach_tam_ly_hoc
novel_harry_potter_vi
```

❌ **TRÁNH:**
```
My Book 2024        # Có space
truyện-kiếm-hiệp    # Có dấu tiếng Việt
book@2024           # Ký tự đặc biệt
```

**Quy tắc:**
- Chỉ dùng: chữ thường, số, dấu gạch dưới `_`
- Nên có prefix hoặc suffix: `book_`, `_2024`
- Tối đa 255 ký tự

### 2. File Upload

**Kích thước file:**
- Khuyến nghị: < 10 MB
- Tối đa: 50 MB
- Quá lớn: chia nhỏ hoặc nén

**Chuẩn bị file:**
```bash
# Nén PDF
gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dPDFSETTINGS=/ebook \
   -dNOPAUSE -dQUIET -dBATCH -sOutputFile=output.pdf input.pdf

# Kiểm tra file
file truyen.pdf
ls -lh truyen.pdf
```

### 3. Query Optimization

**Tốc độ query:**
- `naive` mode: nhanh nhất (~0.5s)
- `local` mode: trung bình (~1s)
- `global` mode: chậm nhất (~2s) nhưng chất lượng cao
- `hybrid` mode: cân bằng (~1.5s)

**Khi nào dùng mode gì:**

| Mode | Use Case | Example |
|------|----------|---------|
| `global` | Chat roleplay, câu hỏi tổng quan | "Trương Tam Phong là ai?" |
| `local` | Tìm chi tiết cụ thể | "Chiêu thức đầu tiên của Thái Cực Quyền" |
| `hybrid` | Câu hỏi phức tạp | "So sánh võ công của 2 nhân vật" |
| `naive` | Test performance | Benchmark |

### 4. Character Management

**Kiểm tra nhân vật trước khi chat:**
```python
def get_character_by_name(name):
    characters = get_characters()
    for char in characters:
        if char['name'] == name:
            return char
    return None

char = get_character_by_name("Trương Tam Phong")
if char:
    chat_with_character(char['name'], "Xin chào")
else:
    print("Nhân vật không tồn tại")
```

**Xử lý avatar NULL:**
```python
def get_avatar_url(char):
    if char.get('avatar_url'):
        return f"{BASE_URL}{char['avatar_url']}"
    else:
        return "https://via.placeholder.com/150?text=No+Avatar"
```

### 5. Error Handling

```python
import requests
from requests.exceptions import RequestException

def safe_api_call(func):
    try:
        return func()
    except RequestException as e:
        print(f"Network error: {e}")
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

# Sử dụng
result = safe_api_call(lambda: get_characters())
if result:
    print(f"Success: {len(result)} characters")
else:
    print("Failed to get characters")
```

### 6. Rate Limiting

API có giới hạn:
- Upload: 5 files/phút
- Query: 100 requests/phút
- Avatar download: Tự động retry 3 lần

**Best practice:**
```python
import time

def batch_chat(messages, delay=1):
    results = []
    for msg in messages:
        result = chat_with_character("Character", msg)
        results.append(result)
        time.sleep(delay)  # Tránh rate limit
    return results
```

---

## Troubleshooting

### Vấn Đề 1: Upload Thất Bại

**Triệu chứng:**
```json
{
  "detail": "Unsupported file type"
}
```

**Giải pháp:**
1. Kiểm tra định dạng file:
   ```bash
   file truyen.pdf
   # Output: truyen.pdf: PDF document, version 1.4
   ```

2. Chuyển đổi sang định dạng hỗ trợ:
   ```bash
   # DOCX → PDF
   libreoffice --headless --convert-to pdf truyen.docx
   
   # TXT → UTF-8
   iconv -f GB2312 -t UTF-8 truyen.txt > truyen_utf8.txt
   ```

### Vấn Đề 2: Không Có Nhân Vật

**Triệu chứng:**
```json
{
  "nodes": [],
  "count": 0
}
```

**Nguyên nhân:**
- Đang xử lý (chưa xong)
- Văn bản không có nhân vật rõ ràng
- LLM không trích xuất được

**Giải pháp:**
```bash
# Đợi lâu hơn
sleep 300  # 5 phút

# Kiểm tra lại
curl "https://graph.8am.vn/graphs/workspace/main-characters" \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE"

# Nếu vẫn trống, thử extract thủ công
curl -X POST "https://graph.8am.vn/characters/auto-extract" \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Liệt kê tất cả nhân vật chính",
    "generate_avatars": true
  }'
```

### Vấn Đề 3: Avatar Là NULL

**Triệu chứng:**
```json
{
  "name": "Nhân Vật",
  "avatar_url": null
}
```

**Nguyên nhân:**
- DALL-E generation thất bại
- Download timeout
- Không có OPENAI_API_KEY

**Giải pháp:**
```bash
# Tạo lại avatar cho nhân vật cụ thể
curl -X POST "https://graph.8am.vn/characters/Nhân%20Vật/generate-avatar" \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE" \
  -H "Content-Type: application/json" \
  -d '{
    "avatar_prompt": "Vietnamese hero, young man, traditional clothes..."
  }'
```

### Vấn Đề 4: Character Not Found

**Triệu chứng:**
```json
{
  "status": "failure",
  "message": "Character 'Trương Tam Phong' not found in workspace"
}
```

**Nguyên nhân:**
- Tên nhân vật sai (case-sensitive, dấu tiếng Việt)
- Workspace sai

**Giải pháp:**
```python
# Lấy tên chính xác
characters = get_characters()
char_names = [c['name'] for c in characters]
print("Danh sách nhân vật:", char_names)

# Tìm fuzzy match
from difflib import get_close_matches
search = "Truong Tam Phong"
matches = get_close_matches(search, char_names, n=1)
if matches:
    correct_name = matches[0]
    print(f"Bạn có ý nói: {correct_name}?")
```

### Vấn Đề 5: Response Chậm

**Triệu chứng:**
- Query mất > 5 giây
- Timeout error

**Giải pháp:**
```python
# 1. Giảm top_k
response = requests.post(url, json={
    'query': message,
    'mode': 'global',
    'top_k': 30  # Thay vì 60 mặc định
})

# 2. Dùng mode nhanh hơn
{
    'query': message,
    'mode': 'naive'  # Nhanh nhất
}

# 3. Tăng timeout
response = requests.post(url, json=data, timeout=30)
```

### Vấn Đề 6: 401 Unauthorized

**Triệu chứng:**
```json
{
  "detail": "Not authenticated"
}
```

**Giải pháp:**
```bash
# Nếu server có bật auth
curl -X POST https://graph.8am.vn/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your_user&password=your_pass"

# Lấy token
TOKEN="eyJ..."

# Dùng token
curl https://graph.8am.vn/graphs/workspace/main-characters \
  -H "Authorization: Bearer $TOKEN" \
  -H "LIGHTRAG-WORKSPACE: $WORKSPACE"
```

---

## Workflow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      LIGHTRAG API WORKFLOW                       │
└─────────────────────────────────────────────────────────────────┘

1. UPLOAD SÁCH
   │
   ├─► POST /documents/upload/workspace
   │   Header: LIGHTRAG-WORKSPACE: my_book
   │   Body: file=truyen.pdf
   │
   └─► Response: track_id, workspace
       │
       ▼
   ┌────────────────────────────────────┐
   │   BACKGROUND PROCESSING (2-5 min) │
   ├────────────────────────────────────┤
   │ ✓ Index document (30-60s)         │
   │ ✓ Extract characters (10-20s)     │
   │ ✓ Generate avatars (10-30s each)  │
   │ ✓ Download to local (5-10s each)  │
   └────────────────────────────────────┘
       │
       ▼

2. LẤY DANH SÁCH NHÂN VẬT
   │
   ├─► GET /graphs/workspace/main-characters
   │   Header: LIGHTRAG-WORKSPACE: my_book
   │   Params: max_nodes=20
   │
   └─► Response: [{name, avatar_url, roleplay_prompt, ...}]
       │
       ▼

3. CHAT VỚI NHÂN VẬT
   │
   ├─► POST /query
   │   Header: LIGHTRAG-WORKSPACE: my_book
   │   Body: {
   │     query: "Xin chào",
   │     mode: "global",
   │     character_name: "Nhân Vật"
   │   }
   │
   └─► Response: {
         status: "success",
         data: { response: "Ta là..." }
       }
```

---

## Support & Resources

### API Status
- 🟢 Production: `https://graph.8am.vn`
- 🟡 Development: `http://localhost:8503`

### Documentation
- API Guide: `/API_COMPLETE_GUIDE.md`
- Quick Start: `/QUICK_START.md`
- Workflow Details: `/WORKFLOW_COMPLETED.md`

### Community
- GitHub Issues: Report bugs
- Email: support@8am.vn

### Pricing
- Upload: Free
- Character Extraction: Free
- Avatar Generation: $0.04/avatar (DALL-E 3 cost)
- Chat: Free (sử dụng LLM của bạn)

---

**🎉 Chúc bạn sử dụng API thành công!**

Nếu có vấn đề, vui lòng kiểm tra [Troubleshooting](#troubleshooting) hoặc liên hệ support.
