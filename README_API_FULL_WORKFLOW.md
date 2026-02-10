# 📚 LightRAG API - Hướng Dẫn Sử Dụng Đầy Đủ

## 🎯 **QUY TRÌNH MỚI (TỰ ĐỘNG HÓA HOÀN TOÀN)**

```
Upload Sách
    ↓
Tự động: Index → Extract Characters → Generate Avatars → Download & Save
    ↓
Get Main Characters (Trả về full data với avatars local)
```

---

## 🔗 API Base URL

```
Production: https://graph.8am.vn
Local: http://localhost:8503
```

---

## 🔑 Authentication

**Không cần token** - Chỉ cần header workspace:

```bash
lightrag-workspace: <tên_workspace>
```

---

## 📖 WORKFLOW HOÀN CHỈNH

### Bước 1️⃣: Upload Sách (TỰ ĐỘNG XỬ LÝ TẤT CẢ)

**Endpoint:** `POST /documents/upload/workspace`

**Tính năng tự động:**
1. ✅ Index tài liệu vào knowledge graph
2. ✅ Trích xuất nhân vật chính bằng LLM
3. ✅ Tạo avatar cho từng nhân vật (DALL-E 3)
4. ✅ Download và lưu avatar về máy
5. ✅ Lưu thông tin vào database

**Request:**
```bash
curl -X POST 'https://graph.8am.vn/documents/upload/workspace' \
  -H 'lightrag-workspace: my_workspace' \
  -F 'file=@book.pdf'
```

**Response:**
```json
{
  "status": "success",
  "message": "File 'book.pdf' uploaded. Processing in background (will auto-extract characters and generate avatars).",
  "track_id": "upload_1738024567890_a3f2e1c9",
  "workspace": "my_workspace"
}
```

**Thời gian xử lý:**
- Index: 30-60s
- Extract characters: 10-20s  
- Generate avatars: 10-30s × số nhân vật
- **Tổng:** 2-5 phút (tùy số lượng nhân vật)

---

### Bước 2️⃣: Lấy Nhân Vật Chính (FULL DATA)

**Endpoint:** `GET /graphs/workspace/main-characters`

**Tính năng:**
- ✅ Lấy nhân vật từ database (đã auto-extract)
- ✅ Bao gồm avatar local path
- ✅ Kèm theo relationships (edges) giữa các nhân vật
- ✅ Avatar_prompt và roleplay_prompt đầy đủ

**Request:**
```bash
curl 'https://graph.8am.vn/graphs/workspace/main-characters?max_nodes=20' \
  -H 'lightrag-workspace: my_workspace'
```

**Query Parameters:**
| Parameter | Type | Default | Mô tả |
|-----------|------|---------|-------|
| `max_nodes` | int | 50 | Số nhân vật tối đa |
| `include_edges` | bool | true | Bao gồm relationships |

**Response:**
```json
{
  "nodes": [
    {
      "id": "Tào Ngọc Tĩnh",
      "name": "Tào Ngọc Tĩnh",
      "description": "Thiếu niên 15 tuổi, nghi phạm chính trong vụ án...",
      "avatar_prompt": "Vietnamese teenage boy, 15 years old, delicate face...",
      "roleplay_prompt": "Bạn là Tào Ngọc Tĩnh, 15 tuổi...",
      "avatar_url": "/avatars/my_workspace/Tao_Ngoc_Tinh.png",
      "degree": 69,
      "rank": 1
    }
  ],
  "edges": [
    {
      "source": "Tào Ngọc Tĩnh",
      "target": "Dương Lợi Binh",
      "description": "Close gaming companions, met online...",
      "keywords": "friendship,gaming,murder",
      "weight": 9.0
    }
  ],
  "count": 15,
  "edge_count": 20,
  "filters": {
    "max_nodes": 20,
    "include_edges": true
  },
  "workspace": "my_workspace"
}
```

---

## 💻 CODE EXAMPLES

### JavaScript/TypeScript - Full Workflow

