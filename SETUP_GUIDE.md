# LightRAG Setup Guide - PostgreSQL + Apache AGE

Hướng dẫn cài đặt LightRAG với PostgreSQL làm backend duy nhất cho tất cả storage.

## 📋 Tổng quan Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     LightRAG Server                         │
│                    (Port 8503)                              │
├─────────────────────────────────────────────────────────────┤
│  LLM: OpenAI/Ollama    │  Embedding: Ollama (bge-m3)       │
├─────────────────────────────────────────────────────────────┤
│                    PostgreSQL 16                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  KV Storage  │  │Vector Storage│  │Graph Storage │      │
│  │  (PGKVStorage)│  │(PGVectorStorage)│(PGGraphStorage)│   │
│  │              │  │  + pgvector  │  │ + Apache AGE │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

## 🗄️ PostgreSQL Tables

| Storage Type | Namespace | PostgreSQL Table |
|-------------|-----------|------------------|
| LLM Response Cache | `llm_response_cache` | `LIGHTRAG_LLM_CACHE` |
| Full Documents | `full_docs` | `LIGHTRAG_DOC_FULL` |
| Text Chunks | `text_chunks` | `LIGHTRAG_DOC_CHUNKS` |
| Full Entities | `full_entities` | `LIGHTRAG_FULL_ENTITIES` |
| Full Relations | `full_relations` | `LIGHTRAG_FULL_RELATIONS` |
| Entity Chunks | `entity_chunks` | `LIGHTRAG_ENTITY_CHUNKS` |
| Relation Chunks | `relation_chunks` | `LIGHTRAG_RELATION_CHUNKS` |
| Doc Status | `doc_status` | `LIGHTRAG_DOC_STATUS` |
| Vector - Entities | `entities` | `LIGHTRAG_VDB_ENTITY` |
| Vector - Relations | `relationships` | `LIGHTRAG_VDB_RELATION` |
| Vector - Chunks | `chunks` | `LIGHTRAG_VDB_CHUNKS` |
| Graph | `chunk_entity_relation` | AGE graph `chunk_entity_relation` |

---

## 🚀 Cài đặt

### 1. Cài đặt PostgreSQL 16

```bash
sudo apt update
sudo apt install -y postgresql-16 postgresql-client-16
```

### 2. Cài đặt pgvector extension

```bash
sudo apt install -y postgresql-16-pgvector
```

### 3. Cài đặt Apache AGE extension

```bash
# Cài pre-requisites
sudo apt-get install -y build-essential libreadline-dev zlib1g-dev flex bison

# Cài AGE từ apt (đơn giản nhất)
sudo apt-get install -y postgresql-16-age
```

### 4. Tạo Database và User

```bash
# Đăng nhập PostgreSQL
sudo -u postgres psql

# Tạo user
CREATE USER lightrag_user WITH PASSWORD 'your_strong_password';

# Tạo database
CREATE DATABASE lightrag_db OWNER lightrag_user;

# Thoát
\q
```

### 5. Enable Extensions

```bash
# Kết nối vào database với quyền postgres
sudo -u postgres psql -d lightrag_db

# Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

# Enable Apache AGE
CREATE EXTENSION IF NOT EXISTS age;
LOAD 'age';
SET search_path = ag_catalog, "$user", public;

# Thoát
\q
```

### 6. Grant quyền AGE cho user

```bash
sudo -u postgres psql -d lightrag_db -c "
GRANT USAGE ON SCHEMA ag_catalog TO lightrag_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA ag_catalog TO lightrag_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA ag_catalog TO lightrag_user;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA ag_catalog TO lightrag_user;
"

# Set search_path mặc định cho user
sudo -u postgres psql -d lightrag_db -c "
ALTER ROLE lightrag_user SET search_path = ag_catalog, '\$user', public;
"
```

### 7. Kiểm tra kết nối

```bash
psql -U lightrag_user -d lightrag_db -c "SELECT 1;"
```

---

## ⚙️ Cấu hình .env

### Storage Configuration (bắt buộc)

```env
# PostgreSQL Storage (tất cả dùng PostgreSQL)
LIGHTRAG_KV_STORAGE=PGKVStorage
LIGHTRAG_DOC_STATUS_STORAGE=PGDocStatusStorage
LIGHTRAG_GRAPH_STORAGE=PGGraphStorage
LIGHTRAG_VECTOR_STORAGE=PGVectorStorage

# PostgreSQL Connection
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_USER=lightrag_user
POSTGRES_PASSWORD='your_strong_password'
POSTGRES_DATABASE=lightrag_db
POSTGRES_MAX_CONNECTIONS=12

# Vector Index Type
POSTGRES_VECTOR_INDEX_TYPE=HNSW
POSTGRES_HNSW_M=16
POSTGRES_HNSW_EF=200
```

