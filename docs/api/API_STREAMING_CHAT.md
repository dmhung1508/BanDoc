# 🎙️ LightRAG Streaming Chat API - Hướng Dẫn Chi Tiết

## Tổng Quan

API `/query/stream` cho phép chat real-time với streaming response, phù hợp cho chatbot UI với hiệu ứng typing.

**Base URL:** `https://graph.8am.vn`

**Endpoint:** `POST /query/stream`

---

## So Sánh: `/query/data` vs `/query/stream`

| Feature | `/query/data` | `/query/stream` |
|---------|---------------|-----------------|
| **Response Format** | JSON (single response) | NDJSON (streaming chunks) |
| **Real-time** | ❌ Đợi hết mới trả | ✅ Hiển thị từng chunk |
| **UI Experience** | Loading spinner | Typing effect |
| **Character Roleplay** | ✅ Có `character_name` | ✅ Có `user_prompt` |
| **Use Case** | API integration | Chat UI |
| **Best For** | Backend services | Frontend chatbots |

---

## Endpoint Details

### `/query/stream` - Streaming Chat API

**Method:** `POST`

**Headers:**
```
Content-Type: application/json
Accept: application/x-ndjson
LIGHTRAG-WORKSPACE: {workspace_name}
Authorization: Bearer {token}    # Nếu bật auth
```

**Body Parameters:**

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `query` | string | ✅ | - | Câu hỏi của user |
| `mode` | string | ❌ | "mix" | Query mode: "global", "local", "hybrid", "naive", "mix" |
| `user_prompt` | string | ❌ | null | **System prompt cho roleplay** (thay thế `character_name`) |
| `stream` | boolean | ❌ | true | Bật streaming |
| `top_k` | integer | ❌ | 60 | Số lượng entities/relations tối đa |
| `chunk_top_k` | integer | ❌ | 20 | Số lượng text chunks |
| `max_entity_tokens` | integer | ❌ | 6000 | Max tokens cho entities |
| `max_relation_tokens` | integer | ❌ | 8000 | Max tokens cho relations |
| `max_total_tokens` | integer | ❌ | 30000 | Max tokens tổng |
| `response_type` | string | ❌ | null | Format response: "Multiple Paragraphs", "Single Paragraph", "Bullet Points" |
| `enable_rerank` | boolean | ❌ | false | Bật reranking cho kết quả tốt hơn |
| `include_references` | boolean | ❌ | true | Trả về references (sources) |
| `include_chunk_content` | boolean | ❌ | false | Include nội dung chunks trong references |
| `conversation_history` | array | ❌ | [] | Lịch sử chat để duy trì context |
| `history_turns` | integer | ❌ | 0 | Số lượt chat lịch sử sử dụng |
| `only_need_context` | boolean | ❌ | false | Chỉ lấy context không generate |
| `only_need_prompt` | boolean | ❌ | false | Chỉ lấy prompt không generate |

---

## Cách Dùng `user_prompt` Cho Roleplay

### Thay Vì `character_name` (API `/query/data`)

**Cũ:**
```json
{
  "query": "Xin chào",
  "mode": "global",
  "character_name": "Trương Tam Phong"
}
```

**Mới (Streaming):**
```json
{
  "query": "Xin chào",
  "mode": "global",
  "user_prompt": "Bạn là Trương Tam Phong, kỳ tài võ học, sáng lập Võ Đang phái. Tính cách: ôn hòa trầm tĩnh, dùng 'ta' và 'ngươi', hay dạy đạo lý võ học..."
}
```

### Lấy `user_prompt` Từ Characters API

```python
import requests

# 1. Lấy danh sách nhân vật
characters = requests.get(
    "https://graph.8am.vn/graphs/workspace/main-characters",
    headers={"LIGHTRAG-WORKSPACE": "my_workspace"}
).json()["nodes"]

# 2. Tìm nhân vật cần chat
character = next(c for c in characters if c["name"] == "Trương Tam Phong")

# 3. Lấy roleplay_prompt làm user_prompt
user_prompt = character["roleplay_prompt"]

# 4. Stream chat
response = requests.post(
    "https://graph.8am.vn/query/stream",
    headers={
        "LIGHTRAG-WORKSPACE": "my_workspace",
        "Content-Type": "application/json",
        "Accept": "application/x-ndjson"
    },
    json={
        "query": "Xin chào sư phụ",
        "mode": "global",
        "user_prompt": user_prompt,
        "stream": true
    },
    stream=True
)
```

