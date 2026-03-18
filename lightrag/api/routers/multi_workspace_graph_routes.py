"""
Multi-workspace graph routes.

This module provides graph endpoints that support workspace isolation.
"""

from typing import Optional
import traceback
import asyncio
import hashlib
from fastapi import APIRouter, Depends, Query, HTTPException, Request
from lightrag.utils import logger
from lightrag.api.utils_api import get_combined_auth_dependency

router = APIRouter(tags=["graph"])

# Cache for translations (in-memory for this session)
_translation_cache = {}


async def get_db_pool():
    """Get database pool from character_routes module."""
    from lightrag.api.routers.character_routes import get_db_pool

    return await get_db_pool()


async def init_translation_cache_table():
    """Create translation cache table if not exists."""
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS public.lightrag_translation_cache (
                id SERIAL PRIMARY KEY,
                workspace VARCHAR(255) NOT NULL,
                original_text TEXT NOT NULL,
                text_hash VARCHAR(64) NOT NULL,
                translated_text TEXT,
                text_type VARCHAR(50),
                created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(workspace, text_hash)
            )
        """)
        # Create index for faster lookup
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_translation_cache_lookup 
            ON public.lightrag_translation_cache(workspace, text_hash)
        """)


async def get_cached_translation(workspace: str, text: str) -> Optional[str]:
    """Get cached translation from database."""
    if not text or not text.strip():
        return text

    text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()

    # Check in-memory cache first
    cache_key = f"{workspace}:{text_hash}"
    if cache_key in _translation_cache:
        return _translation_cache[cache_key]

    # Check database
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT translated_text FROM public.lightrag_translation_cache WHERE workspace = $1 AND text_hash = $2",
            workspace,
            text_hash,
        )
        if row and row["translated_text"]:
            # Cache in memory
            _translation_cache[cache_key] = row["translated_text"]
            return row["translated_text"]

    return None


async def save_translation_cache(workspace: str, original: str, translated: str):
    """Save translation to cache."""
    if not original or not translated:
        return

    text_hash = hashlib.sha256(original.encode("utf-8")).hexdigest()
    cache_key = f"{workspace}:{text_hash}"

    # Save to memory
    _translation_cache[cache_key] = translated

    # Save to database
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO public.lightrag_translation_cache (workspace, original_text, text_hash, translated_text)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (workspace, text_hash) DO UPDATE SET translated_text = EXCLUDED.translated_text
        """,
            workspace,
            original,
            text_hash,
            translated,
        )


async def translate_to_vietnamese_with_cache(
    workspace: str, llm_func, texts: list[str]
) -> list[str]:
    """
    Translate texts to Vietnamese with database caching.

    Args:
        workspace: Current workspace ID
        llm_func: LLM function from RAG instance
        texts: List of English texts to translate

    Returns:
        List of Vietnamese translations (same order as input)
    """
    if not texts:
        return []

    # Initialize cache table
    await init_translation_cache_table()

    # Check cache for each text
    results = []
    texts_to_translate = []
    indices_to_translate = []

    for i, text in enumerate(texts):
        if not text or not text.strip():
            results.append(text)
            continue

        cached = await get_cached_translation(workspace, text)
        if cached:
            results.append(cached)
        else:
            results.append(None)  # Placeholder
            texts_to_translate.append(text)
            indices_to_translate.append(i)

    # If nothing to translate, return cached results
    if not texts_to_translate:
        logger.info(f"All {len(texts)} texts found in translation cache")
        return results

    logger.info(
        f"Translating {len(texts_to_translate)} new texts (cached: {len(texts) - len(texts_to_translate)})"
    )

    # Translate uncached texts
    numbered_texts = "\n".join(
        [f"{i + 1}. {t}" for i, t in enumerate(texts_to_translate)]
    )

    prompt = f"""Translate the following relationship descriptions from English to Vietnamese. Keep the meaning accurate and natural.

Input (English):
{numbered_texts}

Output format: Return ONLY the numbered Vietnamese translations, one per line, in the same order. Do not add explanations or extra text.

