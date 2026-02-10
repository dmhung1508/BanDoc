"""
Multi-workspace aware query routes.

This module provides query endpoints that support workspace isolation
by using the RAG Manager to get the correct RAG instance for each request.
"""

import json
from typing import Any, Dict, List, Literal, Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from lightrag.base import QueryParam
from lightrag.api.utils_api import get_combined_auth_dependency
from lightrag.utils import logger
from pydantic import BaseModel, Field, field_validator

router = APIRouter(tags=["query"])


class QueryRequest(BaseModel):
    query: str = Field(
        min_length=3,
        description="The query text",
    )

    mode: Literal["local", "global", "hybrid", "naive", "mix", "bypass"] = Field(
        default="mix",
        description="Query mode",
    )

    only_need_context: Optional[bool] = Field(
        default=None,
        description="If True, only returns the retrieved context without generating a response.",
    )

    only_need_prompt: Optional[bool] = Field(
        default=None,
        description="If True, only returns the generated prompt without producing a response.",
    )

    response_type: Optional[str] = Field(
        min_length=1,
        default=None,
        description="Defines the response format. Examples: 'Multiple Paragraphs', 'Single Paragraph', 'Bullet Points'.",
    )

    top_k: Optional[int] = Field(
        ge=1,
        default=None,
        description="Number of top items to retrieve.",
    )

    chunk_top_k: Optional[int] = Field(
        ge=1,
        default=None,
        description="Number of text chunks to retrieve.",
    )

    max_entity_tokens: Optional[int] = Field(
        default=None,
        ge=1,
    )

    max_relation_tokens: Optional[int] = Field(
        default=None,
        ge=1,
    )

    max_total_tokens: Optional[int] = Field(
        default=None,
        ge=1,
    )

    hl_keywords: list[str] = Field(
        default_factory=list,
    )

    ll_keywords: list[str] = Field(
        default_factory=list,
    )

    conversation_history: Optional[List[Dict[str, Any]]] = Field(
        default=None,
    )

    user_prompt: Optional[str] = Field(
        default=None,
    )

    enable_rerank: Optional[bool] = Field(
        default=None,
    )

    include_references: Optional[bool] = Field(
        default=True,
    )

    include_chunk_content: Optional[bool] = Field(
        default=False,
    )

    stream: Optional[bool] = Field(
        default=True,
    )

    @field_validator("query", mode="after")
    @classmethod
    def query_strip_after(cls, query: str) -> str:
        return query.strip()

    @field_validator("conversation_history", mode="after")
    @classmethod
    def conversation_history_role_check(
        cls, conversation_history: List[Dict[str, Any]] | None
    ) -> List[Dict[str, Any]] | None:
        if conversation_history is None:
            return None
        for msg in conversation_history:
            if "role" not in msg:
                raise ValueError("Each message must have a 'role' key.")
            if not isinstance(msg["role"], str) or not msg["role"].strip():
                raise ValueError("Each message 'role' must be a non-empty string.")
        return conversation_history

    def to_query_params(self, is_stream: bool) -> "QueryParam":
        request_data = self.model_dump(
            exclude_none=True, exclude={"query", "include_chunk_content"}
        )
        param = QueryParam(**request_data)
        param.stream = is_stream
        return param


class QueryResponse(BaseModel):
    response: str = Field(description="The generated response")
    references: Optional[List[Dict[str, Any]]] = Field(default=None)


def get_workspace_from_request(request: Request) -> Optional[str]:
    """Extract workspace from HTTP request header."""
    workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()
    return workspace if workspace else None