---

## Response Format (NDJSON)

Streaming response trả về **Newline Delimited JSON (NDJSON)**:

```json
{"references": [...]}
{"response": "Ta "}
{"response": "thấy "}
{"response": "ngươi "}
{"response": "tư chất "}
{"response": "không tệ..."}
```

**Cấu trúc:**
1. **Dòng đầu:** References (nếu `include_references: true`)
2. **Các dòng sau:** Từng chunk response

---

## Code Examples

### Python - Streaming Chat

```python
import requests
import json

def stream_chat(workspace, query, user_prompt=None):
    """Stream chat với optional roleplay."""
    
    url = "https://graph.8am.vn/query/stream"
    headers = {
        "LIGHTRAG-WORKSPACE": workspace,
        "Content-Type": "application/json",
        "Accept": "application/x-ndjson"
    }
    
    payload = {
        "query": query,
        "mode": "global",
        "stream": True,
        "enable_rerank": True,
        "include_references": True,
        "top_k": 40,
        "chunk_top_k": 20,
        "max_entity_tokens": 6000,
        "max_relation_tokens": 8000,
        "max_total_tokens": 30000,
        "response_type": "Multiple Paragraphs",
        "conversation_history": []
    }
    
    # Thêm roleplay prompt nếu có
    if user_prompt:
        payload["user_prompt"] = user_prompt
    
    # Stream request
    response = requests.post(url, headers=headers, json=payload, stream=True)
    
    references = None
    full_response = ""
    
    # Đọc từng dòng
    for line in response.iter_lines():
        if line:
            data = json.loads(line)
            
            # Dòng đầu: references
            if "references" in data:
                references = data["references"]
                print(f"\n[Found {len(references)} references]\n")
            
            # Các dòng sau: response chunks
            if "response" in data:
                chunk = data["response"]
                print(chunk, end="", flush=True)
                full_response += chunk
    
    print("\n")  # Newline cuối
    return {
        "response": full_response,
        "references": references
    }

# Sử dụng
if __name__ == "__main__":
    # Chat thường
    stream_chat("my_workspace", "Võ Đang phái có những võ công gì?")
    
    # Chat roleplay
    roleplay_prompt = """
    Bạn là Trương Tam Phong, kỳ tài võ học thế kỷ, sáng lập Võ Đang phái.
    Tính cách: ôn hòa trầm tĩnh, trí tuệ siêu phàm.
    Phong cách: xưng 'ta', gọi 'ngươi', giọng điệu từ ái nhưng uy nghiêm.
    """
    
    stream_chat(
        "my_workspace",
        "Thưa sư phụ, đệ tử muốn học Thái Cực Quyền",
        user_prompt=roleplay_prompt
    )
```

### JavaScript - Streaming Chat với Fetch

```javascript
async function streamChat(workspace, query, userPrompt = null) {
  const response = await fetch('https://graph.8am.vn/query/stream', {
    method: 'POST',
    headers: {
      'LIGHTRAG-WORKSPACE': workspace,
      'Content-Type': 'application/json',
      'Accept': 'application/x-ndjson'
    },
    body: JSON.stringify({
      query: query,
      mode: 'global',
      stream: true,
      enable_rerank: true,
      include_references: true,
      user_prompt: userPrompt,
      top_k: 40,
      chunk_top_k: 20,
      max_entity_tokens: 6000,
      max_relation_tokens: 8000,
      max_total_tokens: 30000,
      response_type: 'Multiple Paragraphs',
      conversation_history: []
    })
  });

  const reader = response.body
    .pipeThrough(new TextDecoderStream())
    .getReader();

  let references = null;
  let fullResponse = '';

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;

    // Split bởi newline
    const lines = value.split('\n').filter(line => line.trim());
    
    for (const line of lines) {
      const data = JSON.parse(line);
      
      // References
      if (data.references) {
        references = data.references;
        console.log(`[Found ${references.length} references]`);
      }
      
      // Response chunks
      if (data.response) {
        process.stdout.write(data.response); // Typing effect
        fullResponse += data.response;
      }
    }
  }

  console.log('\n');
  return { response: fullResponse, references };
}

// Sử dụng
(async () => {
  // Chat thường
  await streamChat('my_workspace', 'Võ Đang phái có những võ công gì?');
  
  // Chat roleplay
  const roleplayPrompt = `
    Bạn là Trương Tam Phong, kỳ tài võ học, sáng lập Võ Đang phái.
    Phong cách: xưng 'ta', gọi 'ngươi', ôn hòa trầm tĩnh.
  `;
  
  await streamChat(
    'my_workspace',
    'Thưa sư phụ, đệ tử muốn học Thái Cực Quyền',
    roleplayPrompt
  );
})();
```

