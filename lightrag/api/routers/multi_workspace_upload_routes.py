"""
Multi-workspace document upload route.

This module provides document upload endpoint that supports workspace isolation.
"""

import os
import shutil
import asyncio
import aiohttp
from typing import Optional
from pathlib import Path
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    HTTPException,
    Request,
    UploadFile,
)
from pydantic import BaseModel, Field
from lightrag.utils import logger
from lightrag.api.utils_api import get_combined_auth_dependency
from lightrag.api.grok_imagine import generate_avatar_with_grok

router = APIRouter(tags=["documents"])


class UploadResponse(BaseModel):
    status: str = Field(description="Upload status: success, duplicated, or error")
    message: str = Field(description="Status message")
    track_id: str = Field(default="", description="Track ID for monitoring progress")
    workspace: str = Field(default="", description="Workspace used for upload")


def normalize_art_style(avatar_prompt: str, target_style: str) -> str:
    """
    Normalize avatar prompt to use consistent art style.

    Args:
        avatar_prompt: Original avatar prompt
        target_style: Target art style phrase to inject

    Returns:
        Normalized prompt with consistent style
    """
    import re

    # Remove existing style endings
    style_patterns = [
        r",?\s*hand-drawn animation style, vibrant colors, highly detailed, 2D anime art\.?$",
        r",?\s*flat design, clean lines, simple vector art style, minimalist\.?$",
        r",?\s*professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic\.?$",
        r",?\s*highly detailed, cinematic lighting, photorealistic\.?$",
        r",?\s*2D anime art, vibrant colors\.?$",
    ]

    normalized = avatar_prompt
    for pattern in style_patterns:
        normalized = re.sub(pattern, "", normalized, flags=re.IGNORECASE)

    # Clean up trailing commas and spaces
    normalized = normalized.rstrip(", ")

    # Add consistent style ending
    normalized = f"{normalized}, {target_style}"

    return normalized


def extract_dominant_style(avatar_prompts: list) -> str:
    """
    Extract the dominant art style from a list of avatar prompts.
    Uses the first prompt's style as the reference.

    Args:
        avatar_prompts: List of avatar prompt strings

    Returns:
        Style phrase to use for all characters
    """
    if not avatar_prompts:
        return "professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"

    first_prompt = avatar_prompts[0].lower()

    # Detect style from first prompt
    if (
        "studio ghibli" in first_prompt
        or "anime" in first_prompt
        or "cartoon" in first_prompt
        or "2d anime" in first_prompt
    ):
        return (
            "hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"
        )
    elif (
        "minimalist" in first_prompt
        or "flat design" in first_prompt
        or "simple vector" in first_prompt
    ):
        return "flat design, clean lines, simple vector art style, minimalist"
    else:
        # Default to photorealistic
        return "professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"


def sanitize_avatar_prompt(avatar_prompt: str) -> str:
    """
    Remove animal-like comparisons and forbidden terms from avatar prompts.
    Ensures all characters look like real humans, not animals.
    """
    import re

    # Dictionary of forbidden animal terms and their human-friendly replacements
    animal_replacements = {
        # Fox-related
        r"fox-like\s+expression": "cunning expression with narrowed eyes",
        r"fox[-\s]like": "sharp",
        r"sly\s+fox": "cunning person",
        r"cunning\s+like\s+a\s+fox": "cunning",
        # Cat-related
        r"cat-like\s+eyes": "almond-shaped eyes with sharp gaze",
        r"cat[-\s]like": "graceful",
        r"feline\s+features?": "elegant features",
        r"feline": "graceful",
        # Wolf-related
        r"wolf-like": "fierce",
        r"lupine\s+features?": "strong angular features",
        r"lupine": "wild",
        # Bird-related
        r"bird-like": "sharp",
        r"avian\s+features?": "delicate features",
        r"hawk-like": "keen",
        # Snake-related
        r"snake-like": "sinuous",
        r"reptilian\s+features?": "cold sharp features",
        r"serpentine": "sleek",
        # Bear/lion-related
        r"bear-like": "strong burly",
        r"leonine\s+features?": "noble strong features",
        r"lion-like": "noble fierce",
        # Other animals
        r"mouse-like": "small timid",
        r"rat-like": "sneaky small",
        r"weasel-like": "sneaky",
        r"owl-like": "wise observant",
        r"eagle-like": "sharp fierce",
    }

    sanitized = avatar_prompt

    # Apply replacements
    for pattern, replacement in animal_replacements.items():
        sanitized = re.sub(pattern, replacement, sanitized, flags=re.IGNORECASE)

    # Remove any remaining standalone animal comparisons
    # Remove phrases like "with a ___ face" where ___ is an animal adjective
    sanitized = re.sub(
        r",?\s*with\s+(a\s+)?(fox|cat|wolf|bird|snake|bear|lion|mouse|rat|weasel|owl|eagle)\s+(face|expression|eyes|features?|look)",
        "",
        sanitized,
        flags=re.IGNORECASE,
    )

    # Clean up double spaces and commas
    sanitized = re.sub(r"\s+", " ", sanitized)
    sanitized = re.sub(r",\s*,", ",", sanitized)
    sanitized = sanitized.strip(", ")

    if sanitized != avatar_prompt:
        logger.info(
            f"Sanitized avatar prompt - removed animal comparisons: {avatar_prompt[:80]}..."
        )

    return sanitized


