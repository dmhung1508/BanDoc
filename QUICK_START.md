# 🚀 Quick Start Guide: Automated Character Extraction & Avatar Workflow

## What Changed?

The upload workflow now **automatically**:
1. ✅ Indexes your document
2. ✅ Extracts characters using LLM
3. ✅ Generates avatars using DALL-E 3
4. ✅ **Downloads avatars to local storage** (NEW!)
5. ✅ **Saves ONLY local paths to database** (FIXED!)

## The Problem That Was Fixed

### Before (WRONG):
```python
# Downloaded avatar but saved DALL-E temporary URL as fallback
avatar_url = local_path or "https://oaidalleapiprodscus.blob.core.windows.net/..."
#                          ↑ EXPIRES IN 1-2 HOURS!
```

### After (CORRECT):
```python
# Only saves local path, or NULL if download failed
avatar_url = "/avatars/workspace/Character.png"  # ✅ Permanent local path
# OR
avatar_url = NULL  # ✅ Can retry later
```

## How to Use

### 1. Upload a Document (One Command!)

```bash
curl -X POST http://localhost:8503/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: my_story" \
  -F "file=@my_document.pdf"
```

**Response:**
```json
{
  "status": "success",
  "message": "File uploaded. Processing in background (will auto-extract characters and generate avatars).",
  "track_id": "upload_1738023456_abc123",
  "workspace": "my_story"
}
```

### 2. Wait 2-3 Minutes

Background processing is happening:
- Indexing document: ~30-60 seconds
- Extracting characters: ~10-20 seconds  
- Generating avatars: ~10-30 seconds each
- Downloading avatars: ~5-10 seconds each

### 3. Get Characters with Avatars

```bash
curl http://localhost:8503/graphs/workspace/main-characters \
  -H "LIGHTRAG-WORKSPACE: my_story"
```

**Response:**
```json
{
  "nodes": [
    {
      "name": "Dr. Sarah Chen",
      "description": "Brilliant AI researcher...",
      "avatar_url": "/avatars/my_story/Dr_Sarah_Chen.png",
      "avatar_prompt": "Professional portrait of an Asian woman...",
      "roleplay_prompt": "You are Dr. Sarah Chen, a brilliant AI researcher...",
      "degree": 15,
      "rank": 1
    }
  ]
}
```

### 4. Access Avatar Image

```bash
# Direct browser access:
https://graph.8am.vn/avatars/my_story/Dr_Sarah_Chen.png

# Or via curl:
curl -O http://localhost:8503/avatars/my_story/Dr_Sarah_Chen.png
```

## Testing

### Quick Test with Provided Files

```bash
# 1. Activate environment
cd /home/inres/Desktop/Hung/LightRAG
source .venv/bin/activate

# 2. Run automated test
python test_workflow.py
```

The test will:
- ✅ Upload test document
- ✅ Wait for processing
- ✅ Verify characters extracted
- ✅ Verify avatars downloaded to local storage
- ✅ Verify database has local paths (not temporary URLs)
- ✅ Verify avatars accessible via HTTP
- ✅ Verify files are valid PNGs

### Manual Test

```bash
# 1. Upload test document
curl -X POST http://localhost:8503/documents/upload/workspace \
  -H "LIGHTRAG-WORKSPACE: test_manual" \
  -F "file=@test_auto_workflow.md"

# 2. Wait 2 minutes
sleep 120

# 3. Check characters
curl http://localhost:8503/graphs/workspace/main-characters \
  -H "LIGHTRAG-WORKSPACE: test_manual" | python -m json.tool

# 4. Look for avatar_url in response:
#    ✅ Should be: "/avatars/test_manual/Dr_Sarah_Chen.png"
#    ❌ Should NOT be: "https://oaidalleapiprodscus..."

# 5. Download an avatar
curl -I http://localhost:8503/avatars/test_manual/Dr_Sarah_Chen.png
```

## Monitoring Progress

### Check Server Logs

```bash
# Real-time log monitoring
tail -f lightrag_server.log | grep -E "(Step|avatar|character|✅)"

# Expected output:
# INFO: [upload_xxx] Step 1/3: Indexing document...
# INFO: [upload_xxx] Step 2/3: Extracting characters...
# INFO: [upload_xxx] Extracted 3 characters
# INFO: [upload_xxx] Step 3/3: Generating and downloading avatars...
# INFO: [upload_xxx] Generated avatar for Dr. Sarah Chen
# INFO: ✅ Downloaded avatar for Dr. Sarah Chen: /avatars/workspace/Dr_Sarah_Chen.png (245678 bytes)
# INFO: [upload_xxx] ✅ Document processing complete: 3 characters with avatars
```

### Check Database Directly

