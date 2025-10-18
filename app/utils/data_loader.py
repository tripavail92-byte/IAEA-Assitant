"""
Data loading utilities for initial standards and equipment data
"""

from sqlalchemy.orm import Session
from app.models.standards import Standard, Clause
from app.models.equipment import Equipment
import json


def load_initial_standards_data(db: Session):
    """
    Load initial standards data into the database
    """
    
    # Sample IAEA Standards
    iaea_standards = [
        {
            "code": "IAEA-SSG-1",
            "name": "SSG-1",
            "title": "Seismic Design and Qualification of Nuclear Power Plants",
            "organization": "IAEA",
            "version": "2018",
            "scope": "Seismic design requirements for nuclear power plants",
            "applicable_equipment_types": ["centrifugal", "positive_displacement", "diaphragm"],
            "clauses": [
                {
                    "clause_number": "3.1",
                    "title": "General Requirements",
                    "content": "All safety-related equipment shall be designed to withstand seismic loads",
                    "requirements": {"seismic_qualification": True, "testing_required": True}
                }
            ]
        },
        {
            "code": "IAEA-NS-G-1.8",
            "name": "NS-G-1.8",
            "title": "Design of Emergency Power Systems for Nuclear Power Plants",
            "organization": "IAEA",
            "version": "2005",
            "scope": "Design requirements for emergency power systems",
            "applicable_equipment_types": ["centrifugal", "positive_displacement"],
            "clauses": [
                {
                    "clause_number": "4.2",
                    "title": "Pump Requirements",
                    "content": "Emergency cooling pumps must meet reliability requirements",
                    "requirements": {"reliability_target": 0.99, "testing_frequency": "quarterly"}
                }
            ]
        }
    ]
    
    # Sample ASME Standards
    asme_standards = [
        {
            "code": "ASME-BPVC-III",
            "name": "BPVC Section III",
            "title": "Rules for Construction of Nuclear Facility Components",
            "organization": "ASME",
            "version": "2023",
            "scope": "Construction requirements for nuclear facility components",
            "applicable_equipment_types": ["centrifugal", "positive_displacement", "diaphragm"],
            "clauses": [
                {
                    "clause_number": "NC-3234",
                    "title": "Quality Assurance",
                    "content": "All components shall be manufactured under a quality assurance program",
                    "requirements": {"qa_program": True, "certification_required": True}
                }
            ]
        }
    ]
    
    # Load standards into database
    for std_data in iaea_standards + asme_standards:
        existing_standard = db.query(Standard).filter(Standard.code == std_data["code"]).first()
        if not existing_standard:
            standard = Standard(
                code=std_data["code"],
                name=std_data["name"],
                title=std_data["title"],
                organization=std_data["organization"],
                version=std_data["version"],
                scope=std_data["scope"],
                applicable_equipment_types=json.dumps(std_data["applicable_equipment_types"])
            )
            db.add(standard)
            db.flush()  # Get the ID
            
            # Add clauses
            for clause_data in std_data.get("clauses", []):
                clause = Clause(
                    standard_id=standard.id,
                    clause_number=clause_data["clause_number"],
                    title=clause_data["title"],
                    content=clause_data["content"],
                    requirements=json.dumps(clause_data.get("requirements", {}))
                )
                db.add(clause)
    
    db.commit()


def load_initial_equipment_data(db: Session):
    """
    Load initial equipment data into the database
    """
    
    sample_equipment = [
        {
            "name": "Nuclear Grade Centrifugal Pump",
            "type": "centrifugal",
            "manufacturer": "Nuclear Pumps Inc.",
            "model": "NGC-100",
            "flow_rate_min": 100.0,
            "flow_rate_max": 5000.0,
            "pressure_min": 1.0,
            "pressure_max": 50.0,
            "temperature_min": -10.0,
            "temperature_max": 150.0,
            "medium": "water",
            "safety_class": "Class 1",
            "iaea_compliant": True,
            "asme_compliant": True,
            "description": "Nuclear grade centrifugal pump for safety-related applications"
        },
        {
            "name": "Positive Displacement Safety Pump",
            "type": "positive_displacement",
            "manufacturer": "Safety Systems Corp.",
            "model": "PDS-50",
            "flow_rate_min": 10.0,
            "flow_rate_max": 200.0,
            "pressure_min": 5.0,
            "pressure_max": 200.0,
            "temperature_min": -20.0,
            "temperature_max": 200.0,
            "medium": "coolant",
            "safety_class": "Class 2",
            "iaea_compliant": True,
            "asme_compliant": True,
            "description": "Positive displacement pump for precise safety system control"
        }
    ]
    
    for eq_data in sample_equipment:
        existing_equipment = db.query(Equipment).filter(
            Equipment.name == eq_data["name"],
            Equipment.model == eq_data["model"]
        ).first()
        
        if not existing_equipment:
            equipment = Equipment(**eq_data)
            db.add(equipment)
    
    db.commit()