def sanitize_filename(filename: str, base_dir: Path) -> str:
    """Sanitize filename to prevent path traversal attacks."""
    if not filename:
        raise ValueError("Filename cannot be empty")

    # Remove path separators and parent directory references
    clean_name = Path(filename).name
    if not clean_name or clean_name in (".", ".."):
        raise ValueError("Invalid filename")

    return clean_name


def generate_track_id(prefix: str = "upload") -> str:
    """Generate a unique track ID."""
    import time
    import hashlib

    timestamp = int(time.time() * 1000)
    hash_suffix = hashlib.md5(str(timestamp).encode()).hexdigest()[:8]
    return f"{prefix}_{timestamp}_{hash_suffix}"


async def download_and_save_avatar(
    avatar_url: str, character_name: str, workspace: str
) -> Optional[str]:
    """Download avatar from URL and save to local storage with retry logic."""
    max_retries = 3
    retry_delay = 2  # seconds

    for attempt in range(max_retries):
        try:
            # Create avatars directory
            avatars_dir = Path("avatars") / workspace
            avatars_dir.mkdir(parents=True, exist_ok=True)

            # Sanitize filename
            safe_name = "".join(
                c for c in character_name if c.isalnum() or c in (" ", "-", "_")
            ).strip()
            safe_name = safe_name.replace(" ", "_")
            filename = f"{safe_name}.png"
            filepath = avatars_dir / filename

            # Download image
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    avatar_url, timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status == 200:
                        content = await response.read()

                        # Verify content is not empty
                        if not content or len(content) < 100:
                            logger.error(
                                f"Avatar download returned empty or invalid content (attempt {attempt + 1}/{max_retries})"
                            )
                            if attempt < max_retries - 1:
                                await asyncio.sleep(retry_delay)
                                continue
                            return None

                        # Write to file
                        with open(filepath, "wb") as f:
                            f.write(content)

                        # Verify file was written successfully
                        if filepath.exists() and filepath.stat().st_size > 0:
                            relative_path = f"/avatars/{workspace}/{filename}"
                            logger.info(
                                f"✅ Downloaded avatar for {character_name}: {relative_path} ({filepath.stat().st_size} bytes)"
                            )
                            return relative_path
                        else:
                            logger.error(
                                f"File verification failed (attempt {attempt + 1}/{max_retries})"
                            )
                            if attempt < max_retries - 1:
                                await asyncio.sleep(retry_delay)
                                continue
                            return None
                    else:
                        logger.error(
                            f"Failed to download avatar: HTTP {response.status} (attempt {attempt + 1}/{max_retries})"
                        )
                        if attempt < max_retries - 1:
                            await asyncio.sleep(retry_delay)
                            continue
                        return None

        except asyncio.TimeoutError:
            logger.error(
                f"Timeout downloading avatar for {character_name} (attempt {attempt + 1}/{max_retries})"
            )
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay)
                continue
            return None
        except Exception as e:
            logger.error(
                f"Error downloading avatar for {character_name} (attempt {attempt + 1}/{max_retries}): {e}"
            )
            if attempt < max_retries - 1:
                await asyncio.sleep(retry_delay)
                continue
            return None

    logger.error(
        f"❌ Failed to download avatar for {character_name} after {max_retries} attempts"
    )
    return None