### React - Chat Component

```jsx
import React, { useState } from 'react';

function ChatBot({ workspace, characterName }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);

  const streamMessage = async (query, userPrompt) => {
    setIsStreaming(true);
    
    // Thêm user message
    const userMsg = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);
    
    // Placeholder cho AI response
    const aiMsgIndex = messages.length + 1;
    setMessages(prev => [...prev, { role: 'assistant', content: '' }]);
    
    try {
      const response = await fetch('https://graph.8am.vn/query/stream', {
        method: 'POST',
        headers: {
          'LIGHTRAG-WORKSPACE': workspace,
          'Content-Type': 'application/json',
          'Accept': 'application/x-ndjson'
        },
        body: JSON.stringify({
          query,
          mode: 'global',
          stream: true,
          user_prompt: userPrompt,
          enable_rerank: true,
          top_k: 40,
          chunk_top_k: 20,
          response_type: 'Multiple Paragraphs'
        })
      });

      const reader = response.body
        .pipeThrough(new TextDecoderStream())
        .getReader();

      let fullResponse = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        const lines = value.split('\n').filter(line => line.trim());
        
        for (const line of lines) {
          const data = JSON.parse(line);
          
          if (data.response) {
            fullResponse += data.response;
            
            // Update UI real-time
            setMessages(prev => {
              const updated = [...prev];
              updated[aiMsgIndex] = {
                role: 'assistant',
                content: fullResponse
              };
              return updated;
            });
          }
        }
      }
    } catch (error) {
      console.error('Stream error:', error);
    } finally {
      setIsStreaming(false);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || isStreaming) return;
    
    // Lấy roleplay prompt từ character
    const response = await fetch(
      `https://graph.8am.vn/graphs/workspace/main-characters`,
      { headers: { 'LIGHTRAG-WORKSPACE': workspace } }
    );
    const { nodes } = await response.json();
    const character = nodes.find(c => c.name === characterName);
    
    const userPrompt = character?.roleplay_prompt || null;
    
    await streamMessage(input, userPrompt);
    setInput('');
  };

  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            {msg.content}
          </div>
        ))}
      </div>
      
      <div className="input-area">
        <input
          value={input}
          onChange={e => setInput(e.target.value)}
          onKeyPress={e => e.key === 'Enter' && handleSend()}
          disabled={isStreaming}
          placeholder="Nhập tin nhắn..."
        />
        <button onClick={handleSend} disabled={isStreaming}>
          {isStreaming ? 'Đang gửi...' : 'Gửi'}
        </button>
      </div>
    </div>
  );
}

export default ChatBot;
```

---

## Conversation History

Để duy trì ngữ cảnh chat, sử dụng `conversation_history`:

```python
history = []

# Turn 1
response1 = stream_chat("my_workspace", "Bạn là ai?")
history.append({
    "role": "user",
    "content": "Bạn là ai?"
})
history.append({
    "role": "assistant", 
    "content": response1["response"]
})