```bash
# Connect to PostgreSQL
psql -h localhost -U lightrag -d lightrag_db

# Query characters table
SELECT workspace, name, 
       SUBSTRING(avatar_url, 1, 50) as avatar_path,
       is_auto_generated
FROM public.lightrag_characters
ORDER BY workspace, name;

# Expected results:
#  workspace   |      name      |              avatar_path               | is_auto_generated
# -------------+----------------+---------------------------------------+-------------------
#  my_story    | Dr. Sarah Chen | /avatars/my_story/Dr_Sarah_Chen.png   | t
#  my_story    | Marcus Wash... | /avatars/my_story/Marcus_Washing....  | t

# Exit
\q
```

## Verify Files on Disk

```bash
# List downloaded avatars
ls -lh avatars/*/

# Example output:
# avatars/my_story/:
# -rw-rw-r-- 1 user user 240K Jan 27 23:45 Dr_Sarah_Chen.png
# -rw-rw-r-- 1 user user 312K Jan 27 23:45 Marcus_Washington.png
# -rw-rw-r-- 1 user user 198K Jan 27 23:45 Dr_Yuki_Tanaka.png

# Verify image type
file avatars/my_story/*.png

# Expected:
# Dr_Sarah_Chen.png: PNG image data, 1024 x 1024, 8-bit/color RGB, non-interlaced
```

## Troubleshooting

### Problem: No avatars generated

**Check 1:** Is OPENAI_API_KEY configured?
```bash
grep OPENAI_API_KEY .env
```

**Fix:** Add to `.env`:
```
OPENAI_API_KEY=sk-...
```

### Problem: Characters extracted but no avatars

**Check logs:**
```bash
grep "Failed to download avatar" lightrag_server.log
grep "avatar generation" lightrag_server.log
```

**Possible causes:**
- DALL-E rate limit (5 requests/minute)
- Network timeout
- Invalid avatar prompt

### Problem: Avatars show temporary URLs

**This means the fix wasn't applied!**

**Verify:**
```bash
# Check if new code is active
grep -n "local_avatar_path or avatar_url" lightrag/api/routers/multi_workspace_upload_routes.py

# Should return: (nothing - this line should NOT exist)

# Correct code should be:
grep -n "Only save local path" lightrag/api/routers/multi_workspace_upload_routes.py
# Should find the comment at line ~289
```

### Problem: 404 when accessing avatar URL

**Check 1:** Is static file serving enabled?
```bash
grep "Avatar storage mounted" lightrag_server.log
# Should see: INFO: Avatar storage mounted at /avatars (directory: /path/to/avatars)
```

**Check 2:** Does file exist?
```bash
ls -la avatars/workspace_name/Character_Name.png
```

**Check 3:** Restart server
```bash
pkill -f lightrag-server
lightrag-server &
```

## Cost

- **DALL-E 3 (1024x1024, standard quality):** $0.04 per image
- **Example costs:**
  - 5 characters: $0.20
  - 10 characters: $0.40
  - 50 characters: $2.00

## Technical Details

### Files Modified

1. **`lightrag/api/routers/multi_workspace_upload_routes.py`**
   - Enhanced `download_and_save_avatar()` with retry logic
   - Fixed database save to use only local paths

2. **`lightrag/api/lightrag_server.py`**
   - Added static file serving for `/avatars` directory

### Avatar Storage

- **Directory:** `/home/inres/Desktop/Hung/LightRAG/avatars/{workspace}/`
- **Format:** `{sanitized_name}.png`
- **Permissions:** User-writable, web-readable
- **URL Pattern:** `https://graph.8am.vn/avatars/{workspace}/{name}.png`

### Database Schema

```sql
CREATE TABLE public.lightrag_characters (
    workspace VARCHAR(255) NOT NULL,
    name VARCHAR(500) NOT NULL,
    avatar_url TEXT,              -- Local path: /avatars/workspace/name.png
    avatar_prompt TEXT,
    roleplay_prompt TEXT,
    description TEXT,
    is_auto_generated BOOLEAN DEFAULT TRUE,
    UNIQUE(workspace, name)
);
```

## What's Next?

Now you can:
1. ✅ Upload documents without manual character extraction
2. ✅ Get characters with avatars automatically
3. ✅ Use avatars in your UI (they won't expire!)
4. ✅ Share avatar URLs with confidence

### Optional Enhancements

If you need:
- **Retry failed avatars:** Add endpoint `POST /characters/{name}/retry-avatar`
- **Custom avatar prompts:** Modify character before generation
- **HD quality avatars:** Use `dall-e-3` with `quality: "hd"` ($0.08/image)
- **Progress tracking:** Add WebSocket for real-time status updates

## Summary

✅ **Problem Solved:** Database now stores permanent local avatar paths
✅ **Automated:** Full workflow from upload to avatars
✅ **Reliable:** 3-retry download with proper error handling  
✅ **Production-Ready:** Static file serving, proper logging, graceful failures

**No more expired avatar URLs!** 🎉
