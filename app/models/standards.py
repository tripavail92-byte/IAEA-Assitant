"""
Standards database models
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Standard(Base):
    """Standards model"""
    __tablename__ = "standards"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)  # e.g., "IAEA SSG-1"
    code = Column(String(50), nullable=False, unique=True, index=True)  # e.g., "IAEA-SSG-1"
    organization = Column(String(50), nullable=False, index=True)  # IAEA, ASME, RCC-E, ISO
    title = Column(String(500), nullable=False)
    version = Column(String(20))
    publication_date = Column(DateTime)
    
    # Standards content
    scope = Column(Text)
    applicable_equipment_types = Column(Text)  # JSON array of equipment types
    clauses = Column(Text)  # JSON structure of all clauses
    
    # Material and testing requirements
    material_requirements = Column(Text)  # JSON structure
    testing_requirements = Column(Text)  # JSON structure
    qualification_requirements = Column(Text)  # JSON structure
    
    # Additional metadata
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    equipment_mappings = relationship("EquipmentStandardsMapping", back_populates="standard")


class Clause(Base):
    """Individual clauses within standards"""
    __tablename__ = "clauses"
    
    id = Column(Integer, primary_key=True, index=True)
    standard_id = Column(Integer, ForeignKey("standards.id"))
    clause_number = Column(String(20), nullable=False)
    title = Column(String(300))
    content = Column(Text, nullable=False)
    requirements = Column(Text)  # JSON structure of requirements
    test_requirements = Column(Text)  # JSON structure of test requirements
    
    # Relationships
    standard = relationship("Standard")