# Turn 2 - có context từ turn 1
payload = {
    "query": "Bạn giỏi những gì?",  # "Bạn" refer to previous context
    "mode": "global",
    "conversation_history": history,
    "history_turns": 1  # Dùng 1 lượt lịch sử gần nhất
}
```

**Format conversation_history:**
```json
[
  {
    "role": "user",
    "content": "Câu hỏi 1"
  },
  {
    "role": "assistant",
    "content": "Trả lời 1"
  },
  {
    "role": "user",
    "content": "Câu hỏi 2"
  }
]
```

---

## Advanced Features

### 1. Response Type

Định dạng output của AI:

```json
{
  "response_type": "Multiple Paragraphs"  // Nhiều đoạn
}
```

```json
{
  "response_type": "Single Paragraph"  // 1 đoạn ngắn
}
```

```json
{
  "response_type": "Bullet Points"  // Dạng list
}
```

### 2. Enable Rerank

Sắp xếp lại kết quả search cho chất lượng cao hơn:

```json
{
  "enable_rerank": true,
  "top_k": 100,        // Lấy nhiều
  "chunk_top_k": 50   // Rerank xuống còn 20 best
}
```

**Lưu ý:** Rerank tốn thêm thời gian (~0.5-1s) nhưng kết quả chính xác hơn

### 3. Include References

Lấy sources cho câu trả lời:

```json
{
  "include_references": true,
  "include_chunk_content": true  // Include cả nội dung chunks
}
```

**Response:**
```json
{
  "references": [
    {
      "reference_id": "doc_001",
      "file_name": "book.pdf",
      "page": 5,
      "content": ["Nội dung chunk 1", "Nội dung chunk 2"]
    }
  ]
}
```

### 4. Token Limits

Kiểm soát độ dài context:

```json
{
  "max_entity_tokens": 6000,      // Max tokens cho entities
  "max_relation_tokens": 8000,    // Max tokens cho relations
  "max_total_tokens": 30000       // Tổng max tokens
}
```

**Lưu ý:** 
- Nhiều tokens = context đầy đủ hơn nhưng chậm hơn
- Ít tokens = nhanh hơn nhưng có thể thiếu thông tin

---

## Best Practices

### 1. Optimize Streaming Performance

```python
# Tốt: Dùng generator để xử lý real-time
def stream_to_ui(workspace, query):
    for chunk in stream_chat(workspace, query):
        yield chunk  # Send to frontend ngay
        
# Tránh: Đợi hết mới gửi
def bad_stream(workspace, query):
    all_chunks = list(stream_chat(workspace, query))
    return ''.join(all_chunks)  # Mất ý nghĩa streaming
```

### 2. Handle Errors

```python
try:
    result = stream_chat(workspace, query, user_prompt)
except requests.exceptions.RequestException as e:
    print(f"Network error: {e}")
except json.JSONDecodeError as e:
    print(f"Invalid JSON: {e}")
except Exception as e:
    print(f"Error: {e}")
```

### 3. Timeout Configuration

```python
# Set timeout cho streaming
response = requests.post(
    url, 
    headers=headers, 
    json=payload, 
    stream=True,
    timeout=(5, 60)  # (connect timeout, read timeout)
)
```

### 4. Memory Management

```python
# Giới hạn conversation history
MAX_HISTORY = 10

if len(conversation_history) > MAX_HISTORY:
    # Giữ lại 10 lượt gần nhất
    conversation_history = conversation_history[-MAX_HISTORY:]
```

---

## Comparison Table

| Feature | `/query/data` | `/query/stream` |
|---------|---------------|-----------------|
| **Response** | Complete JSON | NDJSON chunks |
| **Streaming** | ❌ | ✅ |
| **Roleplay** | `character_name` | `user_prompt` |
| **Conversation** | ❌ | ✅ `conversation_history` |
| **Rerank** | ❌ | ✅ `enable_rerank` |
| **Response Type** | ❌ | ✅ `response_type` |
| **Token Control** | ❌ | ✅ `max_*_tokens` |
| **Best For** | API integration | Chat UI |

---

## Troubleshooting

### 1. Stream bị ngắt giữa chừng

**Nguyên nhân:** Network timeout

**Giải pháp:**
```python
# Tăng read timeout
response = requests.post(..., timeout=(5, 120))  # 2 phút
```

### 2. Response không có typing effect

**Nguyên nhân:** Frontend không xử lý từng chunk

**Giải pháp:**
```javascript
// Phải update UI cho từng chunk
for (const line of lines) {
  const data = JSON.parse(line);
  if (data.response) {
    setMessage(prev => prev + data.response);  // ✅ Append
    // NOT: setMessage(data.response);  // ❌ Replace
  }
}
```

### 3. User prompt không hoạt động

**Nguyên nhân:** Sai format hoặc quá dài

**Giải pháp:**
```python
# Kiểm tra độ dài
if len(user_prompt) > 2000:
    user_prompt = user_prompt[:2000]  # Truncate

