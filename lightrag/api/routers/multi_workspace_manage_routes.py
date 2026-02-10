"""
Multi-workspace management routes.

This module provides workspace CRUD endpoints for managing book workspaces.
Workspace data is stored in the database for persistence.
"""

import shutil
from pathlib import Path
from typing import Optional, List
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, Request, HTTPException
from pydantic import BaseModel, Field
from lightrag.utils import logger
from lightrag.api.utils_api import get_combined_auth_dependency

router = APIRouter(tags=["workspaces"])

# Database table for workspaces
WORKSPACE_TABLE_DDL = """
CREATE TABLE IF NOT EXISTS LIGHTRAG_WORKSPACES (
    id VARCHAR(255) PRIMARY KEY,
    name VARCHAR(500) NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_used TIMESTAMP WITH TIME ZONE,
    document_count INTEGER DEFAULT 0
)
"""


# Request/Response models
class WorkspaceCreate(BaseModel):
    id: str = Field(..., description="Unique workspace ID")
    name: str = Field(..., description="Display name")
    description: Optional[str] = Field(None, description="Description")


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class WorkspaceResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    created_at: Optional[str] = None
    last_used: Optional[str] = None
    document_count: int = 0


class WorkspaceListResponse(BaseModel):
    workspaces: List[WorkspaceResponse]


def get_workspace_from_request(request: Request) -> Optional[str]:
    """Extract workspace from HTTP request header."""
    workspace = request.headers.get("LIGHTRAG-WORKSPACE", "").strip()
    return workspace if workspace else None


