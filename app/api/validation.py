"""
Validation API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.schemas import ValidationResult, ProcessInput, EquipmentType
from app.services.validation_service import ValidationService

router = APIRouter()


@router.post("/process-parameters", response_model=dict)
async def validate_process_parameters(
    process_input: ProcessInput,
    db: Session = Depends(get_db)
):
    """
    Validate process parameters for completeness and reasonableness
    """
    try:
        validation_service = ValidationService(db)
        
        result = await validation_service.validate_process_parameters(process_input)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating process parameters: {str(e)}")


@router.post("/equipment/", response_model=ValidationResult)
async def validate_equipment_parameters(
    equipment_type: EquipmentType,
    process_input: ProcessInput,
    db: Session = Depends(get_db)
):
    """
    Validate equipment parameters against process requirements
    """
    try:
        validation_service = ValidationService(db)
        
        result = await validation_service.validate_equipment_against_process(
            equipment_type,
            process_input
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error validating equipment parameters: {str(e)}")