Vietnamese translations:"""

    try:
        response = await llm_func(
            prompt,
            system_prompt="You are a professional English-to-Vietnamese translator. Translate accurately and naturally. Return only the numbered translations.",
        )

        # Parse response
        lines = response.strip().split("\n")
        translations = []
        for line in lines:
            line = line.strip()
            if line and ". " in line:
                parts = line.split(". ", 1)
                if len(parts) == 2:
                    translations.append(parts[1].strip())
                else:
                    translations.append(line)
            elif line:
                translations.append(line)

        # Update results and save to cache
        for i, idx in enumerate(indices_to_translate):
            if i < len(translations):
                translated = translations[i]
                results[idx] = translated
                # Save to cache asynchronously
                await save_translation_cache(
                    workspace, texts_to_translate[i], translated
                )

        logger.info(f"Successfully translated and cached {len(translations)} texts")
        return results

    except Exception as e:
        logger.warning(
            f"Translation failed: {e}. Returning original texts for uncached items."
        )
        # Fill in original texts for failed translations
        for i, idx in enumerate(indices_to_translate):
            if results[idx] is None:
                results[idx] = texts_to_translate[i]
        return results

    # Build batch translation prompt
    numbered_texts = "\n".join([f"{i + 1}. {t}" for i, t in enumerate(non_empty_texts)])

    prompt = f"""Translate the following relationship descriptions from English to Vietnamese. Keep the meaning accurate and natural.

Input (English):
{numbered_texts}

Output format: Return ONLY the numbered Vietnamese translations, one per line, in the same order. Do not add explanations or extra text.

