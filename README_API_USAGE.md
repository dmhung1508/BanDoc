# 📚 Hướng Dẫn Sử Dụng LightRAG API

## 🎯 Tổng Quan

API LightRAG cung cấp các endpoint để:
1. **Upload tài liệu** (sách, văn bản) vào hệ thống
2. **Tự động trích xuất nhân vật chính** từ knowledge graph
3. **Tạo avatar AI** cho nhân vật bằng DALL-E 3
4. **Lấy danh sách nhân vật** với thông tin chi tiết

---

## 🔗 API Base URL

```
Production: https://graph.8am.vn
Local: http://localhost:8503
```

---

## 🔑 Authentication

**Không cần authentication token** - Server được cấu hình không yêu cầu xác thực.

**Header bắt buộc:**
```bash
lightrag-workspace: <tên_workspace_của_bạn>
```

---

## 📖 Quy Trình Sử Dụng Đầy Đủ

### Bước 1️⃣: Upload Sách/Tài Liệu

**Endpoint:** `POST /documents/upload/workspace`

**Mô tả:** Upload file tài liệu (PDF, TXT, DOCX, MD) vào workspace để xử lý.

**Headers:**
```bash
lightrag-workspace: my_workspace
```

**Body:** `multipart/form-data`
- `file`: File tài liệu cần upload

**Supported File Types:**
- PDF (`.pdf`)
- Text (`.txt`)
- Word (`.docx`)
- Markdown (`.md`)
- HTML (`.html`)

**Response:**
```json
{
  "status": "success",
  "message": "File 'my_book.pdf' uploaded to workspace 'my_workspace'. Processing in background.",
  "track_id": "upload_1738024567890_a3f2e1c9",
  "workspace": "my_workspace"
}
```

**Status Values:**
- `success`: Upload thành công, đang xử lý nền
- `duplicated`: File đã tồn tại
- `error`: Lỗi xảy ra

**cURL Example:**
```bash
curl -X POST 'https://graph.8am.vn/documents/upload/workspace' \
  -H 'lightrag-workspace: my_workspace' \
  -F 'file=@/path/to/book.pdf'
```

**JavaScript Example:**
```javascript
async function uploadBook(file, workspace) {
  const formData = new FormData();
  formData.append('file', file);
  
  const response = await fetch('https://graph.8am.vn/documents/upload/workspace', {
    method: 'POST',
    headers: {
      'lightrag-workspace': workspace
    },
    body: formData
  });
  
  const result = await response.json();
  console.log('Upload result:', result);
  
  // Lưu track_id để theo dõi tiến độ
  return result.track_id;
}

// Sử dụng
const fileInput = document.getElementById('fileInput');
const trackId = await uploadBook(fileInput.files[0], 'my_workspace');
```

**Python Example:**
```python
import requests

def upload_book(file_path, workspace):
    url = 'https://graph.8am.vn/documents/upload/workspace'
    headers = {'lightrag-workspace': workspace}
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, headers=headers, files=files)
    
    result = response.json()
    print(f"Upload status: {result['status']}")
    print(f"Track ID: {result['track_id']}")
    
    return result['track_id']

# Sử dụng
track_id = upload_book('my_book.pdf', 'my_workspace')
```

---

### Bước 2️⃣: Tự Động Trích Xuất Nhân Vật Chính

**Endpoint:** `POST /characters/auto-extract`

**Mô tả:** Sử dụng LLM để phân tích knowledge graph và tự động trích xuất thông tin nhân vật chính.

**Headers:**
```bash
lightrag-workspace: my_workspace
Content-Type: application/json
```

**Body (Optional):**
```json
{
  "generate_images": false
}
```

**Parameters:**
- `generate_images` (bool): Có tự động tạo avatar ngay không (mặc định: false)

