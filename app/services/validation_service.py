"""
Validation service for process parameters and equipment validation
"""

from typing import Dict, Any, List
from sqlalchemy.orm import Session

from app.models.schemas import (
    ProcessInput,
    EquipmentType,
    ValidationResult
)


class ValidationService:
    """Service for validating process parameters and equipment compatibility"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def validate_process_parameters(self, process_input: ProcessInput) -> Dict[str, Any]:
        """
        Validate process parameters for completeness and reasonableness
        """
        validation_result = {
            "is_valid": True,
            "issues": [],
            "warnings": [],
            "recommendations": []
        }
        
        # Validate flow rate parameters
        if process_input.flow_rate_min is not None and process_input.flow_rate_max is not None:
            if process_input.flow_rate_min > process_input.flow_rate_max:
                validation_result["is_valid"] = False
                validation_result["issues"].append("Minimum flow rate cannot be greater than maximum flow rate")
        
        # Validate pressure parameters
        if process_input.pressure_min is not None and process_input.pressure_max is not None:
            if process_input.pressure_min > process_input.pressure_max:
                validation_result["is_valid"] = False
                validation_result["issues"].append("Minimum pressure cannot be greater than maximum pressure")
        
        # Validate temperature parameters
        if process_input.temperature_min is not None and process_input.temperature_max is not None:
            if process_input.temperature_min > process_input.temperature_max:
                validation_result["is_valid"] = False
                validation_result["issues"].append("Minimum temperature cannot be greater than maximum temperature")
        
        # Check for missing critical parameters
        critical_params = ["flow_rate_min", "flow_rate_max", "pressure_min", "pressure_max"]
        missing_params = []
        
        for param in critical_params:
            if getattr(process_input, param, None) is None:
                missing_params.append(param)
        
        if missing_params:
            validation_result["warnings"].append(f"Missing parameters: {', '.join(missing_params)}")
            validation_result["recommendations"].append("Consider providing missing parameters for better analysis")
        
        # Validate medium specification
        if process_input.medium is None:
            validation_result["warnings"].append("Process medium not specified")
            validation_result["recommendations"].append("Specify process medium for accurate equipment selection")
        
        # Validate safety class
        if process_input.safety_class is None:
            validation_result["warnings"].append("Safety class not specified for nuclear application")
            validation_result["recommendations"].append("Specify safety class for nuclear compliance")
        
        return validation_result
    
    async def validate_equipment_against_process(
        self,
        equipment_type: EquipmentType,
        process_input: ProcessInput
    ) -> ValidationResult:
        """
        Validate equipment parameters against process requirements
        """
        issues = []
        recommendations = []
        compliance_status = {}
        
        # Basic validation logic for different equipment types
        equipment_type_str = equipment_type.value if hasattr(equipment_type, 'value') else str(equipment_type)
        
        # Centrifugal pump validation
        if equipment_type_str == "centrifugal":
            compliance_status.update(self._validate_centrifugal_pump(process_input))
            if not compliance_status.get("flow_rate_compatible", True):
                issues.append("Centrifugal pump may not be suitable for required flow rate range")
                recommendations.append("Consider positive displacement pump for precise flow control")
        
        # Positive displacement validation
        elif equipment_type_str == "positive_displacement":
            compliance_status.update(self._validate_positive_displacement(process_input))
            if process_input.flow_rate_max and process_input.flow_rate_max > 5000:  # L/min example
                issues.append("High flow rate may not be suitable for positive displacement pumps")
        
        # Diaphragm pump validation
        elif equipment_type_str == "diaphragm":
            compliance_status.update(self._validate_diaphragm_pump(process_input))
            if not compliance_status.get("medium_compatible", True):
                recommendations.append("Verify diaphragm material compatibility with process medium")
        
        # Nuclear facility specific validation
        if process_input.safety_class:
            compliance_status.update(self._validate_nuclear_requirements(process_input))
            if not compliance_status.get("nuclear_compliant", True):
                issues.append("Equipment must meet nuclear safety requirements")
                recommendations.append("Ensure equipment is certified for nuclear applications")
        
        is_valid = len(issues) == 0
        validation_score = max(0.0, 1.0 - (len(issues) * 0.3))
        
        return ValidationResult(
            is_valid=is_valid,
            validation_score=validation_score,
            issues=issues,
            recommendations=recommendations,
            compliance_status=compliance_status
        )
    
    def _validate_centrifugal_pump(self, process_input: ProcessInput) -> Dict[str, bool]:
        """Validate centrifugal pump against process requirements"""
        return {
            "flow_rate_compatible": True,  # Centrifugal pumps handle wide flow ranges
            "pressure_compatible": process_input.pressure_max and process_input.pressure_max <= 100,  # Bar
            "efficiency_suitable": True
        }
    
    def _validate_positive_displacement(self, process_input: ProcessInput) -> Dict[str, bool]:
        """Validate positive displacement pump"""
        return {
            "flow_rate_compatible": True,
            "pressure_compatible": process_input.pressure_max and process_input.pressure_max <= 200,  # Bar
            "precise_control": True
        }
    
    def _validate_diaphragm_pump(self, process_input: ProcessInput) -> Dict[str, bool]:
        """Validate diaphragm pump"""
        return {
            "medium_compatible": process_input.medium is not None,
            "pressure_compatible": process_input.pressure_max and process_input.pressure_max <= 50,  # Bar
            "leak_free": True
        }
    
    def _validate_nuclear_requirements(self, process_input: ProcessInput) -> Dict[str, bool]:
        """Validate nuclear facility requirements"""
        return {
            "nuclear_compliant": process_input.safety_class is not None,
            "iaea_standards": True,
            "asme_pressure_vessel": process_input.pressure_max and process_input.pressure_max > 10
        }
