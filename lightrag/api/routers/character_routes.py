"""
Character extraction and avatar generation routes.
Uses LLM to analyze text and extract detailed character information.
"""

import os
import json
import asyncio
import aiohttp
from typing import Optional, List
from urllib.parse import unquote
from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel, Field
from lightrag.utils import logger
from lightrag.api.utils_api import get_combined_auth_dependency
from lightrag.api.grok_imagine import generate_avatar_with_grok

router = APIRouter(tags=["characters"])

# Global connection pool
_db_pool = None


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


class CharacterInfo(BaseModel):
    """Character information extracted from text"""

    name: str
    avatar_prompt: str = ""
    roleplay_prompt: str = ""
    description: str = ""
    avatar_url: Optional[str] = None


class CharacterListResponse(BaseModel):
    """Response containing list of characters"""

    characters: List[CharacterInfo]
    workspace: str


class AutoExtractRequest(BaseModel):
    """Request for auto-extracting characters"""

    generate_images: bool = False


# Prompt for character analysis from raw KG context (legacy fallback)
CHARACTER_ANALYSIS_PROMPT = """Bạn là chuyên gia phân tích văn học và tạo prompt cho AI vẽ tranh. Hãy phân tích dữ liệu Knowledge Graph sau và:

BƯỚC 1: Xác định THỂ LOẠI truyện dựa vào nội dung:
- Cổ tích, thần thoại, truyền thuyết, dã sử, ngụ ngôn → Style: ANIME/CARTOON
- Nhật ký, hồi ký, self-help, sách hướng dẫn → Style: MINIMALIST/SIMPLE
- Tiểu thuyết hiện đại, ngôn tình, trinh thám, hình sự → Style: PHOTOREALISTIC

BƯỚC 2: Xác định TẤT CẢ các nhân vật chính (main characters) - CHỈ người hoặc sinh vật có tính cách

BƯỚC 3: Tạo avatar prompt phù hợp với THỂ LOẠI đã xác định

Trả về kết quả dưới dạng JSON array với format:
[
  {
    "name": "Tên nhân vật",
    "avatar_prompt": "English prompt for DALL-E 3...",
    "roleplay_prompt": "System prompt để AI nhập vai...",
    "description": "Mô tả ngắn 1-2 câu"
  }
]

YÊU CẦU CHO avatar_prompt (TÙY THEO THỂ LOẠI):

=== NẾU LÀ CỔ TÍCH/THẦN THOẠI/DÃ SỬ/NGỤ NGÔN ===
Format: "A [style] illustration of [character details], [art style details]"

Style options: "anime", "cartoon", "Studio Ghibli style", "traditional Vietnamese art style", "watercolor illustration"

Ví dụ:
"A Studio Ghibli style anime illustration of a 3-year-old Vietnamese boy with big expressive eyes showing divine power, short neat black hair, innocent yet heroic facial expression, wearing simple ancient Vietnamese child clothing, warm village background with soft lighting, hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"

Kết thúc bằng: "hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"

=== NẾU LÀ NHẬT KÝ/SELF-HELP/HƯỚNG DẪN ===
Format: "A minimalist portrait of [character], [simple details]"

Style: Simple, clean, flat design, icon-like

Ví dụ:
"A minimalist portrait illustration of a middle-aged Vietnamese man, simple facial features, friendly expression, wearing casual modern clothing, solid color background, flat design, clean lines, simple vector art style, professional and approachable"

Kết thúc bằng: "flat design, clean lines, simple vector art style, minimalist"

=== NẾU LÀ TIỂU THUYẾT HIỆN ĐẠI/NGÔN TÌNH/TRINH THÁM ===
Format: "A realistic portrait photograph of [detailed character description]"

Style: Photorealistic, professional photography

Ví dụ:
"A realistic portrait photograph of a 28-year-old Vietnamese woman with long flowing black hair, intelligent dark eyes, elegant facial features, confident yet gentle expression, wearing modern professional business attire, soft office background, professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic, natural skin texture"

Kết thúc bằng: "professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"

=== CẤM TUYỆT ĐỐI - KHÔNG ĐƯỢC SỬ DỤNG ===
❌ CÁC TỪ CẤM để miêu tả ngườitrong avatar_prompt:
- "fox-like", "cunning like a fox", "sly fox" (sẽ tạo mặt cáo thật)
- "cat-like", "feline features" (sẽ tạo mặt mèo)
- "wolf-like", "lupine" (sẽ tạo mặt sói)
- "bird-like", "avian" (sẽ tạo mặt chim)
- "reptilian", "snake-like" (sẽ tạo mặt rắn)
- "bear-like", "leonine" (sẽ tạo mặt gấu/sư tử)
- Bất kỳ so sánh nào với động vật cho đặc điểm khuôn mặt

✅ THAY THẾ BẰNG từ miêu tả ngườithật:
- Thay "fox-like expression" → "cunning expression with narrowed eyes"
- Thay "cat-like eyes" → "almond-shaped eyes with sharp gaze"
- Thay "wolf-like features" → "strong angular facial features"
- Dùng tính từ mô tả tính cách, KHÔNG dùng so sánh động vật

QUY TẮC VÀNG: Tất cả nhân vật phải là ngườithật 100%, không có đặc điểm động vật nào trên khuôn mặt!

CHI TIẾT QUAN TRỌNG:
- Tuổi chính xác từ văn bản
- Đặc điểm ngoại hình CỤ THỂ (tóc, mắt, khuôn mặt)
- Biểu cảm phản ánh tính cách
- Trang phục phù hợp thời đại/bối cảnh
- Background phù hợp câu chuyện

YÊU CẦU CHO roleplay_prompt (ít nhất 200 từ tiếng Việt):
1. THÔNG TIN: Tên đầy đủ, tuổi, nghề nghiệp/vai trò, hoàn cảnh
2. TÍNH CÁCH: 3-5 điểm CỤ THỂ từ văn bản, điểm mạnh, điểm yếu
3. PHONG CÁCH: Xưng hô, giọng điệu, cách dùng từ, câu cửa miệng
4. HƯỚNG DẪN: "Hãy trả lời với tư cách là [tên]..."

CHỈ trả về JSON array, không có text nào khác.
"""

