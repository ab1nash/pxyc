"""
Level 1 Gate Test - Unit Tests Health Check
This test must pass before running unit tests.

This gate checks:
- Basic unit test functionality
- Model instantiation
- Service layer imports
- Core business logic availability
"""
import pytest
from datetime import datetime


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.unit
def test_models_import():
    """Verify core models can be imported"""
    try:
        from app.models import Patient, Session, Claim, User
        assert Patient
        assert Session
        assert Claim
        assert User
    except Exception as e:
        pytest.fail(f"Failed to import models: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.unit
def test_services_import():
    """Verify services can be imported"""
    try:
        from app.services import ai
        assert ai
    except Exception as e:
        pytest.fail(f"Failed to import services: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.unit
def test_schemas_import():
    """Verify schemas can be imported"""
    try:
        from app.schemas import PatientBase, SessionBase
        assert PatientBase
        assert SessionBase
    except Exception as e:
        pytest.fail(f"Failed to import schemas: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.unit
def test_basic_validation():
    """Test basic pydantic validation works"""
    try:
        from pydantic import BaseModel, ValidationError
        
        class TestModel(BaseModel):
            name: str
            age: int
        
        # Valid case
        obj = TestModel(name="Test", age=30)
        assert obj.name == "Test"
        
        # Invalid case
        with pytest.raises(ValidationError):
            TestModel(name="Test", age="invalid")
            
    except Exception as e:
        pytest.fail(f"Validation test failed: {e}")


@pytest.mark.gate
@pytest.mark.gate_l1
@pytest.mark.unit
def test_database_operations():
    """Test basic database operations work"""
    try:
        from sqlalchemy import create_engine, Column, Integer, String
        from sqlalchemy.ext.declarative import declarative_base
        from sqlalchemy.orm import sessionmaker
        
        Base = declarative_base()
        
        class TestTable(Base):
            __tablename__ = "test_table"
            id = Column(Integer, primary_key=True)
            name = Column(String)
        
        engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(bind=engine)
        
        Session = sessionmaker(bind=engine)
        session = Session()
        
        # Insert
        test_obj = TestTable(name="test")
        session.add(test_obj)
        session.commit()
        
        # Query
        result = session.query(TestTable).first()
        assert result.name == "test"
        
        session.close()
        engine.dispose()
        
    except Exception as e:
        pytest.fail(f"Database operations test failed: {e}")

