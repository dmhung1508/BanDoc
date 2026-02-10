# Main Characters API - Filter nhân vật chính

Hướng dẫn sử dụng API và script để lấy **nhân vật chính** kèm **mối quan hệ** giữa họ.

## 🎯 Tính năng

- ✅ Lọc chỉ nhân vật chính (PERSON entities)
- ✅ Dựa trên số mối quan hệ (degree) để xác định tầm quan trọng  
- ✅ Trả về graph structure: nodes + edges
- ✅ Hỗ trợ cả API endpoint và Python/JavaScript script

---

## 📡 API Endpoint (Sau khi deploy)

### **GET /graphs/workspace/main-characters**

**Request:**
```bash
curl 'https://graph.8am.vn/graphs/workspace/main-characters?max_nodes=15&min_degree=5' \
  -H 'authorization: Bearer YOUR_TOKEN' \
  -H 'lightrag-workspace: YOUR_WORKSPACE'
```

**Parameters:**
- `max_nodes` (int): Số nhân vật tối đa (default: 15, max: 50)
- `min_degree` (int): Số mối quan hệ tối thiểu (default: 5, max: 50)

**Response:**
```json
{
  "nodes": [
    {
      "id": "Tào Ngọc Tĩnh",
      "name": "Tào Ngọc Tĩnh",
      "entity_type": "person",
      "description": "Tào Ngọc Tĩnh is a 15-year-old boy...",
      "degree": 82,
      "rank": 1
    }
  ],
  "edges": [
    {
      "source": "Lị Lị",
      "target": "Narrator",
      "description": "",
      "keywords": "",
      "weight": 1.0
    }
  ],
  "count": 15,
  "edge_count": 20,
  "filters": {
    "min_degree": 5,
    "max_nodes": 15
  },
  "workspace": "your-workspace"
}
```

---

## 🐍 Python Script (Dùng ngay)

```bash
cd /home/inres/Desktop/Hung/LightRAG
python3 filter_main_characters.py
```

**Custom parameters:**
```python
from filter_main_characters import get_main_characters

result = get_main_characters(
    workspace='your-workspace',
    token='your-token',
    max_characters=15,  # Số nhân vật tối đa
    min_degree=5        # Số mối quan hệ tối thiểu
)

print(f"Characters: {result['count']}")
print(f"Relationships: {result['edge_count']}")

# Access nodes
for char in result['nodes']:
    print(f"{char['rank']}. {char['name']} ({char['degree']} connections)")

# Access edges
for edge in result['edges']:
    print(f"{edge['source']} ⟷ {edge['target']}")
```

**Output saved to:** `main_characters_graph.json`

---

## 🌐 JavaScript/Frontend

```javascript
// Import script
import { getMainCharacters } from './filter_main_characters.js';

// Or include in HTML
<script src="filter_main_characters.js"></script>

// Usage
const result = await getMainCharacters({
  workspace: 'your-workspace',
  token: 'your-token',
  maxCharacters: 15,
  minDegree: 5
});

console.log(`Found ${result.count} characters`);
console.log(`Found ${result.edge_count} relationships`);

// Visualize with D3.js, Cytoscape.js, etc.
const graph = {
  nodes: result.nodes,
  links: result.edges
};
```

---

## ⚙️ Parameters Explained

### `max_nodes` / `max_characters`
Số lượng nhân vật tối đa muốn lấy.

- **10-15**: Lấy nhân vật chính core
- **20-30**: Bao gồm cả nhân vật phụ quan trọng
- **50+**: Lấy hầu hết nhân vật

### `min_degree`
Số mối quan hệ tối thiểu để được coi là "nhân vật chính".

- **min_degree=3**: Nhân vật có ít nhất 3 mối quan hệ
- **min_degree=5**: Chỉ nhân vật quan trọng (recommended)
- **min_degree=10**: Chỉ nhân vật rất quan trọng
- **min_degree=20**: Top 5-7 nhân vật chủ đạo

---

## 📊 Example Results