**Response:**
```json
{
  "characters": [
    {
      "name": "Tào Ngọc Tĩnh",
      "avatar_prompt": "Vietnamese teenage boy, 15 years old, delicate face, thick eyebrows, double eyelids, deep eye sockets, sparse mustache, casual clothing, serious expression, professional portrait photography, 8k, highly detailed, cinematic lighting",
      "roleplay_prompt": "Bạn là Tào Ngọc Tĩnh, 15 tuổi, một thiếu niên Việt Nam...",
      "description": "Thiếu niên 15 tuổi, nghi phạm chính trong vụ án giết người",
      "avatar_url": null
    },
    {
      "name": "Dương Lợi Binh",
      "avatar_prompt": "Vietnamese man, middle-aged, friendly appearance, working-class clothing...",
      "roleplay_prompt": "Bạn là Dương Lợi Binh, người đàn ông Việt Nam...",
      "description": "Người đàn ông Việt Nam, bạn lâu năm của Lâm Chí Bân",
      "avatar_url": null
    }
  ],
  "workspace": "my_workspace"
}
```

**cURL Example:**
```bash
curl -X POST 'https://graph.8am.vn/characters/auto-extract' \
  -H 'lightrag-workspace: my_workspace' \
  -H 'Content-Type: application/json' \
  -d '{"generate_images": false}'
```

**JavaScript Example:**
```javascript
async function extractCharacters(workspace, generateImages = false) {
  const response = await fetch('https://graph.8am.vn/characters/auto-extract', {
    method: 'POST',
    headers: {
      'lightrag-workspace': workspace,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ generate_images: generateImages })
  });
  
  const data = await response.json();
  console.log(`Tìm thấy ${data.characters.length} nhân vật`);
  
  return data.characters;
}

// Sử dụng
const characters = await extractCharacters('my_workspace');
characters.forEach(char => {
  console.log(`- ${char.name}: ${char.description}`);
});
```

**Python Example:**
```python
import requests

def extract_characters(workspace, generate_images=False):
    url = 'https://graph.8am.vn/characters/auto-extract'
    headers = {
        'lightrag-workspace': workspace,
        'Content-Type': 'application/json'
    }
    data = {'generate_images': generate_images}
    
    response = requests.post(url, headers=headers, json=data)
    result = response.json()
    
    print(f"Tìm thấy {len(result['characters'])} nhân vật:")
    for char in result['characters']:
        print(f"  - {char['name']}: {char['description']}")
    
    return result['characters']

# Sử dụng
characters = extract_characters('my_workspace')
```

---

### Bước 3️⃣: Tạo Avatar Cho Nhân Vật

**Endpoint:** `POST /characters/{character_name}/generate-avatar`

**Mô tả:** Tạo avatar AI cho nhân vật bằng DALL-E 3.

**Requirements:** Cần có `OPENAI_API_KEY` trong file `.env`

**Headers:**
```bash
lightrag-workspace: my_workspace
```

**URL Parameters:**
- `character_name`: Tên nhân vật (URL encoded nếu có ký tự đặc biệt)

**Response:**
```json
{
  "status": "success",
  "character_name": "Tào Ngọc Tĩnh",
  "avatar_url": "https://oaidalleapiprodscus.blob.core.windows.net/private/...",
  "revised_prompt": "A Vietnamese teenage boy, 15 years old, with a delicate face..."
}
```

**cURL Example:**
```bash
# Tên nhân vật thường
curl -X POST 'https://graph.8am.vn/characters/Tào%20Ngọc%20Tĩnh/generate-avatar' \
  -H 'lightrag-workspace: my_workspace'
```

**JavaScript Example:**
```javascript
async function generateAvatar(characterName, workspace) {
  // URL encode tên nhân vật
  const encodedName = encodeURIComponent(characterName);
  
  const response = await fetch(
    `https://graph.8am.vn/characters/${encodedName}/generate-avatar`,
    {
      method: 'POST',
      headers: {
        'lightrag-workspace': workspace
      }
    }
  );
  
  const result = await response.json();
  
  if (result.status === 'success') {
    console.log(`Avatar URL: ${result.avatar_url}`);
    return result.avatar_url;
  } else {
    throw new Error('Failed to generate avatar');
  }
}

// Sử dụng
const avatarUrl = await generateAvatar('Tào Ngọc Tĩnh', 'my_workspace');
document.getElementById('avatar-img').src = avatarUrl;
```

**Python Example:**
```python
import requests
from urllib.parse import quote