# Prompt for generating prompts from pre-filtered KG person nodes (faster approach)
CHARACTER_PROMPT_FROM_NODES = """Bạn là chuyên gia phân tích văn học và tạo prompt cho AI vẽ tranh.

Dưới đây là danh sách nhân vật (Person/Creature) được trích xuất TRỰC TIẾP từ Knowledge Graph, kèm số lượng kết nối (degree) và mô tả gốc.
Nhân vật có degree CAO = xuất hiện nhiều = có thể là nhân vật CHÍNH.

Nhiệm vụ của bạn:
1. Xác định THỂ LOẠI câu chuyện từ các mô tả
2. CHỈ giữ lại nhân vật CHÍNH (bỏ qua nhân vật phụ ít xuất hiện, degree thấp)
3. Tạo avatar_prompt và roleplay_prompt cho từng nhân vật chính

Trả về JSON array:
[
  {
    "name": "Tên nhân vật (giống hệt entity_id trong input)",
    "avatar_prompt": "English prompt for DALL-E 3/Midjourney...",
    "roleplay_prompt": "System prompt tiếng Việt để AI nhập vai (≥200 từ)...",
    "description": "Mô tả ngắn 1-2 câu tiếng Việt"
  }
]

QUY TẮC AVATAR PROMPT (theo thể loại):
- Cổ tích/thần thoại/ngụ ngôn → kết thúc: "hand-drawn animation style, vibrant colors, highly detailed, 2D anime art"
- Nhật ký/self-help/hướng dẫn → kết thúc: "flat design, clean lines, simple vector art style, minimalist"
- Tiểu thuyết/trinh thám/ngôn tình → kết thúc: "professional portrait photography, 8k resolution, highly detailed, cinematic lighting, photorealistic"

CẤM DÙNG trong avatar_prompt: fox-like, cat-like, wolf-like, bird-like, reptilian, bear-like, leonine, sly fox, feline, lupine, avian, serpentine
Thay bằng: cunning expression with narrowed eyes, almond-shaped eyes, strong angular features, ...

Roleplay prompt cần có: tên, tuổi, nghề nghiệp, tính cách (3-5 điểm cụ thể), phong cách xưng hô/giọng điệu, câu hướng dẫn nhập vai.

CHỈ trả về JSON array, không có text nào khác.
"""

