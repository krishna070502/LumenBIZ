"""
Documents API - Generate and Export Business Documents.

Endpoints:
- GET /documents/templates - List available templates
- POST /documents/generate - Generate document from template
- POST /documents/generate/roadmap - Export roadmap as document
- GET /documents/{id} - Get generated document
"""

from typing import Optional, Dict, Any, List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.documents import DocumentType, get_all_template_types
from app.services.document_service import get_document_service


router = APIRouter(prefix="/documents", tags=["documents"])


# =====================================================
# Request/Response Schemas
# =====================================================

class TemplateInfo(BaseModel):
    """Template information."""
    type: str
    name: str
    description: str
    required_fields: List[str]


class GenerateDocumentRequest(BaseModel):
    """Request to generate a document."""
    document_type: str = Field(..., description="Type of document (nda, service_agreement, etc.)")
    context: Dict[str, Any] = Field(default_factory=dict, description="Known field values and business context")
    auto_fill: bool = Field(True, description="Use LLM to fill missing fields")


class GenerateRoadmapRequest(BaseModel):
    """Request to export roadmap as document."""
    roadmap: List[Dict[str, Any]] = Field(..., description="Roadmap steps from orchestration")
    business_name: str = Field(..., description="Business name")
    goal: str = Field(..., description="Business goal")
    summary: Optional[str] = Field(None, description="Executive summary")


class GeneratedDocument(BaseModel):
    """Generated document response."""
    type: str
    name: str
    content: str
    format: str
    generated_at: str
    fields_provided: List[str]
    fields_generated: List[str]
    fields_unfilled: List[str]
    is_complete: bool


class ExportRequest(BaseModel):
    """Request to export document in different format."""
    content: str
    format: str = Field("markdown", description="Export format: markdown, txt, html")


# =====================================================
# Endpoints
# =====================================================

@router.get("/templates", response_model=List[TemplateInfo])
async def list_templates():
    """List all available document templates."""
    templates = get_all_template_types()
    return [TemplateInfo(**t) for t in templates]


@router.get("/templates/{doc_type}", response_model=TemplateInfo)
async def get_template_info(doc_type: str):
    """Get details about a specific template."""
    templates = get_all_template_types()
    template = next((t for t in templates if t["type"] == doc_type), None)
    
    if not template:
        raise HTTPException(status_code=404, detail=f"Template '{doc_type}' not found")
    
    return TemplateInfo(**template)


@router.post("/generate", response_model=GeneratedDocument)
async def generate_document(request: GenerateDocumentRequest):
    """
    Generate a document from a template.
    
    The service will:
    1. Load the appropriate template
    2. Fill in provided context values
    3. Use LLM to generate missing fields (if auto_fill=True)
    4. Return the completed document
    """
    # Validate document type
    try:
        doc_type = DocumentType(request.document_type)
    except ValueError:
        valid_types = [dt.value for dt in DocumentType]
        raise HTTPException(
            status_code=400,
            detail=f"Invalid document type. Valid types: {valid_types}"
        )
    
    service = get_document_service()
    
    try:
        document = await service.generate_document(
            doc_type=doc_type,
            context=request.context,
            auto_fill=request.auto_fill,
        )
        return GeneratedDocument(**document)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate/roadmap", response_model=GeneratedDocument)
async def generate_roadmap_document(request: GenerateRoadmapRequest):
    """
    Export an orchestration roadmap as a document.
    
    Takes the roadmap from a consultation and generates
    a formatted business roadmap document.
    """
    service = get_document_service()
    
    context = {
        "business_name": request.business_name,
        "goal": request.goal,
    }
    if request.summary:
        context["summary"] = request.summary
    
    try:
        document = await service.generate_from_roadmap(
            roadmap=request.roadmap,
            context=context,
        )
        return GeneratedDocument(**document)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export")
async def export_document(request: ExportRequest):
    """
    Export document content to different format.
    
    Supported formats:
    - markdown (default)
    - txt (plain text)
    - html (basic HTML)
    """
    service = get_document_service()
    
    if request.format not in ["markdown", "txt", "html"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid format. Supported: markdown, txt, html"
        )
    
    exported = service.export_to_format(
        document={"content": request.content},
        format=request.format,
    )
    
    # Set content type based on format
    content_types = {
        "markdown": "text/markdown",
        "txt": "text/plain",
        "html": "text/html",
    }
    
    return {
        "content": exported,
        "format": request.format,
        "content_type": content_types.get(request.format, "text/plain"),
    }
