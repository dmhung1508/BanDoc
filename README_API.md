# 📚 LightRAG API Documentation

Tài liệu hướng dẫn sử dụng LightRAG API đầy đủ cho việc upload sách, trích xuất nhân vật, và chat roleplay.

---

## 🎯 Chọn Tài Liệu Phù Hợp

### 🚀 [Quick Reference](./API_QUICK_REFERENCE.md) - **BẮT ĐẦU ĐÂY!**
> Tham khảo nhanh cho người mới bắt đầu

**Nội dung:**
- ✅ 3 bước cơ bản: Upload → Get Characters → Chat
- ✅ Code examples ngắn gọn (Python, JavaScript)
- ✅ Tips & troubleshooting cơ bản

**Thời gian đọc:** ~5 phút

---

### 📘 [Complete API Guide](./API_COMPLETE_GUIDE.md) - Chi Tiết Đầy Đủ
> Hướng dẫn toàn diện cho developers

**Nội dung:**
- ✅ API `/query/data` - Non-streaming chat
- ✅ Tất cả endpoints với parameters chi tiết
- ✅ Code examples (Python, JavaScript, Bash)
- ✅ Best practices
- ✅ Troubleshooting (6 vấn đề thường gặp)
- ✅ Workflow diagrams

**Thời gian đọc:** ~20 phút

**Khi nào dùng:**
- Backend API integration
- Cần hiểu sâu về các parameters
- Build automation scripts

---

### 🎙️ [Streaming Chat Guide](./API_STREAMING_CHAT.md) - Real-time Chat
> Hướng dẫn build chat UI với typing effect

**Nội dung:**
- ✅ API `/query/stream` - Streaming response
- ✅ So sánh streaming vs non-streaming
- ✅ Tất cả parameters nâng cao
- ✅ Code examples cho chat UI (React, Vue, vanilla JS)
- ✅ Conversation history management
- ✅ Full chat flow example

**Thời gian đọc:** ~15 phút

**Khi nào dùng:**
- Build chatbot UI
- Cần real-time typing effect
- Chat với lịch sử (conversation history)

---

## 🗂️ Quick Navigation