```javascript
class LightRAGClient {
  constructor(baseUrl, workspace) {
    this.baseUrl = baseUrl;
    this.workspace = workspace;
  }
  
  // Upload sách - TỰ ĐỘNG xử lý tất cả
  async uploadBook(file, onProgress) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${this.baseUrl}/documents/upload/workspace`, {
      method: 'POST',
      headers: { 'lightrag-workspace': this.workspace },
      body: formData
    });
    
    const result = await response.json();
    
    if (result.status === 'success') {
      console.log('✅ Upload thành công! Đang xử lý tự động...');
      
      // Đợi xử lý hoàn tất (2-5 phút)
      if (onProgress) {
        await this.waitForProcessing(result.track_id, onProgress);
      }
    }
    
    return result;
  }
  
  // Đợi xử lý với progress updates
  async waitForProcessing(trackId, onProgress) {
    const steps = [
      { time: 30, message: 'Đang index tài liệu...' },
      { time: 60, message: 'Đang trích xuất nhân vật...' },
      { time: 90, message: 'Đang tạo avatars...' },
      { time: 120, message: 'Hoàn tất!' }
    ];
    
    for (const step of steps) {
      await new Promise(resolve => setTimeout(resolve, step.time * 1000));
      onProgress(step.message);
    }
  }
  
  // Lấy nhân vật chính với full data
  async getMainCharacters(maxNodes = 20, includeEdges = true) {
    const params = new URLSearchParams({
      max_nodes: maxNodes,
      include_edges: includeEdges
    });
    
    const response = await fetch(
      `${this.baseUrl}/graphs/workspace/main-characters?${params}`,
      { headers: { 'lightrag-workspace': this.workspace } }
    );
    
    const data = await response.json();
    console.log(`✅ Lấy được ${data.count} nhân vật với ${data.edge_count} relationships`);
    
    return data;
  }
  
  // Get avatar URL đầy đủ
  getAvatarFullUrl(avatarPath) {
    if (!avatarPath) return null;
    if (avatarPath.startsWith('http')) return avatarPath; // DALL-E URL
    return `${this.baseUrl}${avatarPath}`; // Local path
  }
}

// SỬ DỤNG
async function processBook() {
  const client = new LightRAGClient('https://graph.8am.vn', 'my_workspace');
  
  // 1. Upload và tự động xử lý
  const fileInput = document.getElementById('book-file');
  
  await client.uploadBook(fileInput.files[0], (message) => {
    console.log(message);
    updateProgressBar(message);
  });
  
  // 2. Lấy kết quả
  const { nodes, edges } = await client.getMainCharacters();
  
  // 3. Hiển thị nhân vật
  displayCharacters(nodes, client);
  
  // 4. Hiển thị graph
  renderGraph(nodes, edges);
}

function displayCharacters(characters, client) {
  const container = document.getElementById('characters-container');
  
  characters.forEach(char => {
    const card = document.createElement('div');
    card.className = 'character-card';
    
    const avatarUrl = client.getAvatarFullUrl(char.avatar_url);
    
    card.innerHTML = `
      <img src="${avatarUrl || 'default-avatar.png'}" 
           alt="${char.name}"
           class="character-avatar">
      <h3>${char.name}</h3>
      <p class="description">${char.description}</p>
      <div class="stats">
        <span>Rank #${char.rank}</span>
        <span>${char.degree} connections</span>
      </div>
    `;
    
    // Click để xem roleplay prompt
    card.onclick = () => showRoleplayDialog(char);
    
    container.appendChild(card);
  });
}

function showRoleplayDialog(character) {
  const dialog = document.createElement('div');
  dialog.className = 'dialog-overlay';
  dialog.innerHTML = `
    <div class="dialog-content">
      <h2>${character.name}</h2>
      <img src="${client.getAvatarFullUrl(character.avatar_url)}">
      <h3>Roleplay Prompt:</h3>
      <p>${character.roleplay_prompt}</p>
      <h3>Avatar Prompt:</h3>
      <p>${character.avatar_prompt}</p>
      <button onclick="this.parentElement.parentElement.remove()">Close</button>
    </div>
  `;
  document.body.appendChild(dialog);
}
```

---

### Python - Full Workflow

```python
import requests
import time

