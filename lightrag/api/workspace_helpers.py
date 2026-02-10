"""
Multi-workspace aware document routes wrapper.

This module provides middleware/helper functions to inject workspace-specific
RAG and DocumentManager instances into document routes.
"""

from typing import Optional
from fastapi import Request
from lightrag.utils import logger


def get_workspace_from_request(request: Request) -> Optional[str]:
    """
    Extract workspace from HTTP request header.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        Workspace identifier or None for default
    """
    workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()
    if workspace:
        logger.debug(f"Request workspace from header: {workspace}")
    return workspace if workspace else None


async def get_rag_for_request(request: Request):
    """
    Get the appropriate RAG instance for a request based on workspace header.
    
    This function should be called from route handlers to get the correct
    RAG instance for the current request's workspace.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        LightRAG instance for the workspace
    """
    # Get rag_manager from app state
    rag_manager = getattr(request.app.state, 'rag_manager', None)
    
    if rag_manager is None:
        # Fallback to default rag if manager not available
        logger.warning("RAG Manager not found in app state, using default RAG")
        return getattr(request.app.state, 'default_rag', None)
    
    workspace = get_workspace_from_request(request)
    rag = await rag_manager.get_rag(workspace)
    
    if workspace:
        logger.info(f"Using RAG instance for workspace: {workspace}")
    
    return rag


def get_doc_manager_for_request(request: Request):
    """
    Get the appropriate DocumentManager instance for a request based on workspace header.
    
    Args:
        request: FastAPI Request object
        
    Returns:
        DocumentManager instance for the workspace
    """
    rag_manager = getattr(request.app.state, 'rag_manager', None)
    
    if rag_manager is None:
        logger.warning("RAG Manager not found in app state, using default doc_manager")
        return getattr(request.app.state, 'default_doc_manager', None)
    
    workspace = get_workspace_from_request(request)
    doc_manager = rag_manager.get_doc_manager(workspace)
    
    if workspace:
        logger.info(f"Using DocumentManager for workspace: {workspace}")
    
    return doc_manager