def generate_avatar(character_name, workspace):
    # URL encode tên nhân vật
    encoded_name = quote(character_name)
    url = f'https://graph.8am.vn/characters/{encoded_name}/generate-avatar'
    headers = {'lightrag-workspace': workspace}
    
    response = requests.post(url, headers=headers)
    result = response.json()
    
    if result['status'] == 'success':
        print(f"Avatar URL: {result['avatar_url']}")
        return result['avatar_url']
    else:
        raise Exception('Failed to generate avatar')

# Sử dụng
avatar_url = generate_avatar('Tào Ngọc Tĩnh', 'my_workspace')
```

---

### Bước 4️⃣: Lấy Danh Sách Nhân Vật

**Endpoint:** `GET /characters`

**Mô tả:** Lấy danh sách tất cả nhân vật đã trích xuất (có cả avatar nếu đã tạo).

**Headers:**
```bash
lightrag-workspace: my_workspace
```

**Response:**
```json
{
  "characters": [
    {
      "name": "Tào Ngọc Tĩnh",
      "avatar_prompt": "Vietnamese teenage boy, 15 years old...",
      "roleplay_prompt": "Bạn là Tào Ngọc Tĩnh...",
      "description": "Thiếu niên 15 tuổi, nghi phạm chính...",
      "avatar_url": "https://oaidalleapiprodscus.blob.core.windows.net/..."
    }
  ],
  "workspace": "my_workspace"
}
```

**cURL Example:**
```bash
curl -X GET 'https://graph.8am.vn/characters' \
  -H 'lightrag-workspace: my_workspace'
```

**JavaScript Example:**
```javascript
async function getCharacters(workspace) {
  const response = await fetch('https://graph.8am.vn/characters', {
    headers: {
      'lightrag-workspace': workspace
    }
  });
  
  const data = await response.json();
  return data.characters;
}

// Sử dụng
const characters = await getCharacters('my_workspace');
characters.forEach(char => {
  console.log(`${char.name}: ${char.avatar_url ? '✅ Có avatar' : '❌ Chưa có avatar'}`);
});
```

**Python Example:**
```python
import requests

def get_characters(workspace):
    url = 'https://graph.8am.vn/characters'
    headers = {'lightrag-workspace': workspace}
    
    response = requests.get(url, headers=headers)
    result = response.json()
    
    return result['characters']

# Sử dụng
characters = get_characters('my_workspace')
for char in characters:
    status = '✅ Có avatar' if char['avatar_url'] else '❌ Chưa có avatar'
    print(f"{char['name']}: {status}")
```

---

### Bước 5️⃣ (BONUS): Lấy Nhân Vật Chính Từ Knowledge Graph

**Endpoint:** `GET /graphs/workspace/main-characters`

**Mô tả:** Lấy danh sách nhân vật chính theo số lượng kết nối (degree) trong graph.

**Headers:**
```bash
lightrag-workspace: my_workspace
```

**Query Parameters:**
- `max_nodes` (int, default: 15): Số lượng nhân vật tối đa
- `min_degree` (int, default: 5): Số kết nối tối thiểu
- `include_edges` (bool, default: false): Bao gồm relationships

**Response:**
```json
{
  "nodes": [
    {
      "id": "Tào Ngọc Tĩnh",
      "name": "Tào Ngọc Tĩnh",
      "entity_type": "person",
      "description": "Tào Ngọc Tĩnh is a 15-year-old boy...",
      "degree": 69,
      "rank": 1
    }
  ],
  "edges": [],
  "count": 15,
  "edge_count": 0,
  "filters": {
    "min_degree": 5,
    "max_nodes": 15
  },
  "workspace": "my_workspace"
}
```

**Performance:**
- Fast mode (no edges): **~0.3 seconds** ⚡
- With edges: **~0.4-3 seconds** 🚀

**cURL Example:**
```bash
curl -X GET 'https://graph.8am.vn/graphs/workspace/main-characters?max_nodes=10&min_degree=5' \
  -H 'lightrag-workspace: my_workspace'
```

---

## 🔄 Quy Trình Hoàn Chỉnh

### JavaScript/TypeScript Full Example

```javascript
class LightRAGClient {
  constructor(baseUrl, workspace) {
    this.baseUrl = baseUrl;
    this.workspace = workspace;
  }
  