async def process_document_with_characters(rag, file_path, track_id, workspace, app):
    """
    Process document: index, extract characters, generate and download avatars.
    """
    try:
        # Step 1: Index the document
        from lightrag.api.routers.document_routes import pipeline_index_file

        logger.info(f"[{track_id}] Step 1/3: Indexing document...")
        await pipeline_index_file(rag, file_path, track_id)

        # Wait a bit for indexing to complete
        await asyncio.sleep(10)

        # Step 2: Auto-extract characters
        logger.info(f"[{track_id}] Step 2/3: Extracting characters...")
        from lightrag import QueryParam

        query_param = QueryParam(
            mode="global",
            only_need_context=True,
            top_k=30,
        )

        result = await rag.aquery(
            "Liệt kê tất cả nhân vật chính trong câu chuyện với mô tả chi tiết về ngoại hình, tính cách, cách nói chuyện.",
            param=query_param,
        )

        context = result.response if hasattr(result, "response") else str(result)

        if not context or len(context) < 100:
            logger.warning(
                f"[{track_id}] No sufficient context for character extraction"
            )
            return

        # Use LLM to extract characters
        from lightrag.api.routers.character_routes import CHARACTER_ANALYSIS_PROMPT
        import json

        llm_func = rag.llm_model_func
        full_prompt = (
            CHARACTER_ANALYSIS_PROMPT
            + "\n\nDỮ LIỆU KNOWLEDGE GRAPH:\n"
            + context[:30000]
        )

        llm_response = await llm_func(
            full_prompt,
            system_prompt="Bạn là AI chuyên phân tích văn học và tạo prompt. Luôn trả về JSON hợp lệ, không có text nào khác.",
        )

        # Parse characters
        characters = []
        try:
            response_text = (
                llm_response if isinstance(llm_response, str) else str(llm_response)
            )
            start_idx = response_text.find("[")
            end_idx = response_text.rfind("]") + 1
            if start_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx]
                parsed = json.loads(json_str)

                for char in parsed:
                    name = char.get("name", "").strip()
                    if name and len(name) >= 2:
                        # Sanitize avatar prompt to remove animal comparisons
                        avatar_prompt = sanitize_avatar_prompt(
                            char.get("avatar_prompt", "")
                        )

                        characters.append(
                            {
                                "name": name,
                                "avatar_prompt": avatar_prompt,
                                "roleplay_prompt": char.get("roleplay_prompt", ""),
                                "description": char.get("description", "")[:200],
                            }
                        )
        except Exception as e:
            logger.error(f"[{track_id}] Error parsing LLM response: {e}")
            return

        if not characters:
            logger.warning(f"[{track_id}] No characters extracted")
            return

        logger.info(f"[{track_id}] Extracted {len(characters)} characters")

        # Normalize art styles to ensure consistency across all characters
        if len(characters) > 1:
            avatar_prompts = [
                char["avatar_prompt"]
                for char in characters
                if char.get("avatar_prompt")
            ]
            if avatar_prompts:
                dominant_style = extract_dominant_style(avatar_prompts)
                logger.info(
                    f"[{track_id}] Normalizing art style to: {dominant_style[:50]}..."
                )

                for char in characters:
                    if char.get("avatar_prompt"):
                        original_prompt = char["avatar_prompt"]
                        char["avatar_prompt"] = normalize_art_style(
                            original_prompt, dominant_style
                        )

                logger.info(
                    f"[{track_id}] ✓ Normalized {len(characters)} character prompts to consistent style"
                )

        # Step 3: Save characters and generate avatars
        logger.info(f"[{track_id}] Step 3/3: Generating and downloading avatars...")
        from lightrag.api.routers.character_routes import (
            get_db_pool,
            init_characters_table,
        )

        await init_characters_table()
        pool = await get_db_pool()

        # Get xAI API key for Grok Imagine
        xai_api_key = os.getenv("XAI_API_KEY")
        if not xai_api_key:
            logger.warning(
                f"[{track_id}] XAI_API_KEY not configured, skipping avatar generation"
            )

        async with pool.acquire() as conn:
            # Clear old auto-generated characters
            await conn.execute(
                "DELETE FROM public.lightrag_characters WHERE workspace = $1 AND is_auto_generated = TRUE",
                workspace,
            )

            for char in characters:
                try:
                    avatar_url = None
                    local_avatar_path = None

                    # Generate avatar if API key available
                    if xai_api_key and char.get("avatar_prompt"):
                        try:
                            # Call Grok Imagine API
                            avatar_url = await generate_avatar_with_grok(
                                character_name=char["name"],
                                avatar_prompt=char["avatar_prompt"],
                                api_key=xai_api_key,
                                timeout=120,
                            )

                            logger.info(
                                f"[{track_id}] Generated avatar for {char['name']}"
                            )

                            # Download and save locally
                            local_avatar_path = await download_and_save_avatar(
                                avatar_url, char["name"], workspace
                            )

                            if local_avatar_path:
                                logger.info(
                                    f"[{track_id}] ✅ Successfully saved avatar to: {local_avatar_path}"
                                )
                            else:
                                logger.warning(
                                    f"[{track_id}] ⚠️ Failed to download avatar, character will be saved without avatar"
                                )

                            # Small delay to avoid rate limits
                            await asyncio.sleep(2)

                        except Exception as e:
                            logger.warning(
                                f"[{track_id}] Error generating avatar for {char['name']}: {e}"
                            )

                    # Save character to database - ONLY save local avatar path (never Grok URL)
                    # If download failed, save NULL instead of temporary URL
                    await conn.execute(
                        """
                        INSERT INTO public.lightrag_characters 
                        (workspace, name, avatar_prompt, roleplay_prompt, description, avatar_url, is_auto_generated)
                        VALUES ($1, $2, $3, $4, $5, $6, TRUE)
                        ON CONFLICT (workspace, name) DO UPDATE SET
                            avatar_prompt = EXCLUDED.avatar_prompt,
                            roleplay_prompt = EXCLUDED.roleplay_prompt,
                            description = EXCLUDED.description,
                            avatar_url = EXCLUDED.avatar_url
                    """,
                        workspace,
                        char["name"],
                        char["avatar_prompt"],
                        char["roleplay_prompt"],
                        char["description"],
                        local_avatar_path,  # Only save local path, NULL if download failed
                    )

                except Exception as e:
                    logger.error(
                        f"[{track_id}] Error processing character {char['name']}: {e}"
                    )

        logger.info(
            f"[{track_id}] ✅ Document processing complete: {len(characters)} characters with avatars"
        )

    except Exception as e:
        logger.error(f"[{track_id}] Error in document processing: {e}")
        import traceback

        logger.error(traceback.format_exc())


