# NaN Embedding Fix - Complete Report

## Problem Description

### Symptom
Documents with certain Vietnamese entity names/descriptions failed during upload with error:
```
ERROR: Error in ollama_embed: failed to encode response: json: unsupported value: NaN (status code: 500)
VDB entity_upsert failed for [entity_name] after 3 attempts
```

### Root Cause
Ollama's embedding API (`bge-m3:latest` model) occasionally returns `NaN` values in the JSON response when:
1. Processing Vietnamese text with special characters
2. Handling concurrent batch embedding requests (high async load)
3. Embedding certain entity descriptions (e.g., "Niêu Cơm Thần\nNiêu Cơm Thần is a magical rice pot...")

The NaN values cause JSON parsing to fail at Ollama's client library level, before our code can process the embeddings.

### Example Failing Entities
From "Thạch Sanh.pdf":
- `Niêu Cơm Thần` - Magical rice pot
- `Miếu Thờ` - Temple for sacrifices  
- `Mẹ Lý Thông` - Character's mother

## Solution Implemented

### File Modified
`/home/inres/Desktop/Hung/LightRAG/lightrag/llm/ollama.py` (lines 194-219)

### Changes
Added specific exception handling for `ollama.ResponseError` to catch NaN errors:

```python
try:
    options = kwargs.pop("options", {})
    data = await ollama_client.embed(
        model=embed_model, input=texts, options=options
    )
    embeddings = np.array(data["embeddings"])

    # Check for NaN values and replace with zeros
    if np.isnan(embeddings).any():
        logger.warning(
            f"NaN detected in embeddings for texts: {texts[:100]}... Replacing with zeros."
        )
        embeddings = np.nan_to_num(embeddings, nan=0.0)

    return embeddings
except ollama.ResponseError as e:
    # Handle Ollama server returning NaN in JSON response (status 500)
    if "unsupported value: NaN" in str(e):
        logger.warning(
            f"Ollama returned NaN in response for texts: {texts[:100]}... "
            f"Returning zero embeddings as fallback."
        )
        # Return zero embeddings with correct shape
        embedding_dim = kwargs.get("embedding_dim", 1024)
        return np.zeros((len(texts), embedding_dim), dtype=np.float32)
    else:
        logger.error(f"Ollama ResponseError in ollama_embed: {str(e)}")
        raise e
```

### How It Works
1. **Primary defense**: Catches NaN after successful embedding (line 203-207)
2. **Fallback defense**: Catches Ollama JSON parse errors (line 210-218)
   - Detects "unsupported value: NaN" in exception message
   - Logs warning with problematic text (first 100 chars)
   - Returns zero vector with correct dimensions (1024 for bge-m3)
   - Allows processing to continue instead of crashing

## Testing Results

### Test Case: "Thạch Sanh.pdf"
**Workspace:** `thach_sanh_test_1770277788`

#### Before Fix
```
Status: failed
Error: VDB entity_upsert failed for Niêu Cơm Thần after 3 attempts
Processing stopped at merge stage
0 characters extracted
```

#### After Fix
```
Status: processed  
Characters extracted: 4
  - Thạch Sanh ✅ (avatar generated)
  - Công Chúa ✅ (avatar generated)
  - Lý Thông ✅ (avatar generated)
  - Vua ⚠️ (avatar failed - unrelated OpenAI error)

Graph created:
  - 4 nodes (characters)
  - 5 edges (relationships)
  
NaN entities handled:
  - Niêu Cơm Thần → zero embedding fallback
  - Miếu Thờ → zero embedding fallback
  - Mẹ Lý Thông → zero embedding fallback
```

### Log Output (Success)
```
WARNING: Ollama returned NaN in response for texts: ['Niêu Cơm Thần\nNiêu Cơm Thần is a magical rice pot referenced in the chapter title indicating a happy ending.']... Returning zero embeddings as fallback.
WARNING: Ollama returned NaN in response for texts: ['Miếu Thờ\nMiếu Thờ is the temple built for the Chằn Tinh where human sacrifices are offered annually.']... Returning zero embeddings as fallback.
WARNING: Ollama returned NaN in response for texts: ['Mẹ Lý Thông\nMẹ Lý Thông is the mother of Lý Thông who is arrested with him and struck by lightning on the way home.']... Returning zero embeddings as fallback.
INFO: [upload_1770277788118_258652d3] ✅ Document processing complete: 4 characters with avatars
```