# Non-character entity patterns to skip (locations, orgs, events...)
_SKIP_NAME_PATTERNS = [
    "lâu đài", "tòa nhà", "thành phố", "làng", "tổ chức",
    "công ty", "nhóm", "máy", "thiết bị", "sự kiện", "vụ án",
    "castle", "building", "city", "village", "organization",
    "company", "group", "machine", "device", "event", "case",
]


def _parse_llm_characters(llm_response: str | object) -> list[CharacterInfo]:
    """
    Parse LLM JSON response into a list of CharacterInfo objects.
    Filters out non-character entities (locations, orgs, etc.).
    Sanitizes avatar prompts to remove animal comparisons.

    Returns an empty list if parsing fails or no valid characters found.
    """
    response_text = (
        llm_response if isinstance(llm_response, str) else str(llm_response)
    )

    start_idx = response_text.find("[")
    end_idx = response_text.rfind("]") + 1
    if start_idx == -1 or end_idx <= start_idx:
        logger.warning("_parse_llm_characters: no JSON array found in LLM response")
        return []

    try:
        parsed = json.loads(response_text[start_idx:end_idx])
    except json.JSONDecodeError as e:
        logger.error(f"_parse_llm_characters: JSON decode error: {e}")
        return []

    characters: list[CharacterInfo] = []
    for char in parsed:
        name = (char.get("name") or "").strip()
        if not name or len(name) < 2:
            continue

        lower_name = name.lower()
        if any(p in lower_name for p in _SKIP_NAME_PATTERNS):
            logger.debug(f"_parse_llm_characters: skipped non-character '{name}'")
            continue

        avatar_prompt = sanitize_avatar_prompt(char.get("avatar_prompt") or "")
        characters.append(
            CharacterInfo(
                name=name,
                avatar_prompt=avatar_prompt,
                roleplay_prompt=char.get("roleplay_prompt") or "",
                description=(char.get("description") or "")[:200],
                avatar_url=None,
            )
        )

    return characters


def get_workspace_from_request(request: Request) -> Optional[str]:
    """Extract workspace from HTTP request header."""
    workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()
    return workspace if workspace else None


async def get_db_pool():
    """Get or create the database connection pool."""
    global _db_pool
    if _db_pool is None:
        import asyncpg

        _db_pool = await asyncpg.create_pool(
            host=os.getenv("POSTGRES_HOST", "localhost"),
            port=int(os.getenv("POSTGRES_PORT", 5432)),
            user=os.getenv("POSTGRES_USER", "lightrag_user"),
            password=os.getenv("POSTGRES_PASSWORD", "").strip("'\""),
            database=os.getenv("POSTGRES_DATABASE", "lightrag_db"),
            min_size=1,
            max_size=5,
        )
        logger.info("Created database pool for characters")
    return _db_pool


