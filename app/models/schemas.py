"""
Pydantic schemas for API requests and responses
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class SafetyClass(str, Enum):
    """Equipment safety classification"""
    CLASS_1 = "Class 1"
    CLASS_2 = "Class 2" 
    CLASS_3 = "Class 3"
    NON_CLASSIFIED = "Non-Classified"


class EquipmentType(str, Enum):
    """Equipment types"""
    CENTRIFUGAL = "centrifugal"
    POSITIVE_DISPLACEMENT = "positive_displacement"
    DIAPHRAGM = "diaphragm"
    RECIPROCATING = "reciprocating"
    SCREW = "screw"
    GEAR = "gear"


class ProcessInput(BaseModel):
    """Process input parameters"""
    flow_rate_min: Optional[float] = Field(None, description="Minimum flow rate")
    flow_rate_max: Optional[float] = Field(None, description="Maximum flow rate")
    pressure_min: Optional[float] = Field(None, description="Minimum pressure")
    pressure_max: Optional[float] = Field(None, description="Maximum pressure")
    temperature_min: Optional[float] = Field(None, description="Minimum temperature")
    temperature_max: Optional[float] = Field(None, description="Maximum temperature")
    medium: Optional[str] = Field(None, description="Process medium")
    safety_class: Optional[SafetyClass] = Field(None, description="Safety classification")


class EquipmentSelectionRequest(BaseModel):
    """Request for equipment type determination"""
    process_parameters: ProcessInput
    additional_requirements: Optional[Dict[str, Any]] = Field(default_factory=dict)


class EquipmentValidationRequest(BaseModel):
    """Request for equipment validation"""
    process_parameters: ProcessInput
    selected_equipment_type: EquipmentType
    equipment_specifications: Optional[Dict[str, Any]] = Field(default_factory=dict)


class StandardClause(BaseModel):
    """Standard clause information"""
    clause_number: str
    title: str
    content: str
    requirements: Dict[str, Any] = Field(default_factory=dict)


class MaterialRecommendation(BaseModel):
    """Material recommendation"""
    material_type: str
    grade: Optional[str] = None
    specifications: Dict[str, Any] = Field(default_factory=dict)
    rationale: str


class QualificationTest(BaseModel):
    """Qualification test requirement"""
    test_name: str
    test_standard: str
    requirements: Dict[str, Any] = Field(default_factory=dict)
    frequency: Optional[str] = None


class StandardsMapping(BaseModel):
    """Standards mapping for equipment"""
    standard_code: str
    standard_name: str
    organization: str
    applicable_clauses: List[StandardClause] = Field(default_factory=list)
    material_recommendations: List[MaterialRecommendation] = Field(default_factory=list)
    qualification_tests: List[QualificationTest] = Field(default_factory=list)


class KPIMetrics(BaseModel):
    """Key Performance Indicators"""
    reliability_target: Optional[float] = None
    efficiency_target: Optional[float] = None
    maintenance_interval: Optional[str] = None
    expected_lifetime: Optional[str] = None


class EquipmentRecommendation(BaseModel):
    """Equipment recommendation response"""
    recommended_types: List[EquipmentType]
    reasoning: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    alternatives: List[EquipmentType] = Field(default_factory=list)


class ValidationResult(BaseModel):
    """Equipment validation result"""
    is_valid: bool
    validation_score: float = Field(ge=0.0, le=1.0)
    issues: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    compliance_status: Dict[str, bool] = Field(default_factory=dict)


class EngineeringResponse(BaseModel):
    """Complete engineering analysis response"""
    request_id: str
    timestamp: datetime
    
    # Equipment analysis
    equipment_analysis: Optional[EquipmentRecommendation] = None
    validation_result: Optional[ValidationResult] = None
    
    # Standards mapping
    applicable_standards: List[StandardsMapping] = Field(default_factory=list)
    
    # KPIs and recommendations
    kpi_metrics: KPIMetrics = Field(default_factory=KPIMetrics)
    
    # Summary
    summary: str
    traceability: Dict[str, Any] = Field(default_factory=dict)


class StandardsSearchRequest(BaseModel):
    """Request for standards search"""
    equipment_type: EquipmentType
    process_parameters: Optional[ProcessInput] = None
    standard_organizations: Optional[List[str]] = Field(default_factory=lambda: ["IAEA", "ASME", "RCC-E", "ISO"])


class StandardsSearchResponse(BaseModel):
    """Standards search response"""
    standards: List[StandardsMapping]
    search_summary: str
    total_matches: int
