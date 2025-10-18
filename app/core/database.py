"""
Database configuration and initialization
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Create database engine
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# Create session maker
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database tables"""
    # Import all models here to ensure they are registered
    from app.models.equipment import Equipment, EquipmentStandardsMapping
    from app.models.standards import Standard, Clause
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    # Load initial data if tables are empty
    db = SessionLocal()
    try:
        from app.utils.data_loader import load_initial_standards_data, load_initial_equipment_data
        
        # Check if we need to load initial data
        if db.query(Standard).count() == 0:
            load_initial_standards_data(db)
            print("Loaded initial standards data")
            
        if db.query(Equipment).count() == 0:
            load_initial_equipment_data(db)
            print("Loaded initial equipment data")
            
    finally:
        db.close()
