"""
Standards API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.schemas import (
    StandardsSearchRequest,
    StandardsSearchResponse
)
from app.services.standards_service import StandardsService

router = APIRouter()


@router.post("/search", response_model=StandardsSearchResponse)
async def search_standards(
    request: StandardsSearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search for applicable standards based on equipment type and process parameters
    """
    try:
        standards_service = StandardsService(db)
        
        response = await standards_service.search_applicable_standards(
            request.equipment_type,
            request.process_parameters,
            request.standard_organizations
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching standards: {str(e)}")


@router.get("/organizations")
async def get_standard_organizations():
    """
    Get list of supported standard organizations
    """
    return {
        "organizations": [
            {"code": "IAEA", "name": "International Atomic Energy Agency"},
            {"code": "ASME", "name": "American Society of Mechanical Engineers"},
            {"code": "RCC-E", "name": "Règles de Conception et de Construction"},
            {"code": "ISO", "name": "International Organization for Standardization"}
        ]
    }


@router.get("/{organization_code}")
async def get_standards_by_organization(
    organization_code: str,
    db: Session = Depends(get_db)
):
    """
    Get all standards for a specific organization
    """
    try:
        standards_service = StandardsService(db)
        standards = await standards_service.get_standards_by_organization(organization_code)
        
        return {"organization": organization_code, "standards": standards}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving standards: {str(e)}")