**Với workspace "Ghi Chép Pháp Y 4":**

```
max_characters=15, min_degree=5

✅ 15 main characters, 20 relationships

Top characters by importance:
1. Tào Ngọc Tĩnh (82 connections)
2. Dương Lợi Binh (66 connections)
3. Ngô Thắng (52 connections)
4. Hoàng Mộng Oánh (58 connections)
5. Lý Xuân Giang (42 connections)
...

Relationships:
- Lị Lị ⟷ Trần Hạo
- Lâm Chí Bân ⟷ Lị Lị  
- Dương Lợi Binh ⟷ Lâm Chí Bân
- Ngô Thắng ⟷ Trần Yến
...
```

---

## 🚀 Deployment

### Deploy API endpoint:
```bash
# Restart LightRAG API server
cd /home/inres/Desktop/Hung/LightRAG
# Restart gunicorn or uvicorn
```

### Test endpoint:
```bash
curl 'https://graph.8am.vn/graphs/workspace/main-characters?max_nodes=10&min_degree=5' \
  -H 'authorization: Bearer YOUR_TOKEN' \
  -H 'lightrag-workspace: YOUR_WORKSPACE'
```

---

## 📝 Files

- **`filter_main_characters.py`**: Python script (standalone)
- **`filter_main_characters.js`**: JavaScript module (browser/Node.js)
- **`lightrag/api/routers/multi_workspace_graph_routes.py`**: API endpoint definition
- **`main_characters_graph.json`**: Output file (generated after running script)

---

## 💡 Use Cases

### 1. Graph Visualization
```javascript
// Use with D3.js
const simulation = d3.forceSimulation(result.nodes)
  .force("link", d3.forceLink(result.edges))
  .force("charge", d3.forceManyBody())
  .force("center", d3.forceCenter(width / 2, height / 2));
```

### 2. Character Analysis
```python
# Find most important character
top_char = max(result['nodes'], key=lambda x: x['degree'])
print(f"Most important: {top_char['name']} ({top_char['degree']} connections)")

# Find relationships
def get_relationships(character_name):
    return [e for e in result['edges'] 
            if e['source'] == character_name or e['target'] == character_name]
```

### 3. Export to Neo4j/Gephi
```python
import json

# Export for Gephi (CSV)
with open('nodes.csv', 'w') as f:
    f.write('Id,Label,Degree\n')
    for node in result['nodes']:
        f.write(f"{node['id']},{node['name']},{node['degree']}\n")

with open('edges.csv', 'w') as f:
    f.write('Source,Target,Weight\n')
    for edge in result['edges']:
        f.write(f"{edge['source']},{edge['target']},{edge['weight']}\n")
```

---

## 🔧 Troubleshooting

**Problem: 0 edges returned**
- Các nhân vật thuộc các câu chuyện khác nhau (không có mối quan hệ chung)
- Giảm `min_degree` để lấy nhiều nhân vật hơn
- Tăng `max_nodes` để tăng khả năng có edges

**Problem: Too slow**
- Giảm `max_characters` xuống 10-15
- Tăng `min_degree` để filter sớm hơn

**Problem: API endpoint 404**
- Server chưa restart sau khi update code
- Check xem file `multi_workspace_graph_routes.py` đã được load

---

## 📚 Related APIs

- `GET /graphs/workspace/persons` - Chỉ lấy danh sách nhân vật (không có edges)
- `GET /graphs/workspace/by-type?entity_type=PERSON` - Lọc theo type
- `GET /graph/label/popular/workspace` - Lấy popular entities
- `GET /graphs/workspace?label=X` - Lấy subgraph của 1 entity

---

## ✨ Next Steps

1. ✅ Đã tạo Python script hoạt động
2. ✅ Đã tạo JavaScript version  
3. ✅ Đã thêm API endpoint
4. ⏳ Deploy lên server production
5. ⏳ Tích hợp vào frontend UI

---

**Author:** OpenCode AI Assistant  
**Date:** 2026-01-26  
**Version:** 1.0
