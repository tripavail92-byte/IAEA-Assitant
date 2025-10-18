"""
Equipment database models
"""

from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Equipment(Base):
    """Equipment model"""
    __tablename__ = "equipment"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    type = Column(String(50), nullable=False, index=True)  # centrifugal, PD, diaphragm, etc.
    manufacturer = Column(String(100))
    model = Column(String(100))
    
    # Process parameters
    flow_rate_min = Column(Float)
    flow_rate_max = Column(Float)
    pressure_min = Column(Float)
    pressure_max = Column(Float)
    temperature_min = Column(Float)
    temperature_max = Column(Float)
    medium = Column(String(100))
    safety_class = Column(String(50))
    
    # Standards compliance
    iaea_compliant = Column(Boolean, default=False)
    asme_compliant = Column(Boolean, default=False)
    rcc_e_compliant = Column(Boolean, default=False)
    iso_compliant = Column(Boolean, default=False)
    
    # Additional metadata
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    standards_mappings = relationship("EquipmentStandardsMapping", back_populates="equipment")


class EquipmentStandardsMapping(Base):
    """Mapping between equipment and applicable standards"""
    __tablename__ = "equipment_standards_mapping"
    
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"))
    standard_id = Column(Integer, ForeignKey("standards.id"))
    applicable_clauses = Column(Text)  # JSON string of applicable clauses
    material_recommendations = Column(Text)  # JSON string of material recommendations
    qualification_tests = Column(Text)  # JSON string of required tests
    
    # Relationships
    equipment = relationship("Equipment", back_populates="standards_mappings")
    standard = relationship("Standard", back_populates="equipment_mappings")
