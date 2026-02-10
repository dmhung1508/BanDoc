"""
Multi-Workspace RAG Manager

This module provides a manager class for handling multiple LightRAG instances,
one per workspace, enabling data isolation between different books/documents.
"""

import asyncio
from typing import Dict, Optional, Any
from pathlib import Path
from lightrag import LightRAG
from lightrag.utils import logger
from lightrag.api.routers.document_routes import DocumentManager


class MultiWorkspaceRAGManager:
    """
    Manages multiple LightRAG instances for different workspaces.
    
    Each workspace gets its own RAG instance with isolated data storage.
    Instances are cached and reused for performance.
    """
    
    def __init__(
        self,
        base_working_dir: str,
        base_input_dir: str,
        rag_config: Dict[str, Any],
        default_workspace: str = ""
    ):
        """
        Initialize the RAG Manager.
        
        Args:
            base_working_dir: Base directory for RAG storage
            base_input_dir: Base directory for input documents
            rag_config: Configuration dictionary for creating RAG instances
            default_workspace: Default workspace name (empty string for global)
        """
        self.base_working_dir = Path(base_working_dir)
        self.base_input_dir = Path(base_input_dir)
        self.rag_config = rag_config
        self.default_workspace = default_workspace
        
        # Cache for RAG instances: workspace_id -> LightRAG
        self._rag_instances: Dict[str, LightRAG] = {}
        
        # Cache for DocumentManager instances: workspace_id -> DocumentManager
        self._doc_managers: Dict[str, DocumentManager] = {}
        
        # Lock for thread-safe instance creation
        self._lock = asyncio.Lock()
        
        # Track initialized workspaces
        self._initialized_workspaces: set = set()
        
        logger.info(f"MultiWorkspaceRAGManager initialized with base_dir: {base_working_dir}")
    
    def _get_workspace_key(self, workspace: Optional[str]) -> str:
        """Get normalized workspace key."""
        if not workspace or workspace.strip() == "":
            return self.default_workspace or "__default__"
        return workspace.strip()
    
    def _create_rag_instance(self, workspace: str) -> LightRAG:
        """
        Create a new LightRAG instance for a workspace.
        
        Args:
            workspace: Workspace identifier
            
        Returns:
            New LightRAG instance configured for the workspace
        """
        workspace_key = self._get_workspace_key(workspace)
        
        # Use workspace as namespace for data isolation
        # For default workspace, use empty string (global namespace)
        rag_workspace = "" if workspace_key == "__default__" else workspace_key
        
        logger.info(f"Creating RAG instance for workspace: {workspace_key}")
        
        rag = LightRAG(
            working_dir=str(self.base_working_dir),
            workspace=rag_workspace,
            **self.rag_config
        )
        
        return rag
    
    def _create_doc_manager(self, workspace: str) -> DocumentManager:
        """
        Create a DocumentManager for a workspace.
        
        Args:
            workspace: Workspace identifier
            
        Returns:
            DocumentManager instance for the workspace
        """
        workspace_key = self._get_workspace_key(workspace)
        workspace_path = "" if workspace_key == "__default__" else workspace_key
        
        doc_manager = DocumentManager(
            input_dir=str(self.base_input_dir),
            workspace=workspace_path
        )
        
        return doc_manager
    
    async def get_rag(self, workspace: Optional[str] = None) -> LightRAG:
        """
        Get or create a RAG instance for a workspace.
        
        Thread-safe method that returns cached instance if available,
        or creates a new one.
        
        Args:
            workspace: Workspace identifier (None for default)
            
        Returns:
            LightRAG instance for the workspace
        """
        workspace_key = self._get_workspace_key(workspace)
        
        # Check cache first (fast path)
        if workspace_key in self._rag_instances:
            return self._rag_instances[workspace_key]
        
        # Create new instance with lock (slow path)
        async with self._lock:
            # Double-check after acquiring lock
            if workspace_key in self._rag_instances:
                return self._rag_instances[workspace_key]
            
            # Create and cache new instance
            rag = self._create_rag_instance(workspace)
            
            # Initialize storages for the new instance
            if workspace_key not in self._initialized_workspaces:
                try:
                    logger.info(f"Initializing storages for workspace: {workspace_key}")
                    await rag.initialize_storages()
                    
                    # Also check and migrate data if needed
                    await rag.check_and_migrate_data()
                    
                    self._initialized_workspaces.add(workspace_key)
                    logger.info(f"Workspace {workspace_key} initialized successfully")
                except Exception as e:
                    logger.error(f"Error initializing workspace {workspace_key}: {e}")
                    # Still add to cache so we don't retry
                    self._initialized_workspaces.add(workspace_key)
            
            self._rag_instances[workspace_key] = rag
            logger.info(f"RAG instance created and cached for workspace: {workspace_key}")
            
            return rag
    
    def get_doc_manager(self, workspace: Optional[str] = None) -> DocumentManager:
        """
        Get or create a DocumentManager for a workspace.
        
        Args:
            workspace: Workspace identifier (None for default)
            
        Returns:
            DocumentManager instance for the workspace
        """
        workspace_key = self._get_workspace_key(workspace)
        
        if workspace_key not in self._doc_managers:
            self._doc_managers[workspace_key] = self._create_doc_manager(workspace)
            
        return self._doc_managers[workspace_key]
    
    def get_default_rag(self) -> Optional[LightRAG]:
        """Get the default RAG instance if it exists."""
        default_key = self._get_workspace_key(None)
        return self._rag_instances.get(default_key)
    
    def get_default_doc_manager(self) -> Optional[DocumentManager]:
        """Get the default DocumentManager if it exists."""
        default_key = self._get_workspace_key(None)
        return self._doc_managers.get(default_key)
    
    def list_workspaces(self) -> list:
        """List all active workspace keys."""
        return list(self._rag_instances.keys())
    
    async def finalize_all(self):
        """Finalize all RAG instances (cleanup on shutdown)."""
        logger.info(f"Finalizing {len(self._rag_instances)} RAG instances...")
        
        for workspace_key, rag in self._rag_instances.items():
            try:
                await rag.finalize_storages()
                logger.debug(f"Finalized RAG instance for workspace: {workspace_key}")
            except Exception as e:
                logger.error(f"Error finalizing workspace {workspace_key}: {e}")
        
        self._rag_instances.clear()
        self._doc_managers.clear()
        self._initialized_workspaces.clear()
        
        logger.info("All RAG instances finalized")
    
    async def initialize_default(self):
        """Initialize the default workspace RAG instance."""
        await self.get_rag(None)
        self.get_doc_manager(None)
        logger.info("Default workspace initialized")