### LLM Configuration

```env
# OpenAI
LLM_BINDING=openai
LLM_MODEL=gpt-4o-mini
LLM_BINDING_HOST=https://api.openai.com/v1
LLM_BINDING_API_KEY=sk-xxx

# Hoặc Ollama
# LLM_BINDING=ollama
# LLM_MODEL=qwen2.5:7b
# LLM_BINDING_HOST=http://localhost:11434
```

### Embedding Configuration

```env
# Ollama Embedding (khuyến nghị)
EMBEDDING_BINDING=ollama
EMBEDDING_MODEL=bge-m3:latest
EMBEDDING_DIM=1024
EMBEDDING_BINDING_HOST=http://localhost:11434
OLLAMA_EMBEDDING_NUM_CTX=8192
```

### Cache Configuration

```env
# Enable LLM response caching
ENABLE_LLM_CACHE=true
ENABLE_LLM_CACHE_FOR_EXTRACT=true
```

---

## 🏃 Khởi động Server

```bash
cd /home/inres/Desktop/Hung/LightRAG
source .venv/bin/activate
lightrag-server
```

Server sẽ chạy tại:
- **WebUI**: http://localhost:8503
- **API Docs**: http://localhost:8503/docs

---

## 🧹 Quản lý Data

### Xóa LLM Cache

```sql
psql -U lightrag_user -d lightrag_db -c "TRUNCATE TABLE lightrag_llm_cache;"
```

### Xóa tất cả dữ liệu (Reset hoàn toàn)

```sql
psql -U lightrag_user -d lightrag_db -c "
TRUNCATE TABLE 
    lightrag_doc_full, 
    lightrag_doc_chunks, 
    lightrag_vdb_chunks, 
    lightrag_vdb_entity, 
    lightrag_vdb_relation, 
    lightrag_llm_cache,
    lightrag_doc_status, 
    lightrag_full_entities, 
    lightrag_full_relations,
    lightrag_entity_chunks, 
    lightrag_relation_chunks 
CASCADE;
"
```

### Xóa Graph (Apache AGE)

```sql
psql -U lightrag_user -d lightrag_db -c "
SELECT drop_graph('chunk_entity_relation', true);
"
```

### Kiểm tra số lượng records

```sql
psql -U lightrag_user -d lightrag_db -c "
SELECT 
    'Documents' as type, COUNT(*) FROM lightrag_doc_full
UNION ALL SELECT 
    'Chunks', COUNT(*) FROM lightrag_doc_chunks
UNION ALL SELECT 
    'Entities', COUNT(*) FROM lightrag_full_entities
UNION ALL SELECT 
    'Relations', COUNT(*) FROM lightrag_full_relations
UNION ALL SELECT 
    'LLM Cache', COUNT(*) FROM lightrag_llm_cache;
"
```

---

## 🔀 Multi-Workspace (Isolation)

Để chạy nhiều domain riêng biệt, sử dụng `WORKSPACE` environment variable:

```bash
# Domain 1
WORKSPACE=domain1 lightrag-server --port 8501

# Domain 2  
WORKSPACE=domain2 lightrag-server --port 8502
```

Hoặc trong `.env`:

```env
WORKSPACE=my_workspace
```

---

## 🐛 Troubleshooting

### Lỗi: "function create_graph(unknown) does not exist"

AGE extension chưa được enable hoặc user chưa có quyền:

```bash
# Enable AGE
sudo -u postgres psql -d lightrag_db -c "CREATE EXTENSION IF NOT EXISTS age;"

# Grant quyền
sudo -u postgres psql -d lightrag_db -c "
GRANT USAGE ON SCHEMA ag_catalog TO lightrag_user;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA ag_catalog TO lightrag_user;
ALTER ROLE lightrag_user SET search_path = ag_catalog, '\$user', public;
"
```

### Lỗi: "extension age is not available"

Cần cài Apache AGE package:

```bash
sudo apt-get install -y postgresql-16-age
```

### Lỗi: Connection refused

Kiểm tra PostgreSQL đang chạy:

```bash
sudo systemctl status postgresql
sudo systemctl start postgresql
```

### Lỗi: Authentication failed

Kiểm tra password trong `.env` và pg_hba.conf:

```bash
sudo nano /etc/postgresql/16/main/pg_hba.conf
# Thêm dòng: local all lightrag_user md5
sudo systemctl reload postgresql
```

---

## 📚 Tài liệu tham khảo

- [LightRAG Documentation](https://github.com/HKUDS/LightRAG)
- [Apache AGE](https://github.com/apache/age)
- [pgvector](https://github.com/pgvector/pgvector)
- [PostgreSQL 16](https://www.postgresql.org/docs/16/)

---

*Cập nhật: December 15, 2025*
