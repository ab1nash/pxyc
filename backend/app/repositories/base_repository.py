"""
Base repository class with common CRUD operations
"""
from typing import TypeVar, Generic, Type, Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.database import Base

T = TypeVar('T', bound=Base)


class BaseRepository(Generic[T]):
    """Base repository class with common CRUD operations"""

    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model

    def create(self, obj_in: Dict[str, Any]) -> T:
        """Create a new record"""
        # Auto-generate claim_number if this is a Claim and claim_number not provided
        if self.model.__tablename__ == "claims" and "claim_number" not in obj_in:
            from datetime import datetime

            # Generate claim number: CLM-YYYYMMDD-XXXX format
            date_str = datetime.utcnow().strftime("%Y%m%d")
            # Get count of claims created today for this clinic
            from app.models.database_models import Claim

            today_count = (
                self.db.query(Claim)
                .filter(
                    Claim.clinic_id == obj_in.get("clinic_id", "unknown"),
                    Claim.claim_number.like(f"CLM-{date_str}%"),
                )
                .count()
            )
            obj_in["claim_number"] = f"CLM-{date_str}-{today_count + 1:04d}"

        db_obj = self.model(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def get(self, id: str, clinic_id: str) -> Optional[T]:
        """Get a record by ID with clinic isolation"""
        return self.db.query(self.model).filter(
            and_(
                self.model.id == id,
                self.model.clinic_id == clinic_id
            )
        ).first()

    def get_multi(
        self, 
        clinic_id: str, 
        skip: int = 0, 
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[T]:
        """Get multiple records with pagination and filtering"""
        query = self.db.query(self.model).filter(
            self.model.clinic_id == clinic_id
        )

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)

        return query.offset(skip).limit(limit).all()

    def update(self, id: str, clinic_id: str, obj_in: Dict[str, Any]) -> Optional[T]:
        """Update a record"""
        db_obj = self.get(id, clinic_id)
        if not db_obj:
            return None

        for key, value in obj_in.items():
            if hasattr(db_obj, key):
                setattr(db_obj, key, value)

        self.db.commit()
        self.db.refresh(db_obj)
        return db_obj

    def delete(self, id: str, clinic_id: str) -> bool:
        """Delete a record"""
        db_obj = self.get(id, clinic_id)
        if not db_obj:
            return False

        self.db.delete(db_obj)
        self.db.commit()
        return True

    def search(
        self, 
        clinic_id: str, 
        search_term: str, 
        search_fields: List[str],
        skip: int = 0,
        limit: int = 100
    ) -> List[T]:
        """Search records by text in specified fields"""
        query = self.db.query(self.model).filter(
            self.model.clinic_id == clinic_id
        )

        search_conditions = []
        for field in search_fields:
            if hasattr(self.model, field):
                search_conditions.append(
                    getattr(self.model, field).ilike(f"%{search_term}%")
                )

        if search_conditions:
            from sqlalchemy import or_
            query = query.filter(or_(*search_conditions))

        return query.offset(skip).limit(limit).all()

    def count(self, clinic_id: str, filters: Optional[Dict[str, Any]] = None) -> int:
        """Count records with optional filtering"""
        query = self.db.query(self.model).filter(
            self.model.clinic_id == clinic_id
        )

        if filters:
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.filter(getattr(self.model, key) == value)

        return query.count()
