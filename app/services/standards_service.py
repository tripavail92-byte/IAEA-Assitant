"""
Standards service for handling standards mapping and search
"""

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.schemas import (
    StandardsMapping,
    StandardClause,
    MaterialRecommendation,
    QualificationTest,
    EquipmentType,
    ProcessInput
)
from app.models.standards import Standard, Clause
from app.models.equipment import EquipmentStandardsMapping
import json


class StandardsService:
    """Service for standards mapping and search"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def search_applicable_standards(
        self,
        equipment_type: EquipmentType,
        process_parameters: Optional[ProcessInput] = None,
        standard_organizations: Optional[List[str]] = None
    ) -> List[StandardsMapping]:
        """
        Search for applicable standards based on equipment type and process parameters
        """
        if standard_organizations is None:
            standard_organizations = ["IAEA", "ASME", "RCC-E", "ISO"]
        
        # Query standards based on organization and equipment type
        query = self.db.query(Standard).filter(
            and_(
                Standard.organization.in_(standard_organizations),
                Standard.is_active == True
            )
        )
        
        standards = query.all()
        mappings = []
        
        for standard in standards:
            # Check if this standard applies to the equipment type
            if self._is_standard_applicable(standard, equipment_type, process_parameters):
                mapping = await self._create_standards_mapping(standard, equipment_type)
                if mapping:
                    mappings.append(mapping)
        
        return mappings
    
    async def get_standards_by_organization(self, organization_code: str) -> List[Dict[str, Any]]:
        """
        Get all standards for a specific organization
        """
        standards = self.db.query(Standard).filter(
            and_(
                Standard.organization == organization_code,
                Standard.is_active == True
            )
        ).all()
        
        result = []
        for standard in standards:
            result.append({
                "id": standard.id,
                "code": standard.code,
                "name": standard.name,
                "title": standard.title,
                "version": standard.version,
                "description": standard.description
            })
        
        return result
    
    async def get_standards_for_equipment(
        self,
        equipment_type: str,
        process_parameters: Dict[str, Any]
    ) -> List[StandardsMapping]:
        """
        Get standards that are applicable to specific equipment
        """
        # This would typically involve more complex logic
        # For now, return a basic implementation
        
        # Query for standards that might be applicable
        standards = self.db.query(Standard).filter(Standard.is_active == True).all()
        
        mappings = []
        for standard in standards:
            if self._is_standard_applicable_to_equipment(standard, equipment_type):
                mapping = await self._create_standards_mapping_from_standard(standard)
                if mapping:
                    mappings.append(mapping)
        
        return mappings
    
    def _is_standard_applicable(
        self,
        standard: Standard,
        equipment_type: EquipmentType,
        process_parameters: Optional[ProcessInput]
    ) -> bool:
        """
        Determine if a standard is applicable to the given equipment and process
        """
        # Logic to determine applicability
        # This would be more sophisticated in a real implementation
        
        # Check if equipment type is in applicable equipment types
        if standard.applicable_equipment_types:
            try:
                applicable_types = json.loads(standard.applicable_equipment_types)
                equipment_type_str = equipment_type.value if hasattr(equipment_type, 'value') else str(equipment_type)
                return equipment_type_str in applicable_types
            except json.JSONDecodeError:
                pass
        
        # Default: assume applicable for nuclear-related standards
        return standard.organization in ["IAEA", "ASME"] or "nuclear" in standard.title.lower()
    
    def _is_standard_applicable_to_equipment(self, standard: Standard, equipment_type: str) -> bool:
        """
        Check if standard is applicable to equipment type
        """
        # Basic implementation - would be more sophisticated in practice
        nuclear_equipment_types = ["centrifugal", "positive_displacement", "diaphragm"]
        return equipment_type in nuclear_equipment_types
    
    async def _create_standards_mapping(
        self,
        standard: Standard,
        equipment_type: EquipmentType
    ) -> Optional[StandardsMapping]:
        """
        Create standards mapping from database standard
        """
        try:
            # Get clauses for this standard
            clauses = self.db.query(Clause).filter(Clause.standard_id == standard.id).all()
            
            standard_clauses = []
            for clause in clauses:
                standard_clauses.append(StandardClause(
                    clause_number=clause.clause_number,
                    title=clause.title or "",
                    content=clause.content,
                    requirements=json.loads(clause.requirements) if clause.requirements else {}
                ))
            
            # Parse material recommendations
            material_recommendations = []
            if standard.material_requirements:
                try:
                    material_data = json.loads(standard.material_requirements)
                    for material in material_data:
                        material_recommendations.append(MaterialRecommendation(
                            material_type=material.get("type", ""),
                            grade=material.get("grade"),
                            specifications=material.get("specifications", {}),
                            rationale=material.get("rationale", "")
                        ))
                except json.JSONDecodeError:
                    pass
            
            # Parse qualification tests
            qualification_tests = []
            if standard.testing_requirements:
                try:
                    test_data = json.loads(standard.testing_requirements)
                    for test in test_data:
                        qualification_tests.append(QualificationTest(
                            test_name=test.get("name", ""),
                            test_standard=test.get("standard", ""),
                            requirements=test.get("requirements", {}),
                            frequency=test.get("frequency")
                        ))
                except json.JSONDecodeError:
                    pass
            
            return StandardsMapping(
                standard_code=standard.code,
                standard_name=standard.name,
                organization=standard.organization,
                applicable_clauses=standard_clauses,
                material_recommendations=material_recommendations,
                qualification_tests=qualification_tests
            )
            
        except Exception as e:
            # Log error and return None
            return None
    
    async def _create_standards_mapping_from_standard(self, standard: Standard) -> Optional[StandardsMapping]:
        """
        Create basic standards mapping from standard data
        """
        return StandardsMapping(
            standard_code=standard.code,
            standard_name=standard.name,
            organization=standard.organization,
            applicable_clauses=[],
            material_recommendations=[],
            qualification_tests=[]
        )
