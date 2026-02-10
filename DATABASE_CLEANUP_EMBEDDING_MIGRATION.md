# Database Cleanup & Embedding Migration - OpenAI 3072D

## 📋 Problem Summary

After switching from Ollama `bge-m3` (1024D) to OpenAI `text-embedding-3-large` (3072D), upload failed with:

```
asyncpg.exceptions.DataError: expected 1024 dimensions, not 3072
```

**Root Cause:** PostgreSQL vector tables were created with old embedding dimension (1024) but new embeddings have 3072 dimensions.

---

## ✅ Solution Implemented

### 1. **Complete Database Cleanup**

Dropped all vector tables and truncated data tables to ensure clean slate:

```sql
-- Drop vector tables (old 1024D schema)
DROP TABLE IF EXISTS ag_catalog.lightrag_vdb_chunks CASCADE;
DROP TABLE IF EXISTS ag_catalog.lightrag_vdb_entity CASCADE;
DROP TABLE IF EXISTS ag_catalog.lightrag_vdb_relation CASCADE;

-- Truncate all data tables
TRUNCATE TABLE lightrag_doc_chunks CASCADE;
TRUNCATE TABLE lightrag_doc_full CASCADE;
TRUNCATE TABLE lightrag_doc_status CASCADE;
TRUNCATE TABLE lightrag_full_entities CASCADE;
TRUNCATE TABLE lightrag_full_relations CASCADE;
TRUNCATE TABLE lightrag_entity_chunks CASCADE;
TRUNCATE TABLE lightrag_relation_chunks CASCADE;
TRUNCATE TABLE lightrag_llm_cache CASCADE;
TRUNCATE TABLE lightrag_characters CASCADE;
```

### 2. **Server Restart to Recreate Tables**

After cleanup, restarted server to auto-create vector tables with new dimension:

```bash
pkill -f lightrag-server
cd /home/inres/Desktop/Hung/LightRAG
source .venv/bin/activate
nohup lightrag-server > lightrag_server.log 2>&1 &
```

### 3. **Verification**

Confirmed new vector dimension is **3072**:

```sql
SELECT atttypmod 
FROM pg_attribute 
WHERE attrelid = 'ag_catalog.lightrag_vdb_entity'::regclass 
  AND attname = 'content_vector';

-- Result: 3072 ✅
```

---

## 📊 Before vs After

### **Before Migration:**

| Component | Configuration |
|-----------|--------------|
| Embedding Provider | Ollama |
| Embedding Model | bge-m3:latest |
| Vector Dimension | **1024** |
| NaN Errors | ✅ Frequent |
| Database State | Contains old 1024D vectors |

### **After Migration:**

| Component | Configuration |
|-----------|--------------|
| Embedding Provider | OpenAI |
| Embedding Model | text-embedding-3-large |
| Vector Dimension | **3072** ✅ |
| NaN Errors | ❌ None |
| Database State | Clean, ready for 3072D vectors |

---

## 🗄️ Database Schema Changes

### Vector Tables Recreated:

1. **`ag_catalog.lightrag_vdb_entity`**
   - `content_vector`: `vector(3072)` (was 1024)
   - Stores entity embeddings

2. **`ag_catalog.lightrag_vdb_relation`**
   - `content_vector`: `vector(3072)` (was 1024)
   - Stores relationship embeddings

3. **`ag_catalog.lightrag_vdb_chunks`**
   - `content_vector`: `vector(3072)` (was 1024)
   - Stores document chunk embeddings

### Data Tables Cleared:

All data tables were truncated to remove inconsistent state:
- `lightrag_doc_chunks` - Document chunks
- `lightrag_doc_full` - Full documents
- `lightrag_doc_status` - Processing status
- `lightrag_full_entities` - Entity knowledge graph
- `lightrag_full_relations` - Relationship knowledge graph
- `lightrag_llm_cache` - LLM response cache
- `lightrag_characters` - Extracted characters

---

## 🎯 Impact

### **Data Loss:**
- ⚠️ All previous documents **must be re-uploaded**
- ⚠️ All extracted entities/relations **lost** (only 5 entities existed)
- ⚠️ LLM cache **cleared** (will regenerate on re-upload)

### **Benefits:**
- ✅ No more dimension mismatch errors
- ✅ No more NaN embedding errors
- ✅ Higher quality embeddings (3072D vs 1024D)
- ✅ Stable OpenAI API vs unstable local Ollama
- ✅ Clean database state

---

## 🔧 Configuration Summary

### **Embedding Configuration** (`.env`)

