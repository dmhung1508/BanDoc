# 🚀 LightRAG API - Quick Reference

> Hướng dẫn nhanh sử dụng API: Upload sách → Lấy nhân vật → Chat roleplay

**Base URL:** `https://graph.8am.vn`

---

## 📖 3 Bước Cơ Bản

### 1️⃣ Upload Sách (Tự động tạo workspace & trích xuất nhân vật)

```bash
curl -X POST https://graph.8am.vn/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: my_book_2024" \
  -F "file=@sach.pdf"
```

**→ Đợi 2-3 phút cho hệ thống xử lý**

### 2️⃣ Lấy Danh Sách Nhân Vật

```bash
curl https://graph.8am.vn/graphs/workspace/main-characters \
  -H "LIGHTRAG-WORKSPACE: my_book_2024"
```

**Response:**
```json
{
  "nodes": [
    {
      "name": "Nhân Vật A",
      "avatar_url": "/avatars/my_book_2024/Nhân_Vật_A.png",
      "roleplay_prompt": "Bạn là Nhân Vật A...",
      "description": "..."
    }
  ]
}
```

### 3️⃣ Chat Với Nhân Vật

```bash
curl -X POST https://graph.8am.vn/query/data \
  -H "LIGHTRAG-WORKSPACE: my_book_2024" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Xin chào, giới thiệu về mình đi",
    "mode": "global",
    "character_name": "Nhân Vật A"
  }'
```

---

## 🔥 Code Examples

### Python

```python
import requests

BASE_URL = "https://graph.8am.vn"
WORKSPACE = "my_book_2024"

# Upload
with open("sach.pdf", "rb") as f:
    requests.post(
        f"{BASE_URL}/documents/upload/workspace",
        files={"file": f},
        headers={"LIGHTRAG-WORKSPACE": WORKSPACE}
    )

# Lấy nhân vật
response = requests.get(
    f"{BASE_URL}/graphs/workspace/main-characters",
    headers={"LIGHTRAG-WORKSPACE": WORKSPACE}
)
characters = response.json()["nodes"]

# Chat
response = requests.post(
    f"{BASE_URL}/query/data",
    headers={
        "LIGHTRAG-WORKSPACE": WORKSPACE,
        "Content-Type": "application/json"
    },
    json={
        "query": "Xin chào",
        "mode": "global",
        "character_name": characters[0]["name"]
    }
)
print(response.json()["data"]["response"])
```

### JavaScript

```javascript
const BASE_URL = 'https://graph.8am.vn';
const WORKSPACE = 'my_book_2024';

// Upload
const formData = new FormData();
formData.append('file', fileInput.files[0]);

await fetch(`${BASE_URL}/documents/upload/workspace`, {
  method: 'POST',
  headers: { 'LIGHTRAG-WORKSPACE': WORKSPACE },
  body: formData
});

// Lấy nhân vật
const charResponse = await fetch(
  `${BASE_URL}/graphs/workspace/main-characters`,
  { headers: { 'LIGHTRAG-WORKSPACE': WORKSPACE } }
);
const { nodes } = await charResponse.json();

// Chat
const chatResponse = await fetch(`${BASE_URL}/query/data`, {
  method: 'POST',
  headers: {
    'LIGHTRAG-WORKSPACE': WORKSPACE,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    query: 'Xin chào',
    mode: 'global',
    character_name: nodes[0].name
  })
});
const { data } = await chatResponse.json();
console.log(data.response);
```

---

## 📝 API Endpoints

### Upload Document
```
POST /documents/upload/workspace
Header: LIGHTRAG-WORKSPACE: {workspace_name}
Body: multipart/form-data (file)
```

### Get Characters
```
GET /graphs/workspace/main-characters?max_nodes=20
Header: LIGHTRAG-WORKSPACE: {workspace_name}
```

### Chat with Character
```
POST /query
Header: LIGHTRAG-WORKSPACE: {workspace_name}
Header: Content-Type: application/json
Body: {
  "query": "Your message",
  "mode": "global",
  "character_name": "Character Name"
}
```

### Get Avatar Image
```
GET /avatars/{workspace}/{character_name}.png
(No authentication needed)
```

---

## 💡 Tips

**Workspace naming:**
- ✅ Good: `book_2024`, `truyen_kiem_hiep`, `novel_harry_potter`
- ❌ Avoid: `My Book`, `truyện-hay`, `book@2024`

**File formats:**
- PDF, TXT, DOCX, MD, EPUB
- Max size: 50 MB

**Query modes:**
- `global` - Best for chat (recommended)
- `local` - Detailed info
- `hybrid` - Balanced
- `naive` - Fastest

**Avatar URLs:**
- Permanent local paths (never expire!)
- Format: `/avatars/{workspace}/{name}.png`
- Full URL: `https://graph.8am.vn/avatars/...`

---

## 🔧 Troubleshooting

**No characters found?**
→ Wait 3-5 minutes after upload

**Character not found?**
→ Check exact name (case-sensitive)

**Avatar is null?**
→ DALL-E generation may have failed (retry manually)

**Upload failed?**
→ Check file format and size

---

## 📚 Full Documentation

Xem hướng dẫn đầy đủ: [API_COMPLETE_GUIDE.md](./API_COMPLETE_GUIDE.md)

Bao gồm:
- Code examples (Python, JavaScript, Bash)
- Error handling
- Best practices
- Advanced features
- Troubleshooting guide

---

## 🎯 Workflow

```
Upload → Wait 2-3 min → Get Characters → Chat
  ↓           ↓              ↓             ↓
 PDF      Processing    JSON Array    Roleplay
          - Index         with          Response
          - Extract      avatars
          - Generate
          - Download
```

---

**Made with ❤️ by LightRAG Team**

Base URL: `https://graph.8am.vn` | Docs: `/docs` | Status: `/health`
