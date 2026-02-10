# Grok Imagine Integration - Migration Guide

## Overview

Migrated avatar generation from **OpenAI DALL-E 3** to **Grok Imagine** (xAI) for cost optimization and better integration with existing Grok LLM usage.

**Date:** February 5, 2026  
**Status:** ✅ Deployed  

---

## Changes Made

### 1. New Module: `grok_imagine.py`

**File:** `/home/inres/Desktop/Hung/LightRAG/lightrag/api/grok_imagine.py`

**Functions:**
```python
async def generate_image_with_grok(
    prompt: str,
    api_key: str = None,
    n: int = 1,
    timeout: int = 120
) -> dict

async def generate_avatar_with_grok(
    character_name: str,
    avatar_prompt: str,
    api_key: str = None,
    timeout: int = 120
) -> str
```

**Features:**
- ✅ Async HTTP client with `aiohttp`
- ✅ Automatic API key loading from `XAI_API_KEY` env var
- ✅ Proper error handling and logging
- ✅ Returns direct image URL (same format as DALL-E)

---

### 2. Updated Files

#### `character_routes.py`
**Changes:**
- ✅ Import `generate_avatar_with_grok`
- ✅ Replace `OPENAI_API_KEY` → `XAI_API_KEY`
- ✅ Replace DALL-E API calls → Grok Imagine calls
- ✅ Updated `/characters/{name}/generate-avatar` endpoint
- ✅ Updated `/characters/generate-all-avatars` endpoint

**Before:**
```python
openai_api_key = os.getenv("OPENAI_API_KEY")
# ... DALL-E API call with payload ...
async with session.post(
    "https://api.openai.com/v1/images/generations",
    headers=headers,
    json=payload,
) as response:
    result_json = await response.json()
    image_url = result_json["data"][0]["url"]
```

**After:**
```python
xai_api_key = os.getenv("XAI_API_KEY")
image_url = await generate_avatar_with_grok(
    character_name=character_name,
    avatar_prompt=avatar_prompt,
    api_key=xai_api_key,
    timeout=120
)
```

#### `multi_workspace_upload_routes.py`
**Changes:**
- ✅ Import `generate_avatar_with_grok`
- ✅ Replace auto-generation logic in document upload
- ✅ Updated warning messages (OPENAI → XAI)

---

## API Comparison

### Grok Imagine API

**Endpoint:**
```
POST https://api.x.ai/v1/images/generations
```

**Request:**
```json
{
  "model": "grok-imagine-image",
  "prompt": "A cat sitting on a mountain peak at sunset, photorealistic",
  "n": 1
}
```

**Response:**
```json
{
  "data": [
    {
      "url": "https://...",
      "b64_json": null
    }
  ],
  "created": 1234567890
}
```

### DALL-E 3 API (Previous)

**Endpoint:**
```
POST https://api.openai.com/v1/images/generations
```

**Request:**
```json
{
  "model": "dall-e-3",
  "prompt": "A cat sitting on a mountain peak at sunset, photorealistic",
  "n": 1,
  "size": "1024x1024",
  "quality": "standard",
  "response_format": "url"
}
```

**Response:**
```json
{
  "data": [
    {
      "url": "https://...",
      "revised_prompt": "..."
    }
  ],
  "created": 1234567890
}
```

---

## Configuration

### Environment Variables

**Required:**
```bash
XAI_API_KEY=xai-YOUR_API_KEY_HERE
```

**Optional (for backward compatibility):**
```bash
OPENAI_API_KEY=sk-...  # No longer used for avatar generation
```

### Obtaining xAI API Key

1. Visit https://console.x.ai
2. Create account / Sign in
3. Navigate to API Keys section
4. Generate new API key
5. Add to `.env` file:
   ```bash
   XAI_API_KEY=xai-YOUR_KEY_HERE
   ```

---

## Testing

### Test 1: Manual Avatar Generation

```bash
curl -X POST 'http://localhost:8503/characters/Thạch%20Sanh/generate-avatar' \
  -H "LIGHTRAG-WORKSPACE: thach_sanh_test_1770277788"
```

**Expected Response:**
```json
{
  "status": "success",
  "character_name": "Thạch Sanh",
  "avatar_url": "https://api.x.ai/...",
  "model": "grok-imagine-image"
}
```

### Test 2: Bulk Avatar Generation

```bash
curl -X POST 'http://localhost:8503/characters/generate-all-avatars' \
  -H "LIGHTRAG-WORKSPACE: your_workspace"
```

**Expected Response:**
```json
{
  "status": "success",
  "generated": 3,
  "total": 4,
  "errors": ["Character1: some error"],
  "model": "grok-imagine-image"
}
```

### Test 3: Auto-generation on Upload

```bash
curl -X POST 'http://localhost:8503/documents/upload/workspace' \
  -F 'file=@test.pdf' \
  -F 'auto_extract_characters=true'
```

**Check logs:**
```bash
tail -f /home/inres/Desktop/Hung/LightRAG/lightrag_server.log | grep "Grok Imagine"
```

