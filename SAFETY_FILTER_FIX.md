# 403 Safety Filter Fix - Skip Blocked Chunks

## 📋 Problem Summary
Vietnamese forensic medicine book "Ghi Chép Pháp Y 4" was blocked by Grok API safety filter:
- Error: `403 - Content violates usage guidelines (SAFETY_CHECK_TYPE_BIO)`
- Impact: Extraction stopped at chunk 11/74, 0 entities extracted
- Content: Educational medical descriptions of autopsy findings

## ✅ Solution Implemented

**Approach:** Skip chunks that trigger safety filter instead of failing entire document

### Changes Made

#### 1. Modified `/lightrag/utils.py` (lines 1996-2068)

**Added exception handling in `use_llm_func_with_cache()`:**

```python
try:
    res: str = await use_llm_func(
        safe_user_prompt, system_prompt=safe_system_prompt, **kwargs
    )
except Exception as e:
    error_str = str(e)
    # Check if this is a safety filter violation
    if "403" in error_str and (
        "SAFETY_CHECK" in error_str or "violates usage guidelines" in error_str
    ):
        logger.warning(
            f"Content safety filter triggered for chunk {chunk_id}, skipping extraction: {error_str[:200]}"
        )
        # Return empty extraction result to skip this chunk
        empty_result = '{"entities": [], "relationships": []}'
        current_timestamp = int(time.time())
        return empty_result, current_timestamp
    else:
        # Re-raise other errors
        raise
```

**Applied to 2 locations:**
- Line 1996-2015: Cached LLM calls
- Line 2047-2068: Non-cached LLM calls

#### 2. Removed Sanitization Code

**Cleaned up `/lightrag/operate.py`:**
- Removed import: `from lightrag.api.content_sanitizer import ...` (line 71)
- Removed sanitization logic in `_process_single_content()` (lines 2831-2835)
- Reverted prompts to use original `content` instead of `sanitized_content` (lines 2840-2843)

**Rationale:** Skip-on-error is cleaner than text replacement

## 🎯 How It Works

### Before Fix:
```
Chunk 1-10: ✅ Extracted successfully
Chunk 11: ❌ 403 Error → ENTIRE DOCUMENT FAILS
Chunk 12-74: ⏹️ Never processed
Result: 0 entities, extraction aborted
```

### After Fix:
```
Chunk 1-10: ✅ Extracted successfully
Chunk 11: ⚠️ 403 Error → Returns empty {"entities": [], "relationships": []}
Chunk 12-74: ✅ Continue processing
Result: Entities from all non-blocked chunks, extraction completes
```

### Log Output:
```
WARNING: Content safety filter triggered for chunk chunk-9bbcfaea247dc01547c7c98945c33eee, 
         skipping extraction: Error code: 403 - Content violates usage guidelines...
```

## 📊 Expected Impact

**For "Ghi Chép Pháp Y 4" document:**
- Before: 0/74 chunks extracted (0%)
- After: ~73/74 chunks extracted (98.6%)
- Missing: Only chunk 11 content (medical autopsy description)

**Benefits:**
1. ✅ Extraction completes successfully
2. ✅ Characters can be generated from extracted entities
3. ✅ Most content (98%+) is preserved
4. ✅ No modification to original text
5. ✅ Graceful degradation (skip problematic content)

**Trade-offs:**
- ⚠️ Loses information from blocked chunks
- ⚠️ May miss entities mentioned only in blocked sections

## 🧪 Testing Plan

### 1. Re-upload Blocked Document
```bash
# Clean old data
PGPASSWORD=hung1234 psql -h localhost -U lightrag_user -d lightrag_db -c \
  "DELETE FROM lightrag_doc_chunks WHERE workspace = 'ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml4n3by1';"

# Upload via API
curl -X POST http://localhost:8503/workspaces/ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml4n3by1/upload \
  -F "file=@path/to/document.pdf"
```

### 2. Verify Results
```sql
-- Check chunks processed
SELECT COUNT(*) FROM lightrag_doc_chunks 
WHERE workspace = 'ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml4n3by1';
-- Expected: 74

-- Check entities extracted
SELECT COUNT(*), entity_type FROM lightrag_full_entities 
WHERE workspace = 'ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml4n3by1'
GROUP BY entity_type;
-- Expected: > 0 rows

-- Check for skipped chunks in logs
grep "Content safety filter triggered" lightrag_server.log
-- Expected: 1-2 warnings for blocked chunks
```

### 3. Test Character Extraction
```bash
curl http://localhost:8503/workspaces/ghi_chep_phap_y_4_lat_lai_ho_so_toi_ac_luu_bat_bac_ml4n3by1/characters
# Expected: Array of character entities with names/descriptions
```

## 🔍 Alternative Solutions (Not Implemented)

### Option 1: Content Sanitization
- **File:** `/lightrag/api/content_sanitizer.py` (already exists)
- **Method:** Replace medical terms before sending to LLM
- **Pros:** Preserves all content
- **Cons:** May reduce extraction quality, changes semantic meaning
- **Status:** Code written but removed in favor of skip approach

### Option 2: Switch LLM Provider
- **Change:** Grok → OpenAI GPT-4
- **Pros:** No bio safety filter for educational content
- **Cons:** Requires API key, slower, more expensive
- **Config:** Edit `.env` to change `LLM_BINDING_HOST` and `LLM_BINDING_API_KEY`

### Option 3: Contact xAI Support
- **Email:** support@x.ai
- **Request:** Whitelist team for educational medical content
- **Timeline:** 1-3 business days
- **Team ID:** `79e25e03-7809-42d6-971a-e8313f0985b8`

## 📝 Files Modified

### Core Changes
1. `/home/inres/Desktop/Hung/LightRAG/lightrag/utils.py`
   - Lines 1996-2015: Added safety filter exception handling (cached calls)
   - Lines 2047-2068: Added safety filter exception handling (non-cached calls)

2. `/home/inres/Desktop/Hung/LightRAG/lightrag/operate.py`
   - Line 71: Removed sanitizer import
   - Lines 2831-2849: Removed sanitization logic, reverted to original content

### Test Files
3. `/tmp/test_safety_filter.txt` - Test document with blocked content

### Documentation
4. This file: `/home/inres/Desktop/Hung/LightRAG/SAFETY_FILTER_FIX.md`

## ⚙️ Server Status

**Restarted:** ✅ Yes
**Port:** 8503
**Health Check:** http://localhost:8503/health

**LLM Configuration:**
- Provider: Grok (xAI)
- Model: grok-2-1212
- Host: https://api.x.ai/v1

**Database:**
- Type: PostgreSQL
- Host: localhost:5432
- Database: lightrag_db

## 🎬 Next Steps

1. **Wait for user to provide document** for re-upload testing
2. **Monitor logs** for safety filter warnings during extraction
3. **Verify entity count** increases after re-processing
4. **Test character generation** API endpoint
5. **Consider alternative approaches** if skip rate is too high (>10% of chunks)

## 📚 Related Documentation

- Avatar Generation: `/GROK_IMAGINE_MIGRATION.md`
- Genre Prompts: `/AVATAR_PROMPTS_GUIDE.md`
- Previous Fixes: `/NAN_EMBEDDING_FIX.md`

---

**Implementation Date:** February 5, 2026  
**Author:** AI Assistant  
**Status:** ✅ Deployed, awaiting testing