async def init_characters_table():
    """Create the characters table if it doesn't exist."""
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS public.lightrag_characters (
                id SERIAL PRIMARY KEY,
                workspace VARCHAR(255) NOT NULL,
                name VARCHAR(500) NOT NULL,
                avatar_prompt TEXT,
                roleplay_prompt TEXT,
                description TEXT,
                avatar_url TEXT,
                is_auto_generated BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(workspace, name)
            )
        """)


def create_character_routes(api_key: Optional[str] = None):
    """Create character management routes."""
    combined_auth = get_combined_auth_dependency(api_key)

    @router.get(
        "/characters",
        response_model=CharacterListResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def list_characters(request: Request) -> CharacterListResponse:
        """List all characters for the current workspace."""
        workspace = get_workspace_from_request(request) or "__default__"

        try:
            await init_characters_table()
            pool = await get_db_pool()

            async with pool.acquire() as conn:
                rows = await conn.fetch(
                    "SELECT * FROM public.lightrag_characters WHERE workspace = $1 ORDER BY created_at",
                    workspace,
                )

                characters = []
                for row in rows:
                    characters.append(
                        CharacterInfo(
                            name=row["name"],
                            avatar_prompt=row.get("avatar_prompt") or "",
                            roleplay_prompt=row.get("roleplay_prompt") or "",
                            description=row.get("description") or "",
                            avatar_url=row.get("avatar_url"),
                        )
                    )

                logger.info(
                    f"Listed {len(characters)} characters for workspace: {workspace}"
                )
                return CharacterListResponse(characters=characters, workspace=workspace)

        except Exception as e:
            logger.error(f"Error listing characters: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            return CharacterListResponse(characters=[], workspace=workspace)

    @router.post(
        "/characters/auto-extract",
        response_model=CharacterListResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def auto_extract_characters(
        request: Request, extract_request: AutoExtractRequest = None
    ) -> CharacterListResponse:
        """Auto-extract characters from the knowledge graph using LLM.

        Strategy:
        1. (Fast path) Query KG storage directly for entity_type=person/creature nodes,
           ordered by degree (most connected = main characters). 1 LLM call.
        2. (Fallback) Use rag.aquery() global context → 2 LLM calls (original method).
        """
        workspace = get_workspace_from_request(request) or "__default__"
        generate_images = extract_request.generate_images if extract_request else False

        try:
            rag_manager = getattr(request.app.state, "rag_manager", None)
            if rag_manager is None:
                raise HTTPException(status_code=500, detail="RAG Manager not available")

            logger.info(f"Auto-extracting characters for workspace: {workspace}")

            rag = await rag_manager.get_rag(
                workspace if workspace != "__default__" else None
            )

            # ── Fast path: query KG graph storage directly ──────────────────────
            person_nodes = []
            graph_storage = getattr(rag, "chunk_entity_relation_graph", None)
            if graph_storage is not None and hasattr(
                graph_storage, "get_person_entities_by_degree"
            ):
                try:
                    person_nodes = await graph_storage.get_person_entities_by_degree(
                        entity_types=["person", "creature"],
                        limit=60,
                    )
                    logger.info(
                        f"Fast path: found {len(person_nodes)} person/creature nodes in KG"
                    )
                except Exception as kg_err:
                    logger.warning(
                        f"Fast path KG query failed, falling back: {kg_err}"
                    )
                    person_nodes = []

            characters: list[CharacterInfo] = []

            if person_nodes:
                # ── Fast path: 1 LLM call with pre-filtered node list ──────────
                # Build compact node list for the prompt (cap description length)
                node_lines = []
                for node in person_nodes:
                    desc = (node.get("description") or "")[:300].replace("\n", " ")
                    node_lines.append(
                        f"- {node['entity_id']} "
                        f"[degree={node['degree']}, type={node['entity_type']}]: {desc}"
                    )

                nodes_text = "\n".join(node_lines)
                full_prompt = (
                    CHARACTER_PROMPT_FROM_NODES
                    + "\n\nDANH SÁCH NHÂN VẬT TỪ KNOWLEDGE GRAPH:\n"
                    + nodes_text
                )

                llm_func = rag.llm_model_func
                llm_response = await llm_func(
                    full_prompt,
                    system_prompt="Bạn là AI chuyên phân tích văn học và tạo prompt. Luôn trả về JSON hợp lệ, không có text nào khác.",
                )

                characters = _parse_llm_characters(llm_response)
                logger.info(
                    f"Fast path LLM returned {len(characters)} characters: "
                    f"{[c.name for c in characters]}"
                )

            # ── Fallback: original aquery approach ────────────────────────────
            if not characters:
                logger.info("Falling back to aquery global context method")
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

                if context and len(context) >= 100:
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
                    characters = _parse_llm_characters(llm_response)
                    logger.info(
                        f"Fallback LLM returned {len(characters)} characters: "
                        f"{[c.name for c in characters]}"
                    )

            if not characters:
                return CharacterListResponse(characters=[], workspace=workspace)

            # Normalize art styles to ensure consistency across all characters
            if len(characters) > 1:
                avatar_prompts = [
                    char.avatar_prompt for char in characters if char.avatar_prompt
                ]
                if avatar_prompts:
                    dominant_style = extract_dominant_style(avatar_prompts)
                    logger.info(f"Normalizing art style to: {dominant_style[:50]}...")
                    for char in characters:
                        if char.avatar_prompt:
                            char.avatar_prompt = normalize_art_style(
                                char.avatar_prompt, dominant_style
                            )
                    logger.info(
                        f"✓ Normalized {len(characters)} character prompts to consistent style"
                    )

            # Save to database
            await init_characters_table()
            pool = await get_db_pool()

            async with pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM public.lightrag_characters WHERE workspace = $1 AND is_auto_generated = TRUE",
                    workspace,
                )
                logger.info(
                    f"Cleared old auto-generated characters for workspace: {workspace}"
                )

                for char in characters:
                    try:
                        await conn.execute(
                            """
                            INSERT INTO public.lightrag_characters
                            (workspace, name, avatar_prompt, roleplay_prompt, description, is_auto_generated)
                            VALUES ($1, $2, $3, $4, $5, TRUE)
                            ON CONFLICT (workspace, name) DO UPDATE SET
                                avatar_prompt = EXCLUDED.avatar_prompt,
                                roleplay_prompt = EXCLUDED.roleplay_prompt,
                                description = EXCLUDED.description
                            """,
                            workspace,
                            char.name,
                            char.avatar_prompt,
                            char.roleplay_prompt,
                            char.description,
                        )
                        logger.info(f"Inserted character: {char.name}")
                    except Exception as e:
                        logger.warning(f"Error inserting character {char.name}: {e}")

            logger.info(
                f"Auto-extracted {len(characters)} characters for workspace: {workspace}"
            )
            return CharacterListResponse(characters=characters, workspace=workspace)

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error auto-extracting characters: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise HTTPException(status_code=500, detail=str(e))

    @router.delete(
        "/characters/{character_name}",
        dependencies=[Depends(combined_auth)],
    )
    async def delete_character(request: Request, character_name: str) -> dict:
        """Delete a character."""
        character_name = unquote(character_name)
        workspace = get_workspace_from_request(request) or "__default__"

        try:
            pool = await get_db_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    "DELETE FROM public.lightrag_characters WHERE workspace = $1 AND name = $2",
                    workspace,
                    character_name,
                )

            return {
                "status": "success",
                "message": f"Character {character_name} deleted",
            }

        except Exception as e:
            logger.error(f"Error deleting character: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    @router.post(
        "/characters/{character_name}/generate-avatar",
        dependencies=[Depends(combined_auth)],
    )
    async def generate_avatar(request: Request, character_name: str) -> dict:
        """Generate avatar image for a character using DALL-E 3."""
        character_name = unquote(character_name)
        workspace = get_workspace_from_request(request) or "__default__"

        logger.info(
            f"Generate avatar request - workspace: {workspace}, character: {character_name}"
        )

        try:
            pool = await get_db_pool()
            async with pool.acquire() as conn:
                row = await conn.fetchrow(
                    "SELECT avatar_prompt FROM public.lightrag_characters WHERE workspace = $1 AND name = $2",
                    workspace,
                    character_name,
                )

                if not row:
                    # List available for debugging
                    all_chars = await conn.fetch(
                        "SELECT name FROM public.lightrag_characters WHERE workspace = $1",
                        workspace,
                    )
                    logger.warning(
                        f"Character not found. Available: {[r['name'] for r in all_chars]}"
                    )
                    raise HTTPException(
                        status_code=404, detail=f"Character {character_name} not found"
                    )

                avatar_prompt = row.get("avatar_prompt", "")
                if not avatar_prompt:
                    raise HTTPException(
                        status_code=400, detail="Character has no avatar prompt"
                    )

            # Get xAI API key for Grok Imagine
            xai_api_key = os.getenv("XAI_API_KEY")
            if not xai_api_key:
                raise HTTPException(
                    status_code=500, detail="XAI_API_KEY not configured"
                )

            logger.info(f"Generating avatar for character: {character_name}")

            # Call Grok Imagine API
            image_url = await generate_avatar_with_grok(
                character_name=character_name,
                avatar_prompt=avatar_prompt,
                api_key=xai_api_key,
                timeout=120,
            )

            # Update character with avatar URL
            pool = await get_db_pool()
            async with pool.acquire() as conn:
                await conn.execute(
                    """
                    UPDATE public.lightrag_characters 
                    SET avatar_url = $1 
                    WHERE workspace = $2 AND name = $3
                """,
                    image_url,
                    workspace,
                    character_name,
                )

            return {
                "status": "success",
                "character_name": character_name,
                "avatar_url": image_url,
                "model": "grok-imagine-image",
            }

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error generating avatar: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            raise HTTPException(status_code=500, detail=str(e))

    @router.post(
        "/characters/generate-all-avatars",
        dependencies=[Depends(combined_auth)],
    )
    async def generate_all_avatars(request: Request) -> dict:
        """Generate avatar images for all characters that don't have one."""
        workspace = get_workspace_from_request(request) or "__default__"

        try:
            pool = await get_db_pool()

            async with pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT name, avatar_prompt FROM public.lightrag_characters 
                    WHERE workspace = $1 AND avatar_prompt IS NOT NULL AND avatar_prompt != '' 
                    AND (avatar_url IS NULL OR avatar_url = '')
                """,
                    workspace,
                )

            if not rows:
                return {
                    "status": "success",
                    "message": "No characters need avatar generation",
                    "generated": 0,
                }

            xai_api_key = os.getenv("XAI_API_KEY")
            if not xai_api_key:
                raise HTTPException(
                    status_code=500, detail="XAI_API_KEY not configured"
                )

            generated_count = 0
            errors = []

            for row in rows:
                char_name = row["name"]
                avatar_prompt = row["avatar_prompt"]

                try:
                    logger.info(f"Generating avatar for: {char_name}")

                    # Call Grok Imagine API
                    image_url = await generate_avatar_with_grok(
                        character_name=char_name,
                        avatar_prompt=avatar_prompt,
                        api_key=xai_api_key,
                        timeout=120,
                    )

                    # Update database
                    async with pool.acquire() as conn:
                        await conn.execute(
                            """
                            UPDATE public.lightrag_characters 
                            SET avatar_url = $1 
                            WHERE workspace = $2 AND name = $3
                        """,
                            image_url,
                            workspace,
                            char_name,
                        )

                    generated_count += 1
                    logger.info(f"Generated avatar for {char_name}")

                    # Rate limiting: wait between requests
                    await asyncio.sleep(2)

                except Exception as e:
                    errors.append(f"{char_name}: {str(e)}")
                    logger.warning(f"Error generating avatar for {char_name}: {e}")

            return {
                "status": "success",
                "generated": generated_count,
                "total": len(rows),
                "errors": errors if errors else None,
                "model": "grok-imagine-image",
            }

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error generating avatars: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            raise HTTPException(status_code=500, detail=str(e))

    return router