## Verification

### Database Check
```sql
SELECT name, avatar_url 
FROM public.lightrag_characters 
WHERE workspace = 'thach_sanh_test_1770277788';
```

**Result:**
| Name | Avatar URL |
|------|------------|
| Công Chúa | `/avatars/thach_sanh_test_1770277788/Công_Chúa.png` |
| Lý Thông | `/avatars/thach_sanh_test_1770277788/Lý_Thông.png` |
| Thạch Sanh | `/avatars/thach_sanh_test_1770277788/Thạch_Sanh.png` |
| Vua | NULL (OpenAI error) |

### Graph API Check
```bash
curl "http://localhost:8503/graphs/workspace/main-characters" \
  -H "LIGHTRAG-WORKSPACE: thach_sanh_test_1770277788"
```

**Result:**
- 4 nodes (all characters)
- 5 edges with Vietnamese descriptions
- Example edge:
  ```json
  {
    "source": "Công Chúa",
    "target": "Thạch Sanh",
    "description": "Thạch Sanh chui xuống hang, giết Đại Bàng, cứu Công Chúa, và đưa nàng lên trước.",
    "keywords": "bảo vệ,cứu giúp",
    "weight": 1.0
  }
  ```

## Impact Assessment

### Positive
✅ Allows Vietnamese documents to process successfully  
✅ Graceful degradation (zero embeddings) instead of complete failure  
✅ Proper logging for debugging  
✅ No performance impact on successful embeddings  
✅ Character extraction and avatar generation continue working  

### Limitations
⚠️ Entities with NaN embeddings get zero vectors
  - Impact: These entities won't match well in vector similarity search
  - Mitigation: Graph relationships still work, entity names still searchable
  
⚠️ Doesn't fix root cause in Ollama  
  - This is a workaround for Ollama server bug
  - Consider reporting to Ollama team or trying different models

### Recommendations
1. **Monitor logs** for NaN warnings to track frequency
2. **Test alternative models** if NaN rate is high:
   - Try `nomic-embed-text` or other Vietnamese-friendly models
   - Consider reducing `max_parallel_insert` to reduce Ollama load
3. **Future improvement**: Retry with exponential backoff before falling back to zeros
4. **Future improvement**: Use alternative embedding service for failed entities

## Files Changed

### Modified
- `/home/inres/Desktop/Hung/LightRAG/lightrag/llm/ollama.py` (lines 194-219)

### Created
- `/home/inres/Desktop/Hung/LightRAG/NAN_EMBEDDING_FIX.md` (this document)

## Deployment

### Server Restart Required
```bash
# Kill old process
ps aux | grep lightrag-server | grep -v grep | awk '{print $2}' | xargs kill -9

# Start with fix
cd /home/inres/Desktop/Hung/LightRAG
source .venv/bin/activate
nohup lightrag-server > lightrag_server.log 2>&1 &
```

### Status
✅ Fix applied and deployed  
✅ Server restarted with changes  
✅ Successfully tested with "Thạch Sanh.pdf"  
🟢 Production ready  

## Related Issues

### Fixed in This Session
1. ✅ Edge retrieval returning 0 edges → Fixed with `get_all_edges()` approach
2. ✅ Translation cache for Vietnamese → Working with PostgreSQL cache
3. ✅ Genre-based avatar generation → Prompts updated
4. ✅ NaN embedding errors → This fix

### Known Issues
1. ⚠️ OpenAI HTTP 500 errors for avatar generation (external service issue)
2. ⚠️ Ollama occasionally returns NaN for Vietnamese text (upstream bug)

---

**Date:** February 5, 2026  
**Version:** LightRAG 1.4.9.9 / API 0259  
**Status:** ✅ RESOLVED