# Format đúng
user_prompt = f"""
Bạn là {character_name}.
Tính cách: {personality}
Phong cách: {style}
"""
```

---

## Full Example: Complete Chat Flow

```python
import requests
import json

class LightRAGChat:
    def __init__(self, workspace, base_url="https://graph.8am.vn"):
        self.workspace = workspace
        self.base_url = base_url
        self.history = []
    
    def get_character_prompt(self, character_name):
        """Lấy roleplay prompt từ character."""
        response = requests.get(
            f"{self.base_url}/graphs/workspace/main-characters",
            headers={"LIGHTRAG-WORKSPACE": self.workspace}
        )
        characters = response.json()["nodes"]
        
        character = next(
            (c for c in characters if c["name"] == character_name),
            None
        )
        
        return character["roleplay_prompt"] if character else None
    
    def stream_chat(self, query, character_name=None):
        """Stream chat với optional roleplay."""
        
        # Lấy user prompt nếu có character
        user_prompt = None
        if character_name:
            user_prompt = self.get_character_prompt(character_name)
        
        # Payload
        payload = {
            "query": query,
            "mode": "global",
            "stream": True,
            "user_prompt": user_prompt,
            "enable_rerank": True,
            "include_references": True,
            "conversation_history": self.history,
            "history_turns": min(5, len(self.history) // 2),
            "top_k": 40,
            "chunk_top_k": 20,
            "max_entity_tokens": 6000,
            "max_relation_tokens": 8000,
            "max_total_tokens": 30000,
            "response_type": "Multiple Paragraphs"
        }
        
        # Stream
        response = requests.post(
            f"{self.base_url}/query/stream",
            headers={
                "LIGHTRAG-WORKSPACE": self.workspace,
                "Content-Type": "application/json",
                "Accept": "application/x-ndjson"
            },
            json=payload,
            stream=True,
            timeout=(5, 60)
        )
        
        full_response = ""
        references = None
        
        for line in response.iter_lines():
            if line:
                data = json.loads(line)
                
                if "references" in data:
                    references = data["references"]
                
                if "response" in data:
                    chunk = data["response"]
                    print(chunk, end="", flush=True)
                    full_response += chunk
        
        print("\n")
        
        # Lưu vào history
        self.history.append({"role": "user", "content": query})
        self.history.append({"role": "assistant", "content": full_response})
        
        # Giới hạn history
        if len(self.history) > 20:
            self.history = self.history[-20:]
        
        return {
            "response": full_response,
            "references": references
        }
    
    def clear_history(self):
        """Xóa lịch sử chat."""
        self.history = []

# Sử dụng
if __name__ == "__main__":
    chat = LightRAGChat("truyen_kiem_hiep_2024")
    
    # Chat thường
    print("User: Võ Đang phái có những võ công gì?")
    chat.stream_chat("Võ Đang phái có những võ công gì?")
    
    # Chat roleplay
    print("\nUser: Thưa sư phụ, đệ tử muốn học Thái Cực Quyền")
    chat.stream_chat(
        "Thưa sư phụ, đệ tử muốn học Thái Cực Quyền",
        character_name="Trương Tam Phong"
    )
    
    # Follow-up (có context)
    print("\nUser: Thế còn Thất Thương Quyền thì sao?")
    chat.stream_chat("Thế còn Thất Thương Quyền thì sao?")
```

---

**🎉 Bây giờ bạn có thể tạo chat UI với typing effect như WebUI!**

Xem thêm:
- [API Complete Guide](./API_COMPLETE_GUIDE.md) - Hướng dẫn `/query/data`
- [Quick Reference](./API_QUICK_REFERENCE.md) - Tham khảo nhanh
