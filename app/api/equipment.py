"""
Equipment API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.schemas import (
    EquipmentSelectionRequest,
    EquipmentValidationRequest,
    EngineeringResponse,
    EquipmentRecommendation,
    ValidationResult
)
from app.services.equipment_service import EquipmentService
from app.services.ai_service import AIService
import uuid

router = APIRouter()


@router.post("/determine-type", response_model=EquipmentRecommendation)
async def determine_equipment_type(
    request: EquipmentSelectionRequest,
    db: Session = Depends(get_db)
):
    """
    Determine the most suitable equipment type based on process parameters
    """
    try:
        equipment_service = EquipmentService(db)
        ai_service = AIService()
        
        recommendation = await equipment_service.determine_equipment_type(
            request.process_parameters,
            request.additional_requirements,
            ai_service
        )
        
        return recommendation
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error determining equipment type: {str(e)}")


@router.post("/validate", response_model=ValidationResult)
async def validate_equipment_selection(
    request: EquipmentValidationRequest,
    db: Session = Depends(get_db)
):
    """
    Validate user-specified equipment selection against requirements
    """
    try:
        equipment_service = EquipmentService(db)
        ai_service = AIService()
        
        validation_result = await equipment_service.validate_equipment_selection(
            request.process_parameters,
            request.selected_equipment_type,
            request.equipment_specifications,
            ai_service
        )
        
        return validation_result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating equipment: {str(e)}")


@router.post("/analyze", response_model=EngineeringResponse)
async def complete_engineering_analysis(
    request: EquipmentValidationRequest,
    db: Session = Depends(get_db)
):
    """
    Complete engineering analysis including equipment determination, validation, and standards mapping
    """
    try:
        equipment_service = EquipmentService(db)
        ai_service = AIService()
        
        # Generate unique request ID
        request_id = str(uuid.uuid4())
        
        # Perform complete analysis
        response = await equipment_service.complete_analysis(
            request.process_parameters,
            request.selected_equipment_type,
            request.equipment_specifications,
            ai_service,
            request_id
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in engineering analysis: {str(e)}")