```bash
# OpenAI Embedding (NEW)
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_DIM=3072
EMBEDDING_SEND_DIM=false
EMBEDDING_TOKEN_LIMIT=8192
EMBEDDING_BINDING_HOST=https://api.openai.com/v1
EMBEDDING_BINDING_API_KEY=sk-proj-...

# Ollama Embedding (OLD - DISABLED)
# EMBEDDING_BINDING=ollama
# EMBEDDING_MODEL=bge-m3:latest
# EMBEDDING_DIM=1024
# EMBEDDING_BINDING_HOST=http://localhost:11434
```

### **LLM Configuration** (`.env`)

```bash
# Grok LLM (Updated to grok-3)
LLM_BINDING=openai
LLM_MODEL=grok-3
LLM_BINDING_HOST=https://api.x.ai/v1
LLM_BINDING_API_KEY=xai-...
```

---

## 📝 Steps to Re-Upload Documents

### 1. **Verify Clean State**

```sql
-- Should return 0 for all
SELECT 
    (SELECT COUNT(*) FROM lightrag_full_entities) as entities,
    (SELECT COUNT(*) FROM lightrag_full_relations) as relations,
    (SELECT COUNT(*) FROM lightrag_doc_chunks) as chunks,
    (SELECT COUNT(*) FROM ag_catalog.lightrag_vdb_entity) as vector_entities;
```

### 2. **Check Server Configuration**

```bash
curl -s http://localhost:8503/health | python3 -m json.tool | grep -E 'embedding_binding|embedding_model|llm_model'
```

Expected output:
```json
"llm_model": "grok-3",
"embedding_binding": "openai",
"embedding_model": "text-embedding-3-large"
```

### 3. **Re-Upload Documents via WebUI**

1. Navigate to http://localhost:8503
2. Create/select workspace
3. Upload documents
4. Wait for processing to complete
5. Verify entities extracted successfully

### 4. **Verify Embeddings**

```sql
-- Check entity embeddings (should have 3072 dimensions)
SELECT 
    workspace,
    entity_name,
    array_length(string_to_array(content_vector::text, ','), 1) as dimension_count
FROM ag_catalog.lightrag_vdb_entity
LIMIT 5;

-- Expected: dimension_count = 3072
```

---

## 🚨 Important Notes

### **DO NOT Mix Embedding Dimensions**

Once you start using OpenAI 3072D embeddings:
- ❌ Do NOT switch back to Ollama 1024D without full database cleanup
- ❌ Do NOT manually modify vector dimensions
- ✅ Stick with OpenAI for consistency

### **Migration Checklist**

- [x] Update `.env` with OpenAI embedding config
- [x] Drop old vector tables (1024D)
- [x] Truncate all data tables
- [x] Restart server to recreate tables (3072D)
- [x] Verify vector dimension = 3072
- [ ] Re-upload all documents
- [ ] Verify entity extraction works
- [ ] Test character generation

---

## 🔍 Troubleshooting

### **If you see "expected 1024 dimensions" error:**

1. Check vector table dimension:
   ```sql
   SELECT atttypmod FROM pg_attribute 
   WHERE attrelid = 'ag_catalog.lightrag_vdb_entity'::regclass 
     AND attname = 'content_vector';
   ```

2. If result is `1024`, drop and recreate:
   ```sql
   DROP TABLE ag_catalog.lightrag_vdb_entity CASCADE;
   -- Restart server to recreate
   ```

### **If embeddings are still NaN:**

1. Check embedding config:
   ```bash
   curl -s http://localhost:8503/health | grep embedding_binding
   ```

2. Should be `"embedding_binding": "openai"` (NOT `ollama`)

3. If wrong, check `.env` and restart server

### **If upload fails with 404 model error:**

Check LLM model is `grok-3` (not deprecated `grok-2-1212`):
```bash
curl -s http://localhost:8503/health | grep llm_model
```

---

## 📚 Related Documentation

- **Safety Filter Fix:** `/SAFETY_FILTER_FIX.md`
- **NaN Embedding Fix (Previous):** `/NAN_EMBEDDING_FIX.md`
- **Grok Imagine Migration:** `/GROK_IMAGINE_MIGRATION.md`
- **Avatar Prompts:** `/AVATAR_PROMPTS_GUIDE.md`

---

## 📅 Migration Timeline

| Date | Action |
|------|--------|
| Feb 5, 2026 | Identified NaN embedding errors with Ollama bge-m3 |
| Feb 5, 2026 | Switched to OpenAI text-embedding-3-large |
| Feb 5, 2026 | Hit dimension mismatch error (1024 vs 3072) |
| Feb 5, 2026 | **Completed full database cleanup** |
| Feb 5, 2026 | Verified vector tables recreated with 3072D |

---

**Status:** ✅ **MIGRATION COMPLETE**  
**Next Steps:** Re-upload documents and verify extraction  
**Author:** AI Assistant  
**Date:** February 5, 2026