  // 1. Upload sách
  async uploadBook(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch(`${this.baseUrl}/documents/upload/workspace`, {
      method: 'POST',
      headers: { 'lightrag-workspace': this.workspace },
      body: formData
    });
    
    return await response.json();
  }
  
  // 2. Trích xuất nhân vật
  async extractCharacters(generateImages = false) {
    const response = await fetch(`${this.baseUrl}/characters/auto-extract`, {
      method: 'POST',
      headers: {
        'lightrag-workspace': this.workspace,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ generate_images: generateImages })
    });
    
    return await response.json();
  }
  
  // 3. Tạo avatar cho nhân vật
  async generateAvatar(characterName) {
    const encodedName = encodeURIComponent(characterName);
    const response = await fetch(
      `${this.baseUrl}/characters/${encodedName}/generate-avatar`,
      {
        method: 'POST',
        headers: { 'lightrag-workspace': this.workspace }
      }
    );
    
    return await response.json();
  }
  
  // 4. Lấy danh sách nhân vật
  async getCharacters() {
    const response = await fetch(`${this.baseUrl}/characters`, {
      headers: { 'lightrag-workspace': this.workspace }
    });
    
    const data = await response.json();
    return data.characters;
  }
  
  // 5. Lấy nhân vật chính từ graph
  async getMainCharacters(maxNodes = 15, minDegree = 5, includeEdges = false) {
    const params = new URLSearchParams({
      max_nodes: maxNodes,
      min_degree: minDegree,
      include_edges: includeEdges
    });
    
    const response = await fetch(
      `${this.baseUrl}/graphs/workspace/main-characters?${params}`,
      {
        headers: { 'lightrag-workspace': this.workspace }
      }
    );
    
    return await response.json();
  }
}

// SỬ DỤNG
async function processBook() {
  const client = new LightRAGClient('https://graph.8am.vn', 'my_workspace');
  
  // Bước 1: Upload sách
  const fileInput = document.getElementById('book-file');
  const uploadResult = await client.uploadBook(fileInput.files[0]);
  console.log('✅ Upload thành công:', uploadResult.track_id);
  
  // Đợi xử lý (hoặc polling status)
  await new Promise(resolve => setTimeout(resolve, 60000)); // Đợi 60s
  
  // Bước 2: Trích xuất nhân vật
  const extractResult = await client.extractCharacters();
  console.log(`✅ Tìm thấy ${extractResult.characters.length} nhân vật`);
  
  // Bước 3: Tạo avatar cho từng nhân vật
  for (const char of extractResult.characters) {
    try {
      const avatarResult = await client.generateAvatar(char.name);
      console.log(`✅ Tạo avatar cho ${char.name}: ${avatarResult.avatar_url}`);
    } catch (error) {
      console.error(`❌ Lỗi tạo avatar cho ${char.name}:`, error);
    }
  }
  
  // Bước 4: Lấy danh sách đầy đủ với avatar
  const characters = await client.getCharacters();
  console.log('✅ Danh sách nhân vật:', characters);
  
  // Hiển thị trong UI
  displayCharacters(characters);
}

function displayCharacters(characters) {
  const container = document.getElementById('characters-container');
  
  characters.forEach(char => {
    const card = document.createElement('div');
    card.className = 'character-card';
    card.innerHTML = `
      <img src="${char.avatar_url || 'default-avatar.png'}" alt="${char.name}">
      <h3>${char.name}</h3>
      <p>${char.description}</p>
    `;
    container.appendChild(card);
  });
}
```

---

### Python Full Example

```python
import requests
import time
from urllib.parse import quote