### Upload & Auto-Extract
```bash
# Upload sách → Tự động trích xuất nhân vật & tạo avatar
curl -X POST https://graph.8am.vn/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: my_book" \
  -F "file=@book.pdf"
```
📖 Chi tiết: [Complete Guide - Upload Section](./API_COMPLETE_GUIDE.md#1-upload-sách--tự-động-tạo-workspace)

### Get Characters
```bash
# Lấy danh sách nhân vật với avatar
curl https://graph.8am.vn/graphs/workspace/main-characters \
  -H "LIGHTRAG-WORKSPACE: my_book"
```
📖 Chi tiết: [Complete Guide - Characters Section](./API_COMPLETE_GUIDE.md#2-lấy-danh-sách-nhân-vật)

### Chat (Non-streaming)
```bash
# Chat đơn giản, response 1 lần
curl -X POST https://graph.8am.vn/query/data \
  -H "LIGHTRAG-WORKSPACE: my_book" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Xin chào",
    "mode": "global",
    "character_name": "Character Name"
  }'
```
📖 Chi tiết: [Complete Guide - Chat Section](./API_COMPLETE_GUIDE.md#3-chat-với-nhân-vật)

### Chat (Streaming)
```bash
# Chat real-time, typing effect
curl -X POST https://graph.8am.vn/query/stream \
  -H "LIGHTRAG-WORKSPACE: my_book" \
  -H "Content-Type: application/json" \
  -H "Accept: application/x-ndjson" \
  -d '{
    "query": "Xin chào",
    "mode": "global",
    "user_prompt": "Bạn là nhân vật X...",
    "stream": true
  }'
```
📖 Chi tiết: [Streaming Guide](./API_STREAMING_CHAT.md)

---

## 🔗 API Endpoints Overview

| Endpoint | Method | Mục Đích | Docs |
|----------|--------|----------|------|
| `/documents/upload/workspace` | POST | Upload sách & tự động extract | [Complete Guide](./API_COMPLETE_GUIDE.md#1-upload-sách--tự-động-tạo-workspace) |
| `/graphs/workspace/main-characters` | GET | Lấy danh sách nhân vật | [Complete Guide](./API_COMPLETE_GUIDE.md#2-lấy-danh-sách-nhân-vật) |
| `/query/data` | POST | Chat non-streaming | [Complete Guide](./API_COMPLETE_GUIDE.md#3-chat-với-nhân-vật) |
| `/query/stream` | POST | Chat streaming | [Streaming Guide](./API_STREAMING_CHAT.md) |
| `/avatars/{workspace}/{name}.png` | GET | Lấy avatar image | [Complete Guide](./API_COMPLETE_GUIDE.md#avatar-url-format) |

---

## 💡 Which API Should I Use?

### Use `/query/data` when:
- ✅ Building backend API integration
- ✅ Batch processing
- ✅ Don't need real-time response
- ✅ Simpler implementation

### Use `/query/stream` when:
- ✅ Building chat UI
- ✅ Need typing effect
- ✅ Want conversation history
- ✅ Need advanced features (rerank, token control)

---

## 📊 Feature Comparison

| Feature | `/query/data` | `/query/stream` |
|---------|---------------|-----------------|
| **Response Format** | JSON (complete) | NDJSON (chunks) |
| **Real-time** | ❌ | ✅ |
| **Typing Effect** | ❌ | ✅ |
| **Roleplay** | `character_name` | `user_prompt` |
| **Conversation History** | ❌ | ✅ |
| **Reranking** | ❌ | ✅ |
| **Token Control** | ❌ | ✅ |
| **Response Type Control** | ❌ | ✅ |
| **Complexity** | Simple | Advanced |

---

## 🎓 Learning Path

### 1. Beginner (15 phút)
1. Đọc [Quick Reference](./API_QUICK_REFERENCE.md)
2. Test với curl hoặc Postman
3. Upload 1 file test

### 2. Intermediate (1 giờ)
1. Đọc [Complete Guide](./API_COMPLETE_GUIDE.md)
2. Implement Python/JS client
3. Test với workspace thật

### 3. Advanced (2 giờ)
1. Đọc [Streaming Guide](./API_STREAMING_CHAT.md)
2. Build chat UI với React/Vue
3. Implement conversation history

---

## 🛠️ Additional Resources

### Technical Documentation
- [Workflow Details](./WORKFLOW_COMPLETED.md) - Chi tiết kỹ thuật về automated workflow
- [Quick Start for Developers](./QUICK_START.md) - Hướng dẫn setup cho developers

### Test Files
- [Test Script](./test_workflow.py) - Python test script
- [Test Document](./test_auto_workflow.md) - Sample document

---

## 🌐 API Information

**Production URL:** `https://graph.8am.vn`

**Server Status:**
- Health: `GET /health`
- API Docs: `GET /docs`
- ReDoc: `GET /redoc`

**Authentication:**
- Guest mode: Tự động (không cần token)
- Secure mode: Bearer token từ `/login`

---

## 🤝 Support

### Issues & Questions
- GitHub Issues: Report bugs
- Email: support@8am.vn

### Rate Limits
- Upload: 5 files/minute
- Query: 100 requests/minute
- Avatars: Auto-retry 3 times

### Pricing
- Upload: Free
- Character Extraction: Free
- Avatar Generation: $0.04/avatar (DALL-E 3)
- Chat: Free (uses your LLM)

---

## 📝 Quick Examples

### Python
```python
import requests

# Upload
with open("book.pdf", "rb") as f:
    requests.post(
        "https://graph.8am.vn/documents/upload/workspace",
        files={"file": f},
        headers={"LIGHTRAG-WORKSPACE": "my_book"}
    )

# Get characters
response = requests.get(
    "https://graph.8am.vn/graphs/workspace/main-characters",
    headers={"LIGHTRAG-WORKSPACE": "my_book"}
)
characters = response.json()["nodes"]

# Chat
response = requests.post(
    "https://graph.8am.vn/query/data",
    headers={
        "LIGHTRAG-WORKSPACE": "my_book",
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
// Upload
const formData = new FormData();
formData.append('file', fileInput.files[0]);

await fetch('https://graph.8am.vn/documents/upload/workspace', {
  method: 'POST',
  headers: { 'LIGHTRAG-WORKSPACE': 'my_book' },
  body: formData
});

// Get characters
const chars = await fetch(
  'https://graph.8am.vn/graphs/workspace/main-characters',
  { headers: { 'LIGHTRAG-WORKSPACE': 'my_book' } }
).then(r => r.json());

// Chat
const result = await fetch('https://graph.8am.vn/query/data', {
  method: 'POST',
  headers: {
    'LIGHTRAG-WORKSPACE': 'my_book',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    query: 'Xin chào',
    mode: 'global',
    character_name: chars.nodes[0].name
  })
}).then(r => r.json());

console.log(result.data.response);
```

---

## 🎉 Ready to Start?

1. **Mới bắt đầu?** → [Quick Reference](./API_QUICK_REFERENCE.md)
2. **Cần chi tiết?** → [Complete Guide](./API_COMPLETE_GUIDE.md)
3. **Build chat UI?** → [Streaming Guide](./API_STREAMING_CHAT.md)

**Happy coding! 🚀**
