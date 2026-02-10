# LightRAG API Usage Guide

## 🎯 How to Access Characters from Different Workspaces

### ❌ **WRONG - This Won't Work:**

```bash
# Query parameter does NOT work
curl "http://localhost:8503/characters?workspace=my_workspace"
# Returns: {"characters": [], "workspace": "__default__"}
```

### ✅ **CORRECT - Use HTTP Header:**

```bash
# Use LIGHTRAG-WORKSPACE header
curl -H "LIGHTRAG-WORKSPACE: ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml9rwh5y" \
  "http://localhost:8503/characters"
```

---

## 📚 **Complete API Examples**

### 1. **List All Characters in a Workspace**

```bash
curl -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/characters
```

**Response:**
```json
{
  "characters": [
    {
      "name": "Bác sĩ pháp y Dư",
      "avatar_prompt": "A realistic portrait photograph of...",
      "roleplay_prompt": "Bạn là Bác sĩ pháp y Dư...",
      "description": "Bác sĩ pháp y Dư là chuyên gia giàu kinh nghiệm...",
      "avatar_url": "/avatars/workspace_id/Bác_sĩ_pháp_y_Dư.png"
    }
  ],
  "workspace": "your_workspace_id"
}
```

---

### 2. **Auto-Extract Characters from Documents**

```bash
curl -X POST \
  -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  -H "Content-Type: application/json" \
  -d '{"generate_images": true}' \
  http://localhost:8503/characters/auto-extract
```

**Parameters:**
- `generate_images`: `true` to generate avatars, `false` to skip

**Response:**
```json
{
  "characters": [
    {
      "name": "Character Name",
      "avatar_url": "/avatars/workspace_id/Character_Name.png",
      ...
    }
  ],
  "workspace": "your_workspace_id"
}
```

---

### 3. **Get Single Character Details**

```bash
curl -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/characters/Lị%20Lị
```

**Note:** URL-encode character name (spaces → `%20`)

---

### 4. **Generate Avatar for Specific Character**

```bash
curl -X POST \
  -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/characters/Lị%20Lị/generate-avatar
```

---

### 5. **Generate Avatars for All Characters**

```bash
curl -X POST \
  -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/characters/generate-all-avatars
```

---

### 6. **Query Knowledge Graph**

```bash
curl -X POST \
  -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Tóm tắt nhân vật chính trong truyện",
    "mode": "hybrid"
  }' \
  http://localhost:8503/query
```

**Query Modes:**
- `naive`: Vector similarity only
- `local`: Entity-based retrieval
- `global`: Full graph traversal
- `hybrid`: Combined approach (recommended)

---

### 7. **List All Workspaces**

```bash
curl http://localhost:8503/workspaces
```

**Response:**
```json
{
  "workspaces": [
    {
      "name": "ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml9rwh5y",
      "description": "Forensic medicine book",
      "document_count": 1,
      "entity_count": 804,
      "last_used": "2026-02-05T18:13:33"
    }
  ]
}
```

---

### 8. **Upload Document to Workspace**

```bash
curl -X POST \
  -F "file=@/path/to/document.pdf" \
  -F "file_name=document.pdf" \
  http://localhost:8503/workspaces/my_workspace_id/upload
```

**Supported Formats:**
- PDF, DOCX, TXT
- HTML, MD
- EPUB, MOBI

---

### 9. **Get Document Processing Status**

```bash
curl -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/documents
```

**Response:**
```json
{
  "documents": [
    {
      "id": "doc-123",
      "file_path": "document.pdf",
      "status": "processed",
      "chunks_count": 74,
      "created_at": "2026-02-05T18:13:33"
    }
  ]
}
```

---

### 10. **Get Knowledge Graph Statistics**

```bash
curl -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/graphs/workspace/stats
```

**Response:**
```json
{
  "entities": 804,
  "relations": 1523,
  "chunks": 74,
  "top_entities": [
    {"name": "Lị Lị", "connections": 45},
    {"name": "Bác sĩ pháp y Dư", "connections": 32}
  ]
}
```

---

## 🔑 **Authentication (If Enabled)**

If `LIGHTRAG_API_KEY` is set in `.env`:

```bash
curl -H "X-API-Key: your-api-key-here" \
  -H "LIGHTRAG-WORKSPACE: your_workspace_id" \
  http://localhost:8503/characters
```

---

## 🌐 **WebUI Access**

Open browser: http://localhost:8503

**Features:**
- Upload documents via drag & drop
- View knowledge graph visualization
- Chat with your documents
- Generate character avatars
- Explore entities and relationships

---

## 📝 **Important Notes**

### **Workspace Header is REQUIRED for:**
- `/characters` endpoints
- `/characters/auto-extract`
- `/characters/{name}/*`
- `/query` (document chat)
- `/documents` (list documents)
- `/graphs/*` (knowledge graph)

### **Workspace Header is OPTIONAL for:**
- `/workspaces` (list all)
- `/health` (server status)
- Upload endpoints (workspace in URL path)

### **Finding Your Workspace ID:**

1. **From upload response:**
   ```json
   {"workspace": "your_workspace_id_ml9rwh5y"}
   ```

2. **From WebUI URL:**
   ```
   http://localhost:8503/#/workspace/your_workspace_id_ml9rwh5y
   ```

3. **From API:**
   ```bash
   curl http://localhost:8503/workspaces | python3 -m json.tool
   ```

---

## 🔍 **Troubleshooting**

### **Problem: Characters endpoint returns empty array**

```json
{"characters": [], "workspace": "__default__"}
```

**Solution:** Add `LIGHTRAG-WORKSPACE` header with correct workspace ID

---

### **Problem: 404 Not Found**

**Common causes:**
1. Wrong endpoint URL
2. Missing URL encoding (use `%20` for spaces)
3. Server not running (check `http://localhost:8503/health`)

---

### **Problem: No entities extracted**

**Check:**
1. Document uploaded successfully
2. Processing status = "processed"
3. No errors in server logs: `tail -f lightrag_server.log`

---

## 📊 **Example: Complete Workflow**

```bash
# 1. Create workspace and upload document
curl -X POST \
  -F "file=@my_book.pdf" \
  http://localhost:8503/workspaces/my_book_workspace/upload

# 2. Wait for processing (check status)
curl -H "LIGHTRAG-WORKSPACE: my_book_workspace" \
  http://localhost:8503/documents

# 3. Auto-extract characters with avatars
curl -X POST \
  -H "LIGHTRAG-WORKSPACE: my_book_workspace" \
  -H "Content-Type: application/json" \
  -d '{"generate_images": true}' \
  http://localhost:8503/characters/auto-extract

# 4. List all characters
curl -H "LIGHTRAG-WORKSPACE: my_book_workspace" \
  http://localhost:8503/characters

# 5. Query knowledge graph
curl -X POST \
  -H "LIGHTRAG-WORKSPACE: my_book_workspace" \
  -H "Content-Type: application/json" \
  -d '{"query": "Nhân vật chính là ai?", "mode": "hybrid"}' \
  http://localhost:8503/query
```

---

## 🛠️ **API Documentation**

Full OpenAPI documentation: http://localhost:8503/docs

Interactive testing: http://localhost:8503/redoc

---

**Last Updated:** February 6, 2026  
**Server Version:** 1.4.9.9  
**API Version:** 0259