Vietnamese translations:"""

    try:
        response = await llm_func(
            prompt,
            system_prompt="You are a professional English-to-Vietnamese translator. Translate accurately and naturally. Return only the numbered translations.",
        )

        # Parse response
        lines = response.strip().split("\n")
        translations = []
        for line in lines:
            # Remove numbering like "1. ", "2. ", etc.
            line = line.strip()
            if line and ". " in line:
                parts = line.split(". ", 1)
                if len(parts) == 2:
                    translations.append(parts[1].strip())
                else:
                    translations.append(line)
            elif line:
                translations.append(line)

        # Map back to original positions
        result = list(texts)  # Copy original list
        for i, idx in enumerate(non_empty_indices):
            if i < len(translations):
                result[idx] = translations[i]

        return result

    except Exception as e:
        logger.warning(f"Translation failed: {e}. Returning original texts.")
        return texts


def get_workspace_from_request(request: Request) -> Optional[str]:
    """Extract workspace from HTTP request header."""
    workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()
    return workspace if workspace else None


def create_multi_workspace_graph_routes(rag_manager, api_key: Optional[str] = None):
    """
    Create graph routes that support multi-workspace.

    Args:
        rag_manager: MultiWorkspaceRAGManager instance
        api_key: Optional API key for authentication
    """
    combined_auth = get_combined_auth_dependency(api_key)

    @router.get("/graphs/workspace", dependencies=[Depends(combined_auth)])
    async def get_knowledge_graph_workspace(
        request: Request,
        label: str = Query(..., description="Label to get knowledge graph for"),
        max_depth: int = Query(3, description="Maximum depth of graph", ge=1),
        max_nodes: int = Query(1000, description="Maximum nodes to return", ge=1),
    ):
        """
        Get knowledge graph for a specific workspace.

        Uses LIGHTRAG-WORKSPACE header to determine which workspace's graph to retrieve.
        """
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.info(f"Getting knowledge graph from workspace: {workspace_key}")

            return await rag.get_knowledge_graph(
                node_label=label,
                max_depth=max_depth,
                max_nodes=max_nodes,
            )
        except Exception as e:
            logger.error(f"Error getting knowledge graph: {str(e)}")
            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500, detail=f"Error getting knowledge graph: {str(e)}"
            )

    @router.get("/graph/label/list/workspace", dependencies=[Depends(combined_auth)])
    async def get_graph_labels_workspace(request: Request):
        """Get all graph labels for workspace."""
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.debug(f"Getting graph labels from workspace: {workspace_key}")

            return await rag.get_graph_labels()
        except Exception as e:
            logger.error(f"Error getting graph labels: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error getting graph labels: {str(e)}"
            )

    @router.get("/graph/label/popular/workspace", dependencies=[Depends(combined_auth)])
    async def get_popular_labels_workspace(
        request: Request,
        limit: int = Query(
            300, description="Maximum number of popular labels", ge=1, le=1000
        ),
    ):
        """Get popular labels by node degree for workspace."""
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.debug(f"Getting popular labels from workspace: {workspace_key}")

            return await rag.chunk_entity_relation_graph.get_popular_labels(limit)
        except Exception as e:
            logger.error(f"Error getting popular labels: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error getting popular labels: {str(e)}"
            )

    @router.get("/graph/label/search/workspace", dependencies=[Depends(combined_auth)])
    async def search_labels_workspace(
        request: Request,
        q: str = Query(..., description="Search query string"),
        limit: int = Query(50, description="Maximum number of results", ge=1, le=100),
    ):
        """Search labels with fuzzy matching for workspace."""
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.debug(f"Searching labels in workspace: {workspace_key}")

            return await rag.chunk_entity_relation_graph.search_labels(q, limit)
        except Exception as e:
            logger.error(f"Error searching labels: {str(e)}")
            raise HTTPException(
                status_code=500, detail=f"Error searching labels: {str(e)}"
            )

    @router.get("/graphs/workspace/by-type", dependencies=[Depends(combined_auth)])
    async def get_knowledge_graph_by_entity_type(
        request: Request,
        entity_type: str = Query(
            "PERSON",
            description="Entity type to filter (e.g., PERSON, ORGANIZATION, LOCATION)",
        ),
        max_nodes: int = Query(
            100, description="Maximum nodes to return", ge=1, le=500
        ),
    ):
        """
        Get knowledge graph nodes filtered by entity_type.

        Only returns nodes where entity_type matches the specified type.
        Useful for getting only PERSON nodes for character management.

        Args:
            entity_type: Type of entity to filter (PERSON, ORGANIZATION, LOCATION, etc.)
            max_nodes: Maximum number of nodes to return

        Returns:
            Dict with nodes and edges filtered by entity_type
        """
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.info(f"Getting {entity_type} nodes from workspace: {workspace_key}")

            # Get all nodes from graph
            graph_storage = rag.chunk_entity_relation_graph

            # Get all entity labels first
            all_labels = await graph_storage.get_all_labels()

            # Filter nodes by entity_type
            filtered_nodes = []
            filtered_edges = []
            node_ids = set()

            for label in all_labels[: max_nodes * 2]:  # Get more to filter
                try:
                    node = await graph_storage.get_node(label)
                    if node:
                        node_entity_type = node.get("entity_type", "").upper()
                        if (
                            entity_type.upper() in node_entity_type
                            or node_entity_type == entity_type.upper()
                        ):
                            node_ids.add(label)
                            filtered_nodes.append(
                                {
                                    "id": label,
                                    "label": label,
                                    "entity_type": node.get("entity_type", "UNKNOWN"),
                                    "description": node.get("description", "")[:200],
                                }
                            )

                            if len(filtered_nodes) >= max_nodes:
                                break
                except Exception:
                    continue

            # Get edges between filtered nodes
            for node_id in node_ids:
                try:
                    edges = await graph_storage.get_node_edges(node_id)
                    for edge in edges or []:
                        source = edge.get("source", edge.get("src_id", ""))
                        target = edge.get("target", edge.get("tgt_id", ""))
                        if source in node_ids and target in node_ids:
                            filtered_edges.append(
                                {
                                    "source": source,
                                    "target": target,
                                    "description": edge.get("description", "")[:100],
                                }
                            )
                except Exception:
                    continue

            logger.info(
                f"Found {len(filtered_nodes)} {entity_type} nodes with {len(filtered_edges)} edges"
            )

            return {
                "nodes": filtered_nodes,
                "edges": filtered_edges,
                "entity_type": entity_type,
                "workspace": workspace_key,
            }

        except Exception as e:
            logger.error(f"Error getting filtered knowledge graph: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500,
                detail=f"Error getting filtered knowledge graph: {str(e)}",
            )

    @router.get("/graphs/workspace/persons", dependencies=[Depends(combined_auth)])
    async def get_person_nodes(
        request: Request,
        max_nodes: int = Query(50, description="Maximum nodes to return", ge=1, le=200),
    ):
        """
        Get only PERSON nodes from the knowledge graph.

        Shortcut endpoint for getting character/person entities only.

        Returns:
            Dict with person nodes and their relationships
        """
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace)
            logger.info(f"Getting PERSON nodes from workspace: {workspace_key}")

            graph_storage = rag.chunk_entity_relation_graph
            all_labels = await graph_storage.get_all_labels()

            person_nodes = []
            person_keywords = ["PERSON", "CHARACTER", "HUMAN", "NGƯỜI", "NHÂN VẬT"]

            for label in all_labels:
                if len(person_nodes) >= max_nodes:
                    break

                try:
                    node = await graph_storage.get_node(label)
                    if node:
                        node_type = node.get("entity_type", "").upper()
                        # Check if it's a person-like entity
                        if any(kw in node_type for kw in person_keywords):
                            person_nodes.append(
                                {
                                    "id": label,
                                    "name": label,
                                    "entity_type": node.get("entity_type", ""),
                                    "description": node.get("description", "")[:300],
                                }
                            )
                except Exception:
                    continue

            logger.info(f"Found {len(person_nodes)} person nodes")

            return {
                "persons": person_nodes,
                "count": len(person_nodes),
                "workspace": workspace_key,
            }

        except Exception as e:
            logger.error(f"Error getting person nodes: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500, detail=f"Error getting person nodes: {str(e)}"
            )

    @router.get(
        "/graphs/workspace/main-characters", dependencies=[Depends(combined_auth)]
    )
    async def get_main_characters(
        request: Request,
        max_nodes: int = Query(50, description="Maximum nodes to return", ge=1, le=100),
        include_edges: bool = Query(
            True, description="Include relationships between characters"
        ),
    ):
        """
        Get main characters from auto-extracted characters with their relationships.

        Returns characters from the lightrag_characters table (auto-extracted by LLM)
        along with their relationships from the knowledge graph.

        Args:
            max_nodes: Maximum number of characters to return (default: 50)
            include_edges: Include relationships between characters (default: true)

        Returns:
            Dict with:
            - nodes: List of characters with avatar_url, roleplay_prompt, etc.
            - edges: List of relationships between characters
            - count: Number of characters
            - edge_count: Number of relationships
        """
        try:
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)

            workspace_key = rag_manager._get_workspace_key(workspace) or "__default__"
            logger.info(f"Getting main characters from workspace: {workspace_key}")

            import time

            t0 = time.time()

            # Step 1: Get characters from database (auto-extracted)
            from lightrag.api.routers.character_routes import get_db_pool

            pool = await get_db_pool()
            async with pool.acquire() as conn:
                rows = await conn.fetch(
                    """
                    SELECT name, avatar_prompt, roleplay_prompt, description, avatar_url
                    FROM public.lightrag_characters
                    WHERE workspace = $1
                    ORDER BY created_at
                    LIMIT $2
                    """,
                    workspace_key,
                    max_nodes,
                )

            if not rows:
                logger.info(f"No characters found in workspace: {workspace_key}")
                return {
                    "nodes": [],
                    "edges": [],
                    "count": 0,
                    "edge_count": 0,
                    "filters": {"max_nodes": max_nodes, "include_edges": include_edges},
                    "workspace": workspace_key,
                }

            t1 = time.time()
            logger.info(
                f"[perf] Step 1 (DB query): {t1 - t0:.2f}s - Found {len(rows)} characters"
            )

            # Step 2: Get ALL edges once, then compute degrees + filter
            graph_storage = rag.chunk_entity_relation_graph
            character_ids = set()
            normalized_char_ids = {}  # name.lower().strip() -> original_name

            for row in rows:
                char_name = row["name"]
                character_ids.add(char_name)

                # Primary name
                normalized_char_ids[char_name.lower().strip()] = char_name

                # Generate aliases for names with parentheses
                # e.g. "Hải (Hải Gù)" -> also match "Hải", "Hải Gù"
                import re

                paren_match = re.match(r"^(.+?)\s*\((.+?)\)\s*$", char_name)
                if paren_match:
                    name_before = paren_match.group(1).strip()
                    name_inside = paren_match.group(2).strip()
                    if name_before:
                        normalized_char_ids[name_before.lower().strip()] = char_name
                    if name_inside:
                        normalized_char_ids[name_inside.lower().strip()] = char_name

            # Fetch all edges ONCE (avoid N separate queries)
            all_graph_edges = []
            all_edges = []
            seen_edges = set()
            degree_map = {}  # char_name -> degree count

            if include_edges:
                try:
                    all_graph_edges = await graph_storage.get_all_edges()
                    t2 = time.time()
                    logger.info(
                        f"[perf] Step 2 (get_all_edges): {t2 - t1:.2f}s - {len(all_graph_edges)} edges"
                    )

                    # Single pass: compute degrees AND filter character edges
                    for edge in all_graph_edges:
                        source_label = edge.get("source", edge.get("src_id", ""))
                        target_label = edge.get("target", edge.get("tgt_id", ""))

                        if not source_label or not target_label:
                            continue

                        s_norm = str(source_label).lower().strip()
                        t_norm = str(target_label).lower().strip()

                        s_is_char = s_norm in normalized_char_ids
                        t_is_char = t_norm in normalized_char_ids

                        # Count degrees for characters
                        if s_is_char:
                            s_original = normalized_char_ids[s_norm]
                            degree_map[s_original] = degree_map.get(s_original, 0) + 1
                        if t_is_char:
                            t_original = normalized_char_ids[t_norm]
                            degree_map[t_original] = degree_map.get(t_original, 0) + 1

                        # Collect edges between main characters
                        if s_is_char and t_is_char:
                            s_original = normalized_char_ids[s_norm]
                            t_original = normalized_char_ids[t_norm]

                            edge_key = tuple(sorted([s_original, t_original]))
                            if edge_key not in seen_edges:
                                seen_edges.add(edge_key)
                                all_edges.append(
                                    {
                                        "source": s_original,
                                        "target": t_original,
                                        "description": edge.get("description", "")[
                                            :200
                                        ],
                                        "keywords": edge.get("keywords", ""),
                                        "weight": edge.get("weight", 1.0),
                                    }
                                )

                except Exception as e:
                    logger.error(f"Error in global edge search: {e}")
                    import traceback

                    logger.error(traceback.format_exc())

            t3 = time.time()
            logger.info(
                f"[perf] Step 3 (filter edges): {t3 - t1:.2f}s - {len(all_edges)} character edges"
            )

            # Build character nodes with degree
            main_characters = []
            for idx, row in enumerate(rows):
                char_name = row["name"]
                main_characters.append(
                    {
                        "id": char_name,
                        "name": char_name,
                        "description": row.get("description") or "",
                        "avatar_prompt": row.get("avatar_prompt") or "",
                        "roleplay_prompt": row.get("roleplay_prompt") or "",
                        "avatar_url": row.get("avatar_url"),
                        "degree": degree_map.get(char_name, 0),
                        "rank": idx + 1,
                    }
                )

            # Step 4: Translate (only if edges found AND use cache-only for speed)
            if all_edges:
                logger.info(
                    f"Translating {len(all_edges)} edge descriptions and keywords to Vietnamese..."
                )
                try:
                    descriptions = [edge["description"] for edge in all_edges]
                    keywords_list = [edge.get("keywords", "") for edge in all_edges]
                    all_texts = descriptions + keywords_list

                    translated = await translate_to_vietnamese_with_cache(
                        workspace_key, rag.llm_model_func, all_texts
                    )

                    num_edges = len(all_edges)
                    translated_descriptions = translated[:num_edges]
                    translated_keywords = translated[num_edges:]

                    for i, edge in enumerate(all_edges):
                        if i < len(translated_descriptions):
                            edge["description"] = translated_descriptions[i]
                        if i < len(translated_keywords):
                            edge["keywords"] = translated_keywords[i]

                    logger.info(
                        f"Successfully translated {len(all_edges)} edges (descriptions + keywords)"
                    )
                except Exception as e:
                    logger.warning(
                        f"Translation failed: {e}. Keeping original English text."
                    )

            t4 = time.time()
            logger.info(
                f"[perf] TOTAL: {t4 - t0:.2f}s | {len(main_characters)} characters, {len(all_edges)} edges"
            )

            return {
                "nodes": main_characters,
                "edges": all_edges,
                "count": len(main_characters),
                "edge_count": len(all_edges),
                "filters": {"max_nodes": max_nodes, "include_edges": include_edges},
                "workspace": workspace_key,
            }

        except Exception as e:
            logger.error(f"Error getting main characters: {str(e)}")
            import traceback

            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500, detail=f"Error getting main characters: {str(e)}"
            )

    return router