def create_workspace_routes(api_key: Optional[str] = None):
    """Create workspace management routes."""
    combined_auth = get_combined_auth_dependency(api_key)

    @router.get(
        "/workspaces",
        response_model=WorkspaceListResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def list_workspaces(request: Request) -> WorkspaceListResponse:
        """List all workspaces."""
        try:
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            if rag_manager is None:
                return WorkspaceListResponse(workspaces=[])
            
            # Get default RAG to access database
            rag = await rag_manager.get_rag(None)
            db = rag.doc_status.db
            
            # Ensure table exists
            await db.execute(WORKSPACE_TABLE_DDL)
            
            # Query all workspaces
            sql = "SELECT * FROM LIGHTRAG_WORKSPACES ORDER BY last_used DESC NULLS LAST, created_at DESC"
            result = await db.query(sql, multirows=True)
            
            workspaces = []
            for row in (result or []):
                created_at = row.get("created_at")
                if created_at and hasattr(created_at, 'isoformat'):
                    created_at = created_at.isoformat()
                
                last_used = row.get("last_used")
                if last_used and hasattr(last_used, 'isoformat'):
                    last_used = last_used.isoformat()
                
                workspaces.append(WorkspaceResponse(
                    id=row["id"],
                    name=row["name"],
                    description=row.get("description"),
                    created_at=created_at,
                    last_used=last_used,
                    document_count=row.get("document_count", 0)
                ))
            
            return WorkspaceListResponse(workspaces=workspaces)
            
        except Exception as e:
            logger.error(f"Error listing workspaces: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            return WorkspaceListResponse(workspaces=[])

    @router.post(
        "/workspaces",
        response_model=WorkspaceResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def create_workspace(
        request: Request,
        workspace_data: WorkspaceCreate,
    ) -> WorkspaceResponse:
        """Create a new workspace."""
        try:
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            if rag_manager is None:
                raise HTTPException(status_code=500, detail="RAG Manager not available")
            
            rag = await rag_manager.get_rag(None)
            db = rag.doc_status.db
            
            # Ensure table exists
            await db.execute(WORKSPACE_TABLE_DDL)
            
            now = datetime.now(timezone.utc)
            
            # Insert workspace
            sql = """
            INSERT INTO LIGHTRAG_WORKSPACES (id, name, description, created_at, last_used, document_count)
            VALUES ($1, $2, $3, $4, $5, $6)
            ON CONFLICT (id) DO UPDATE SET
                name = EXCLUDED.name,
                description = EXCLUDED.description,
                last_used = EXCLUDED.last_used
            """
            params = {
                "id": workspace_data.id,
                "name": workspace_data.name,
                "description": workspace_data.description,
                "created_at": now,
                "last_used": now,
                "document_count": 0
            }
            await db.execute(sql, params, upsert=True)
            
            return WorkspaceResponse(
                id=workspace_data.id,
                name=workspace_data.name,
                description=workspace_data.description,
                created_at=now.isoformat(),
                last_used=now.isoformat(),
                document_count=0
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creating workspace: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise HTTPException(status_code=500, detail=str(e))

    @router.put(
        "/workspaces/{workspace_id}",
        response_model=WorkspaceResponse,
        dependencies=[Depends(combined_auth)],
    )
    async def update_workspace(
        request: Request,
        workspace_id: str,
        workspace_data: WorkspaceUpdate,
    ) -> WorkspaceResponse:
        """Update a workspace."""
        try:
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            if rag_manager is None:
                raise HTTPException(status_code=500, detail="RAG Manager not available")
            
            rag = await rag_manager.get_rag(None)
            db = rag.doc_status.db
            
            # Build update query
            updates = []
            params = {"id": workspace_id}
            param_idx = 2
            
            if workspace_data.name is not None:
                updates.append(f"name = ${param_idx}")
                params["name"] = workspace_data.name
                param_idx += 1
            
            if workspace_data.description is not None:
                updates.append(f"description = ${param_idx}")
                params["description"] = workspace_data.description
                param_idx += 1
            
            if not updates:
                raise HTTPException(status_code=400, detail="No fields to update")
            
            sql = f"UPDATE LIGHTRAG_WORKSPACES SET {', '.join(updates)} WHERE id = $1"
            await db.execute(sql, params)
            
            # Fetch updated workspace
            select_sql = "SELECT * FROM LIGHTRAG_WORKSPACES WHERE id = $1"
            result = await db.query(select_sql, [workspace_id])
            
            if not result:
                raise HTTPException(status_code=404, detail="Workspace not found")
            
            created_at = result.get("created_at")
            if created_at and hasattr(created_at, 'isoformat'):
                created_at = created_at.isoformat()
            
            last_used = result.get("last_used")
            if last_used and hasattr(last_used, 'isoformat'):
                last_used = last_used.isoformat()
            
            return WorkspaceResponse(
                id=result["id"],
                name=result["name"],
                description=result.get("description"),
                created_at=created_at,
                last_used=last_used,
                document_count=result.get("document_count", 0)
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating workspace: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))

    @router.patch(
        "/workspaces/{workspace_id}/last-used",
        dependencies=[Depends(combined_auth)],
    )
    async def update_last_used(request: Request, workspace_id: str) -> dict:
        """Update last_used timestamp for a workspace."""
        try:
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            if rag_manager is None:
                return {"status": "error"}
            
            rag = await rag_manager.get_rag(None)
            db = rag.doc_status.db
            
            now = datetime.now(timezone.utc)
            sql = "UPDATE LIGHTRAG_WORKSPACES SET last_used = $1 WHERE id = $2"
            await db.execute(sql, {"last_used": now, "id": workspace_id})
            
            return {"status": "success"}
            
        except Exception as e:
            logger.error(f"Error updating last_used: {str(e)}")
            return {"status": "error"}

    @router.delete(
        "/workspaces/{workspace_id}",
        dependencies=[Depends(combined_auth)],
    )
    async def delete_workspace(request: Request, workspace_id: str) -> dict:
        """Delete a workspace and all its data."""
        try:
            rag_manager = getattr(request.app.state, 'rag_manager', None)
            if rag_manager is None:
                raise HTTPException(status_code=500, detail="RAG Manager not available")
            
            logger.info(f"Deleting workspace: {workspace_id}")
            
            # Get RAG instance for this workspace to delete its data
            rag = await rag_manager.get_rag(workspace_id)
            
            # Delete all documents in this workspace
            try:
                # Get all documents
                all_docs = await rag.doc_status.get_docs_by_status(None)
                if all_docs:
                    doc_ids = list(all_docs.keys())
                    logger.info(f"Deleting {len(doc_ids)} documents from workspace {workspace_id}")
                    
                    # Delete documents from storage
                    await rag.doc_status.delete(doc_ids)
            except Exception as e:
                logger.warning(f"Error deleting documents: {e}")
            
            # Drop all storage for this workspace
            try:
                # Clear vector stores
                await rag.entities_vdb.drop()
                await rag.relationships_vdb.drop()
                await rag.chunks_vdb.drop()
                
                # Clear KV stores
                await rag.full_docs.drop()
                await rag.text_chunks.drop()
                await rag.full_entities.drop()
                await rag.full_relations.drop()
                await rag.entity_chunks.drop()
                await rag.relation_chunks.drop()
                
                # Clear graph
                await rag.chunk_entity_relation_graph.drop()
                
            except Exception as e:
                logger.warning(f"Error dropping storage: {e}")
            
            # Remove from rag_manager cache
            if workspace_id in rag_manager._rag_instances:
                del rag_manager._rag_instances[workspace_id]
            if workspace_id in rag_manager._initialized_workspaces:
                rag_manager._initialized_workspaces.discard(workspace_id)
            
            # Delete files from workspace input directory
            try:
                workspace_input_dir = rag_manager.base_input_dir / workspace_id
                if workspace_input_dir.exists() and workspace_input_dir.is_dir():
                    file_count = sum(1 for _ in workspace_input_dir.iterdir())
                    logger.info(f"Deleting {file_count} files from {workspace_input_dir}")
                    shutil.rmtree(workspace_input_dir)
                    logger.info(f"Workspace input directory deleted: {workspace_input_dir}")
            except Exception as e:
                logger.warning(f"Error deleting workspace files: {e}")
            
            # Delete from workspaces table
            default_rag = await rag_manager.get_rag(None)
            db = default_rag.doc_status.db
            
            sql = "DELETE FROM LIGHTRAG_WORKSPACES WHERE id = $1"
            await db.execute(sql, {"id": workspace_id})
            
            logger.info(f"Workspace {workspace_id} deleted successfully")
            
            return {"status": "success", "message": f"Workspace {workspace_id} deleted"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error deleting workspace: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise HTTPException(status_code=500, detail=str(e))

    return router