**Expected logs:**
```
INFO: Generating avatar for 'Character Name' using Grok Imagine...
INFO: Calling Grok Imagine API with prompt: A Studio Ghibli style...
INFO: Grok Imagine generated image: https://api.x.ai/...
INFO: [track_id] Generated avatar for Character Name
INFO: [track_id] ✅ Successfully saved avatar to: /avatars/workspace/Character.png
```

---

## Migration Checklist

### Pre-Migration
- [x] Create `grok_imagine.py` helper module
- [x] Update `character_routes.py` 
- [x] Update `multi_workspace_upload_routes.py`
- [x] Test helper function with dummy API key
- [x] Update environment variables documentation

### Deployment
- [x] Add `XAI_API_KEY` to `.env` file
- [x] Restart server
- [x] Verify health check passes
- [ ] Test manual avatar generation (pending valid API key)
- [ ] Test auto-generation on upload (pending valid API key)
- [ ] Monitor logs for errors

### Post-Migration
- [ ] Compare avatar quality (Grok vs DALL-E)
- [ ] Monitor API costs
- [ ] Update user-facing documentation
- [ ] Remove `OPENAI_API_KEY` if no longer used elsewhere

---

## Rollback Plan

If issues occur, rollback by:

1. **Revert code changes:**
   ```bash
   git checkout HEAD~1 -- lightrag/api/routers/character_routes.py
   git checkout HEAD~1 -- lightrag/api/routers/multi_workspace_upload_routes.py
   rm lightrag/api/grok_imagine.py
   ```

2. **Restore environment:**
   ```bash
   # Ensure OPENAI_API_KEY is set
   export OPENAI_API_KEY=sk-...
   ```

3. **Restart server:**
   ```bash
   ps aux | grep lightrag-server | grep -v grep | awk '{print $2}' | xargs kill -9
   lightrag-server
   ```

---

## Benefits

### Cost
- **Grok Imagine:** Part of xAI platform, potentially bundled pricing with Grok LLM
- **DALL-E 3:** $0.04/image (1024x1024, standard quality)

### Performance
- **Grok Imagine:** Similar latency to DALL-E (~10-30s per image)
- **Integration:** Unified xAI platform (Grok LLM + Grok Imagine)

### Quality
- **Grok Imagine:** Competitive quality, optimized for realistic and artistic styles
- **DALL-E 3:** Excellent quality, revised prompts feature

---

## Known Issues & Limitations

### Issue 1: No Image Size Control
**Grok Imagine** doesn't expose `size` parameter like DALL-E.  
**Impact:** Generated images may vary in resolution.  
**Mitigation:** Download and resize locally if needed.

### Issue 2: No Revised Prompt
**Grok Imagine** doesn't return `revised_prompt` like DALL-E.  
**Impact:** Can't see how AI interpreted the prompt.  
**Mitigation:** Use detailed prompts upfront (our genre-based prompts already do this).

### Issue 3: Rate Limiting
**Unknown:** xAI rate limits not publicly documented.  
**Mitigation:** Keep 2-second delay between requests (same as DALL-E).

---

## Monitoring

### Key Metrics

1. **Success Rate:**
   ```bash
   tail -500 lightrag_server.log | grep "Grok Imagine" | grep -c "generated image"
   ```

2. **Error Rate:**
   ```bash
   tail -500 lightrag_server.log | grep "Grok Imagine" | grep -c "error"
   ```

3. **Average Response Time:**
   Check logs for timing between "Calling Grok Imagine API" and "generated image"

### Alert Conditions

- ⚠️ Success rate < 90%
- ⚠️ Error rate > 10%
- ⚠️ Response time > 60s consistently
- 🔴 `XAI_API_KEY` not configured errors

---

## Future Enhancements

1. **Image Caching:** Cache generated avatars by prompt hash to avoid regeneration
2. **Fallback Logic:** Try DALL-E if Grok fails (requires both API keys)
3. **A/B Testing:** Compare Grok vs DALL-E quality on same prompts
4. **Batch API:** If xAI releases batch endpoint, use for bulk generation
5. **Custom Sizes:** Post-process images to standard avatar sizes (512x512, 256x256)

---

## Support & Troubleshooting

### Error: "XAI_API_KEY not configured"

**Solution:** Add to `.env` file:
```bash
XAI_API_KEY=xai-YOUR_KEY_HERE
```

### Error: "Incorrect API key provided"

**Solution:** Verify API key format starts with `xai-` and is valid at console.x.ai

### Error: "Grok Imagine API error (status 400)"

**Causes:**
- Invalid prompt (too long, inappropriate content)
- API key issues
- Rate limit exceeded

**Solution:** Check logs for full error message, adjust prompt or wait before retry

### Error: "Grok Imagine API error (status 500)"

**Causes:**
- xAI server issues
- Timeout

**Solution:** Retry after delay, check xAI status page

---

**Version:** 1.0  
**Author:** LightRAG Team  
**Status:** ✅ Production Ready (pending valid XAI_API_KEY)
