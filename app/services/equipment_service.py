"""
Equipment service for handling equipment analysis and validation
"""

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.schemas import (
    ProcessInput,
    EquipmentType,
    EquipmentRecommendation,
    ValidationResult,
    EngineeringResponse,
    StandardsMapping
)
from app.services.ai_service import AIService
from app.services.standards_service import StandardsService
import uuid


class EquipmentService:
    """Service for equipment analysis and validation"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def determine_equipment_type(
        self,
        process_parameters: ProcessInput,
        additional_requirements: Optional[Dict[str, Any]],
        ai_service: AIService
    ) -> EquipmentRecommendation:
        """
        Determine the most suitable equipment type based on process parameters
        """
        # Convert Pydantic model to dict for AI service
        process_dict = process_parameters.dict() if hasattr(process_parameters, 'dict') else process_parameters
        
        ai_result = await ai_service.determine_equipment_type(
            process_dict,
            additional_requirements
        )
        
        return EquipmentRecommendation(
            recommended_types=ai_result.get("recommended_types", []),
            reasoning=ai_result.get("reasoning", ""),
            confidence_score=ai_result.get("confidence_score", 0.0),
            alternatives=ai_result.get("alternatives", [])
        )
    
    async def validate_equipment_selection(
        self,
        process_parameters: ProcessInput,
        selected_equipment_type: EquipmentType,
        equipment_specifications: Optional[Dict[str, Any]],
        ai_service: AIService
    ) -> ValidationResult:
        """
        Validate equipment selection against process requirements
        """
        # Convert to appropriate format for AI service
        process_dict = process_parameters.dict() if hasattr(process_parameters, 'dict') else process_parameters
        equipment_type_str = selected_equipment_type.value if hasattr(selected_equipment_type, 'value') else str(selected_equipment_type)
        
        ai_result = await ai_service.validate_equipment_selection(
            process_dict,
            equipment_type_str,
            equipment_specifications
        )
        
        return ValidationResult(
            is_valid=ai_result.get("is_valid", False),
            validation_score=ai_result.get("validation_score", 0.0),
            issues=ai_result.get("issues", []),
            recommendations=ai_result.get("recommendations", []),
            compliance_status=ai_result.get("compliance_status", {})
        )
    
    async def complete_analysis(
        self,
        process_parameters: ProcessInput,
        selected_equipment_type: EquipmentType,
        equipment_specifications: Optional[Dict[str, Any]],
        ai_service: AIService,
        request_id: str
    ) -> EngineeringResponse:
        """
        Perform complete engineering analysis including equipment determination, validation, and standards mapping
        """
        # 1. Validate equipment selection
        validation_result = await self.validate_equipment_selection(
            process_parameters,
            selected_equipment_type,
            equipment_specifications,
            ai_service
        )
        
        # 2. Get standards mapping
        standards_service = StandardsService(self.db)
        process_dict = process_parameters.dict() if hasattr(process_parameters, 'dict') else process_parameters
        equipment_type_str = selected_equipment_type.value if hasattr(selected_equipment_type, 'value') else str(selected_equipment_type)
        
        standards_mappings = await standards_service.get_standards_for_equipment(
            equipment_type_str,
            process_dict
        )
        
        # 3. Generate AI mapping analysis
        ai_mapping = await ai_service.map_standards(
            equipment_type_str,
            process_dict
        )
        
        # 4. Create summary
        summary = self._generate_analysis_summary(
            selected_equipment_type,
            validation_result,
            standards_mappings
        )
        
        # 5. Create traceability information
        traceability = {
            "request_id": request_id,
            "analysis_timestamp": datetime.now().isoformat(),
            "ai_analysis_version": "gpt-4",
            "process_parameters_hash": str(hash(str(process_dict))),
        }
        
        return EngineeringResponse(
            request_id=request_id,
            timestamp=datetime.now(),
            validation_result=validation_result,
            applicable_standards=standards_mappings,
            summary=summary,
            traceability=traceability
        )
    
    def _generate_analysis_summary(
        self,
        equipment_type: EquipmentType,
        validation_result: ValidationResult,
        standards_mappings: List[StandardsMapping]
    ) -> str:
        """
        Generate human-readable summary of the analysis
        """
        validation_status = "VALIDATED" if validation_result.is_valid else "ISSUES IDENTIFIED"
        standards_count = len(standards_mappings)
        
        summary = f"""
Engineering Analysis Summary:

Equipment Type: {equipment_type.value.title()}
Validation Status: {validation_status}
Validation Score: {validation_result.validation_score:.2f}

Applicable Standards: {standards_count} standards identified
"""
        
        if validation_result.issues:
            summary += f"\nIssues Identified: {len(validation_result.issues)}"
            for issue in validation_result.issues[:3]:  # Show first 3 issues
                summary += f"\n- {issue}"
        
        if validation_result.recommendations:
            summary += f"\nRecommendations: {len(validation_result.recommendations)}"
            for rec in validation_result.recommendations[:3]:  # Show first 3 recommendations
                summary += f"\n- {rec}"
        
        return summary.strip()