class LightRAGClient:
    def __init__(self, base_url, workspace):
        self.base_url = base_url
        self.workspace = workspace
        self.headers = {'lightrag-workspace': workspace}
    
    def upload_book(self, file_path):
        """Upload sách"""
        url = f'{self.base_url}/documents/upload/workspace'
        
        with open(file_path, 'rb') as f:
            files = {'file': f}
            response = requests.post(url, headers=self.headers, files=files)
        
        return response.json()
    
    def extract_characters(self, generate_images=False):
        """Trích xuất nhân vật"""
        url = f'{self.base_url}/characters/auto-extract'
        headers = {**self.headers, 'Content-Type': 'application/json'}
        data = {'generate_images': generate_images}
        
        response = requests.post(url, headers=headers, json=data)
        return response.json()
    
    def generate_avatar(self, character_name):
        """Tạo avatar cho nhân vật"""
        encoded_name = quote(character_name)
        url = f'{self.base_url}/characters/{encoded_name}/generate-avatar'
        
        response = requests.post(url, headers=self.headers)
        return response.json()
    
    def get_characters(self):
        """Lấy danh sách nhân vật"""
        url = f'{self.base_url}/characters'
        response = requests.get(url, headers=self.headers)
        
        data = response.json()
        return data['characters']
    
    def get_main_characters(self, max_nodes=15, min_degree=5, include_edges=False):
        """Lấy nhân vật chính từ graph"""
        url = f'{self.base_url}/graphs/workspace/main-characters'
        params = {
            'max_nodes': max_nodes,
            'min_degree': min_degree,
            'include_edges': include_edges
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        return response.json()


# SỬ DỤNG
def process_book(file_path, workspace):
    client = LightRAGClient('https://graph.8am.vn', workspace)
    
    # Bước 1: Upload sách
    print("📤 Đang upload sách...")
    upload_result = client.upload_book(file_path)
    print(f"✅ Upload thành công! Track ID: {upload_result['track_id']}")
    
    # Đợi xử lý (hoặc polling status)
    print("⏳ Đang xử lý sách (đợi 60s)...")
    time.sleep(60)
    
    # Bước 2: Trích xuất nhân vật
    print("🔍 Đang trích xuất nhân vật...")
    extract_result = client.extract_characters()
    print(f"✅ Tìm thấy {len(extract_result['characters'])} nhân vật:")
    for char in extract_result['characters']:
        print(f"  - {char['name']}: {char['description']}")
    
    # Bước 3: Tạo avatar cho từng nhân vật
    print("\n🎨 Đang tạo avatar...")
    for char in extract_result['characters']:
        try:
            avatar_result = client.generate_avatar(char['name'])
            print(f"✅ {char['name']}: {avatar_result['avatar_url'][:50]}...")
        except Exception as e:
            print(f"❌ Lỗi tạo avatar cho {char['name']}: {e}")
    
    # Bước 4: Lấy danh sách đầy đủ
    print("\n📋 Danh sách nhân vật cuối cùng:")
    characters = client.get_characters()
    for char in characters:
        status = '✅ Có avatar' if char['avatar_url'] else '❌ Chưa có avatar'
        print(f"  {char['name']}: {status}")
    
    return characters

# Chạy
if __name__ == '__main__':
    characters = process_book('my_book.pdf', 'my_workspace')
    print(f"\n🎉 Hoàn thành! Có {len(characters)} nhân vật.")
```

---

## ⚠️ Xử Lý Lỗi

### Common Error Codes

| Status Code | Ý Nghĩa | Giải Pháp |
|-------------|---------|-----------|
| 400 | Bad Request | Kiểm tra format request, file type |
| 404 | Not Found | Nhân vật không tồn tại |
| 409 | Conflict | File đã tồn tại (duplicated) |
| 500 | Server Error | Kiểm tra logs, thử lại |

### Error Handling Example

```javascript
async function safeGenerateAvatar(characterName, workspace) {
  try {
    const result = await generateAvatar(characterName, workspace);
    return result.avatar_url;
  } catch (error) {
    if (error.response) {
      switch (error.response.status) {
        case 404:
          console.error('Nhân vật không tồn tại');
          break;
        case 500:
          console.error('Lỗi server, thử lại sau');
          break;
        default:
          console.error('Lỗi không xác định:', error.message);
      }
    } else {
      console.error('Lỗi kết nối:', error.message);
    }
    return null;
  }
}
```

---

## 💡 Best Practices

### 1. **Đợi Xử Lý Hoàn Tất**
Upload file cần thời gian xử lý (30-120s tùy kích thước). Đợi hoặc polling status trước khi extract characters.

### 2. **Rate Limiting cho Avatar Generation**
DALL-E 3 có giới hạn rate. Tạo avatar lần lượt với delay:
```javascript
for (const char of characters) {
  await generateAvatar(char.name, workspace);
  await sleep(2000); // Đợi 2s giữa các request
}
```

### 3. **Cache Avatar URLs**
Lưu avatar URLs vào database/localStorage để tránh gọi DALL-E lại.

### 4. **Handle Duplicates**
Kiểm tra status `duplicated` khi upload để tránh upload lại file.

### 5. **URL Encoding**
Luôn encode tên nhân vật có ký tự đặc biệt:
```javascript
const encodedName = encodeURIComponent('Tào Ngọc Tĩnh');
```

---

## 📊 Performance Tips

### Upload Documents
- **Kích thước tối ưu:** < 10MB
- **Thời gian xử lý:** 30-120s tùy kích thước
- **Tip:** Upload file nhỏ hơn bằng cách chia nhỏ

### Extract Characters
- **Thời gian:** 5-15s
- **Tip:** Sử dụng `only_need_context=True` để nhanh hơn

### Generate Avatar
- **Thời gian:** 10-30s/avatar
- **Cost:** ~$0.04/image (DALL-E 3 standard)
- **Tip:** Tạo batch với delay để tránh rate limit

### Get Main Characters
- **Fast mode:** 0.3s (650x faster!)
- **With edges:** 0.4-3s
- **Tip:** Mặc định dùng fast mode, chỉ fetch edges khi cần

---

## 🔗 Related Endpoints

### Query Documents
```bash
POST /query/workspace
```

### Delete Character
```bash
DELETE /characters/{character_name}
```

### Generate All Avatars
```bash
POST /characters/generate-all-avatars
```

---

## 📝 Environment Variables

Cần thiết lập trong `.env`:

```bash
# OpenAI API (cho DALL-E 3)
OPENAI_API_KEY=sk-proj-...

# PostgreSQL (lưu characters)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=lightrag_user
POSTGRES_PASSWORD=your_password
POSTGRES_DATABASE=lightrag_db

# Server Config
HOST=0.0.0.0
PORT=8503
```

---

## 🎯 Complete Workflow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                   LIGHTRAG API WORKFLOW                      │
└─────────────────────────────────────────────────────────────┘

1. UPLOAD SÁCH
   │
   ├─> POST /documents/upload/workspace
   │   └─> Response: { track_id, status: "success" }
   │
   ├─> Đợi xử lý: 30-120s (hoặc polling)
   │
   └─> ✅ Knowledge Graph được tạo

2. TRÍCH XUẤT NHÂN VẬT
   │
   ├─> POST /characters/auto-extract
   │   └─> LLM phân tích Knowledge Graph
   │   └─> Response: { characters: [...] }
   │
   └─> ✅ Danh sách nhân vật với prompts

3. TẠO AVATAR
   │
   ├─> POST /characters/{name}/generate-avatar
   │   └─> Gọi DALL-E 3 API
   │   └─> Response: { avatar_url }
   │
   └─> ✅ Avatar URL được lưu

4. LẤY KẾT QUẢ
   │
   ├─> GET /characters
   │   └─> Response: { characters: [...] }
   │
   └─> ✅ Hiển thị nhân vật + avatar

BONUS: GET MAIN CHARACTERS BY DEGREE
   │
   ├─> GET /graphs/workspace/main-characters
   │   └─> Response: { nodes, edges, count }
   │
   └─> ✅ Nhân vật theo số kết nối (0.3s)
```

---

## 📞 Support

**Issues:** [GitHub Issues](https://github.com/your-repo/issues)  
**Documentation:** [Full API Docs](./MAIN_CHARACTERS_API.md)  
**Performance Guide:** [Optimization Guide](./OPTIMIZATION_GUIDE.md)

---

## ✅ Checklist Sử Dụng

- [ ] Cài đặt `OPENAI_API_KEY` trong `.env`
- [ ] Tạo workspace (hoặc dùng `__default__`)
- [ ] Upload tài liệu
- [ ] Đợi xử lý hoàn tất (30-120s)
- [ ] Trích xuất nhân vật
- [ ] Tạo avatar cho nhân vật
- [ ] Lấy danh sách nhân vật với avatar
- [ ] Hiển thị trong UI

---

**Last Updated:** January 27, 2026  
**API Version:** v1  
**Status:** ✅ Production Ready