class LightRAGClient:
    def __init__(self, base_url, workspace):
        self.base_url = base_url
        self.workspace = workspace
        self.headers = {'lightrag-workspace': workspace}
    
    def upload_book(self, file_path, on_progress=None):
        """Upload sách - TỰ ĐỘNG xử lý tất cả"""
        url = f'{self.base_url}/documents/upload/workspace'
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, headers=self.headers, files=files)
        
        result = response.json()
        
        if result['status'] == 'success':
            print(f"✅ Upload thành công! Track ID: {result['track_id']}")
            print("⏳ Đang xử lý tự động (2-5 phút)...")
            
            # Đợi xử lý với progress
            if on_progress:
                self.wait_for_processing(result['track_id'], on_progress)
        
        return result
    
    def wait_for_processing(self, track_id, on_progress):
        """Đợi xử lý với progress updates"""
        steps = [
            (30, 'Đang index tài liệu...'),
            (60, 'Đang trích xuất nhân vật...'),
            (90, 'Đang tạo avatars...'),
            (120, 'Hoàn tất!')
        ]
        
        for wait_time, message in steps:
            time.sleep(wait_time)
            on_progress(message)
    
    def get_main_characters(self, max_nodes=20, include_edges=True):
        """Lấy nhân vật chính với full data"""
        url = f'{self.base_url}/graphs/workspace/main-characters'
        params = {
            'max_nodes': max_nodes,
            'include_edges': include_edges
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        data = response.json()
        
        print(f"✅ Lấy được {data['count']} nhân vật với {data['edge_count']} relationships")
        
        return data
    
    def get_avatar_full_url(self, avatar_path):
        """Get avatar URL đầy đủ"""
        if not avatar_path:
            return None
        if avatar_path.startswith('http'):
            return avatar_path  # DALL-E URL
        return f"{self.base_url}{avatar_path}"  # Local path


# SỬ DỤNG
def process_book(file_path, workspace):
    client = LightRAGClient('https://graph.8am.vn', workspace)
    
    # 1. Upload và tự động xử lý
    print("📤 Đang upload sách...")
    
    def show_progress(message):
        print(f"   {message}")
    
    upload_result = client.upload_book(file_path, show_progress)
    
    # 2. Lấy kết quả
    print("\n📋 Lấy danh sách nhân vật...")
    data = client.get_main_characters()
    
    # 3. Hiển thị nhân vật
    print(f"\n{'='*60}")
    print(f"NHÂN VẬT CHÍNH ({data['count']} characters)")
    print(f"{'='*60}\n")
    
    for char in data['nodes']:
        avatar_url = client.get_avatar_full_url(char['avatar_url'])
        
        print(f"#{char['rank']} {char['name']}")
        print(f"   Mô tả: {char['description'][:100]}...")
        print(f"   Kết nối: {char['degree']}")
        print(f"   Avatar: {avatar_url}")
        print(f"   Roleplay: {char['roleplay_prompt'][:80]}...")
        print()
    
    # 4. Hiển thị relationships
    if data['edge_count'] > 0:
        print(f"\n{'='*60}")
        print(f"RELATIONSHIPS ({data['edge_count']} connections)")
        print(f"{'='*60}\n")
        
        for edge in data['edges'][:5]:  # Top 5
            print(f"{edge['source']} ↔ {edge['target']}")
            print(f"   {edge['description'][:100]}...")
            print(f"   Keywords: {edge['keywords']}")
            print(f"   Weight: {edge['weight']}")
            print()
    
    return data

# Chạy
if __name__ == '__main__':
    result = process_book('my_book.pdf', 'my_workspace')
    print(f"\n🎉 Hoàn thành! {result['count']} nhân vật đã sẵn sàng!")
```

---

## 🔄 FLOWCHART CHI TIẾT

```
┌─────────────────────────────────────────────────────────────┐
│                  LIGHTRAG FULL WORKFLOW                      │
└─────────────────────────────────────────────────────────────┘

USER ACTION:
  │
  ├─> Upload file (PDF/TXT/DOCX)
  │   POST /documents/upload/workspace
  │
  └─> Response: { track_id, status: "success" }

BACKGROUND AUTO-PROCESSING (2-5 phút):
  │
  ├─> Step 1: INDEX DOCUMENT (30-60s)
  │   │
  │   ├─> Extract text from file
  │   ├─> Chunk into segments
  │   ├─> Generate embeddings
  │   └─> Build knowledge graph
  │
  ├─> Step 2: EXTRACT CHARACTERS (10-20s)
  │   │
  │   ├─> Query knowledge graph for context
  │   ├─> LLM analyzes and identifies main characters
  │   ├─> Generate avatar_prompt (English)
  │   ├─> Generate roleplay_prompt (Vietnamese)
  │   └─> Extract descriptions
  │
  └─> Step 3: GENERATE & SAVE AVATARS (10-30s × N characters)
      │
      ├─> For each character:
      │   ├─> Call DALL-E 3 API
      │   ├─> Download avatar image
      │   ├─> Save to: /avatars/{workspace}/{character_name}.png
      │   └─> Update database with local path
      │
      └─> ✅ COMPLETE

USER GET RESULTS:
  │
  ├─> GET /graphs/workspace/main-characters
  │   │
  │   ├─> Query database for characters
  │   ├─> Get relationships from knowledge graph
  │   └─> Return full data:
  │       {
  │         nodes: [...],        // Characters với avatars
  │         edges: [...],        // Relationships
  │         count: N,
  │         edge_count: M
  │       }
  │
  └─> Display in UI
```

---

## 📊 Response Structure Chi Tiết

### Node (Character) Object

```json
{
  "id": "Tào Ngọc Tĩnh",
  "name": "Tào Ngọc Tĩnh",
  "description": "Thiếu niên 15 tuổi, nghi phạm chính...",
  "avatar_prompt": "Vietnamese teenage boy, 15 years old...",
  "roleplay_prompt": "Bạn là Tào Ngọc Tĩnh, 15 tuổi...",
  "avatar_url": "/avatars/workspace/Tao_Ngoc_Tinh.png",
  "degree": 69,
  "rank": 1
}
```

### Edge (Relationship) Object

```json
{
  "source": "Tào Ngọc Tĩnh",
  "target": "Dương Lợi Binh",
  "description": "Close gaming companions who met online...",
  "keywords": "friendship,gaming,crime,murder",
  "weight": 9.0
}
```

---

## ⚙️ Cấu Hình Backend

### Environment Variables

```bash
# OpenAI API (DALL-E 3)
OPENAI_API_KEY=sk-proj-...

# PostgreSQL
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=lightrag_user
POSTGRES_PASSWORD=your_password
POSTGRES_DATABASE=lightrag_db

# Server
HOST=0.0.0.0
PORT=8503
```

### Avatar Storage

Avatars được lưu tại:
```
/avatars/{workspace}/{character_name}.png
```

Ví dụ:
```
/avatars/my_workspace/Tao_Ngoc_Tinh.png
/avatars/my_workspace/Duong_Loi_Binh.png
```

**Static file serving:** Cần configure web server (Nginx/Apache) để serve thư mục `/avatars`

---

## 🎨 UI Integration Examples

### React Component

```tsx
import React, { useState } from 'react';

function BookUploader({ workspace }) {
  const [characters, setCharacters] = useState([]);
  const [progress, setProgress] = useState('');
  const [loading, setLoading] = useState(false);
  
  const handleUpload = async (file) => {
    setLoading(true);
    const client = new LightRAGClient('https://graph.8am.vn', workspace);
    
    // Upload
    await client.uploadBook(file, (msg) => setProgress(msg));
    
    // Get results
    const data = await client.getMainCharacters();
    setCharacters(data.nodes);
    setLoading(false);
  };
  
  return (
    <div className="book-uploader">
      <input type="file" onChange={e => handleUpload(e.target.files[0])} />
      
      {loading && <div className="progress">{progress}</div>}
      
      <div className="characters-grid">
        {characters.map(char => (
          <CharacterCard key={char.id} character={char} />
        ))}
      </div>
    </div>
  );
}

function CharacterCard({ character }) {
  return (
    <div className="character-card">
      <img 
        src={`https://graph.8am.vn${character.avatar_url}`} 
        alt={character.name}
      />
      <h3>{character.name}</h3>
      <p>{character.description}</p>
      <span className="rank">#{character.rank}</span>
      <span className="degree">{character.degree} connections</span>
    </div>
  );
}
```

---

## 📈 Performance & Costs

### Processing Time

| Step | Time | Notes |
|------|------|-------|
| Upload | < 1s | File transfer |
| Index | 30-60s | Depends on file size |
| Extract characters | 10-20s | LLM processing |
| Generate avatars | 10-30s × N | Per character |
| **Total** | **2-5 min** | For 5-10 characters |

### API Costs (OpenAI)

| Service | Cost | Notes |
|---------|------|-------|
| LLM (extraction) | ~$0.01 | Per document |
| DALL-E 3 | ~$0.04 | Per avatar (standard) |
| **Total (10 chars)** | **~$0.41** | $0.01 + $0.04 × 10 |

---

## ⚠️ Error Handling

### Common Issues

**1. Avatar generation failed**
```json
{
  "avatar_url": null  // No avatar generated
}
```
**Solution:** Check OPENAI_API_KEY

**2. No characters found**
```json
{
  "count": 0,
  "nodes": []
}
```
**Solution:** Document may not have clear character descriptions

**3. Upload duplicated**
```json
{
  "status": "duplicated",
  "message": "File already exists"
}
```
**Solution:** File đã upload, check database

---

## 💡 Best Practices

### 1. **Đợi Xử Lý Hoàn Tất**
Upload là async, đợi 2-5 phút trước khi get characters.

### 2. **Cache Results**
Lưu characters vào localStorage/Redux để tránh gọi lại.

### 3. **Lazy Load Avatars**
Load avatars khi user scroll vào view:
```javascript
<img loading="lazy" src={avatarUrl} />
```

### 4. **Handle Missing Avatars**
Luôn có fallback avatar:
```javascript
const avatarUrl = char.avatar_url || '/default-avatar.png';
```

### 5. **Monitor Progress**
Implement polling hoặc WebSocket để update UI real-time.

---

## 🎯 Complete Checklist

Upload & Process:
- [ ] Upload sách qua API
- [ ] Đợi 2-5 phút (tự động xử lý)
- [ ] Check logs nếu cần debug

Get Results:
- [ ] Call GET /graphs/workspace/main-characters
- [ ] Nhận characters với avatars
- [ ] Hiển thị trong UI

Display:
- [ ] Render character cards với avatars
- [ ] Show relationships graph (edges)
- [ ] Implement roleplay dialog
- [ ] Add error handling

---

## 📚 API Reference

### Endpoints Summary

| Method | Endpoint | Purpose | Time |
|--------|----------|---------|------|
| POST | `/documents/upload/workspace` | Upload & auto-process | 2-5 min |
| GET | `/graphs/workspace/main-characters` | Get characters + edges | 0.5s |
| GET | `/characters` | Get characters only (alternative) | 0.3s |

---

## 🎊 Kết Luận

**Workflow mới đơn giản hơn 10x:**

❌ **Trước:**
1. Upload
2. Đợi
3. Manual extract
4. Manual generate avatars
5. Manual download
6. Get results

✅ **Bây giờ:**
1. Upload → Tất cả tự động
2. Get results → Full data

**Tất cả chỉ trong 2 API calls!** 🚀

---

**Last Updated:** January 27, 2026  
**Status:** ✅ Production Ready  
**Auto-Processing:** Enabled ⚡