def create_multi_workspace_query_routes(rag_manager, api_key: Optional[str] = None, top_k: int = 60):
    """
    Create query routes that support multi-workspace.
    
    Args:
        rag_manager: MultiWorkspaceRAGManager instance
        api_key: Optional API key for authentication
        top_k: Default top_k value
    """
    combined_auth = get_combined_auth_dependency(api_key)

    @router.post(
        "/query",
        response_model=QueryResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def query_text(request: Request, query_request: QueryRequest):
        """Multi-workspace aware query endpoint."""
        try:
            # Get workspace from header and get corresponding RAG instance
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)
            
            if workspace:
                logger.info(f"Query using workspace: {workspace}")
            
            param = query_request.to_query_params(False)
            param.stream = False

            result = await rag.aquery_llm(query_request.query, param=param)

            llm_response = result.get("llm_response", {})
            data = result.get("data", {})
            references = data.get("references", [])

            response_content = llm_response.get("content", "")
            if not response_content:
                response_content = "No relevant context found for the query."

            if query_request.include_references and query_request.include_chunk_content:
                chunks = data.get("chunks", [])
                ref_id_to_content = {}
                for chunk in chunks:
                    ref_id = chunk.get("reference_id", "")
                    content = chunk.get("content", "")
                    if ref_id and content:
                        ref_id_to_content.setdefault(ref_id, []).append(content)

                enriched_references = []
                for ref in references:
                    ref_copy = ref.copy()
                    ref_id = ref.get("reference_id", "")
                    if ref_id in ref_id_to_content:
                        ref_copy["content"] = ref_id_to_content[ref_id]
                    enriched_references.append(ref_copy)
                references = enriched_references

            if query_request.include_references:
                return QueryResponse(response=response_content, references=references)
            else:
                return QueryResponse(response=response_content, references=None)
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}", exc_info=True)
            raise HTTPException(status_code=500, detail=str(e))

    @router.post(
        "/query/stream",
        dependencies=[Depends(combined_auth)],
    )
    async def query_text_stream(request: Request, query_request: QueryRequest):
        """Multi-workspace aware streaming query endpoint."""
        try:
            # Get workspace from header and get corresponding RAG instance
            workspace = get_workspace_from_request(request)
            rag = await rag_manager.get_rag(workspace)
            
            if workspace:
                logger.info(f"Streaming query using workspace: {workspace}")

            stream_mode = query_request.stream if query_request.stream is not None else True
            param = query_request.to_query_params(stream_mode)

            result = await rag.aquery_llm(query_request.query, param=param)

            async def stream_generator():
                references = result.get("data", {}).get("references", [])
                llm_response = result.get("llm_response", {})

                if query_request.include_references and query_request.include_chunk_content:
                    data = result.get("data", {})
                    chunks = data.get("chunks", [])
                    ref_id_to_content = {}
                    for chunk in chunks:
                        ref_id = chunk.get("reference_id", "")
                        content = chunk.get("content", "")
                        if ref_id and content:
                            ref_id_to_content.setdefault(ref_id, []).append(content)

                    enriched_references = []
                    for ref in references:
                        ref_copy = ref.copy()
                        ref_id = ref.get("reference_id", "")
                        if ref_id in ref_id_to_content:
                            ref_copy["content"] = ref_id_to_content[ref_id]
                        enriched_references.append(ref_copy)
                    references = enriched_references

                if llm_response.get("is_streaming"):
                    if query_request.include_references:
                        yield f"{json.dumps({'references': references})}\n"

                    response_stream = llm_response.get("response_iterator")
                    if response_stream:
                        try:
                            async for chunk in response_stream:
                                if chunk:
                                    yield f"{json.dumps({'response': chunk})}\n"
                        except Exception as e:
                            logger.error(f"Streaming error: {str(e)}")
                            yield f"{json.dumps({'error': str(e)})}\n"
                else:
                    response_content = llm_response.get("content", "")
                    if not response_content:
                        response_content = "No relevant context found for the query."

                    complete_response = {"response": response_content}
                    if query_request.include_references:
                        complete_response["references"] = references

                    yield f"{json.dumps(complete_response)}\n"

            return StreamingResponse(
                stream_generator(),
                media_type="application/x-ndjson",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "Content-Type": "application/x-ndjson",
                    "X-Accel-Buffering": "no",
                },
            )
        except Exception as e:
            logger.error(f"Error processing streaming query: {str(e)}", exc_info=True)
            raise HTTPException(status_code=500, detail=str(e))

    return router