def create_multi_workspace_upload_routes(api_key: Optional[str] = None):
    """
    Create document upload routes that support multi-workspace.

    These routes use LIGHTRAG-WORKSPACE header to determine which workspace
    to upload documents to.
    """
    combined_auth = get_combined_auth_dependency(api_key)

    @router.post(
        "/documents/upload/workspace",
        response_model=UploadResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def upload_to_workspace(
        request: Request,
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
    ):
        """
        Upload a file to a specific workspace.

        Uses LIGHTRAG-WORKSPACE header to determine the target workspace.
        Each workspace has isolated storage and data.

        Args:
            request: FastAPI Request object
            background_tasks: For async processing
            file: File to upload

        Returns:
            UploadResponse with status and workspace info
        """
        from lightrag.api.routers.document_routes import pipeline_index_file

        try:
            # Get workspace from header
            workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()

            # Get rag_manager from app state
            rag_manager = getattr(request.app.state, "rag_manager", None)
            if rag_manager is None:
                raise HTTPException(
                    status_code=500, detail="RAG Manager not configured"
                )

            # Get RAG and DocumentManager for this workspace
            rag = await rag_manager.get_rag(workspace)
            doc_manager = rag_manager.get_doc_manager(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.info(f"Uploading to workspace: {workspace_key}")

            # Sanitize filename
            if not file.filename:
                raise HTTPException(status_code=400, detail="Filename is required")
            safe_filename = sanitize_filename(file.filename, doc_manager.input_dir)

            # Check if file type is supported
            if not doc_manager.is_supported_file(safe_filename):
                raise HTTPException(
                    status_code=400,
                    detail=f"Unsupported file type. Supported types: {doc_manager.supported_extensions}",
                )

            # Check if file already exists in doc_status storage
            existing_doc_data = await rag.doc_status.get_doc_by_file_path(safe_filename)
            if existing_doc_data:
                status = existing_doc_data.get("status", "unknown")
                existing_track_id = existing_doc_data.get("track_id") or ""
                return UploadResponse(
                    status="duplicated",
                    message=f"File '{safe_filename}' already exists in workspace '{workspace_key}' (Status: {status}).",
                    track_id=existing_track_id,
                    workspace=workspace_key,
                )

            # Check if file exists on filesystem
            file_path = doc_manager.input_dir / safe_filename
            if file_path.exists():
                return UploadResponse(
                    status="duplicated",
                    message=f"File '{safe_filename}' already exists in workspace '{workspace_key}' input directory.",
                    track_id="",
                    workspace=workspace_key,
                )

            # Ensure workspace input directory exists
            doc_manager.input_dir.mkdir(parents=True, exist_ok=True)

            # Save the file
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            # Index the file
            track_id = generate_track_id("upload")

            # Add background task: index file, then auto-extract characters and generate avatars
            background_tasks.add_task(
                process_document_with_characters,
                rag,
                file_path,
                track_id,
                workspace_key,
                request.app,
            )

            logger.info(
                f"File '{safe_filename}' uploaded to workspace '{workspace_key}' with track_id '{track_id}'"
            )

            return UploadResponse(
                status="success",
                message=f"File '{safe_filename}' uploaded to workspace '{workspace_key}'. Processing in background (will auto-extract characters and generate avatars).",
                track_id=track_id,
                workspace=workspace_key,
            )

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error uploading file: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    return router
