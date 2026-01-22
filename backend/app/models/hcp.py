from sqlalchemy import Column, String, Text, Date, Enum
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel

class Specialty(enum.Enum):
    CARDIOLOGY = "cardiology"
    DERMATOLOGY = "dermatology"
    ENDOCRINOLOGY = "endocrinology"
    GASTROENTEROLOGY = "gastroenterology"
    HEMATOLOGY = "hematology"
    INFECTIOUS_DISEASE = "infectious_disease"
    NEUROLOGY = "neurology"
    ONCOLOGY = "oncology"
    PEDIATRICS = "pediatrics"
    PSYCHIATRY = "psychiatry"
    RHEUMATOLOGY = "rheumatology"
    OTHER = "other"

class HCP(BaseModel):
    __tablename__ = "hcps"

    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True)
    phone = Column(String(20))
    specialty = Column(Enum(Specialty), nullable=False)
    license_number = Column(String(50), unique=True)
    institution = Column(String(255))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(50))
    zip_code = Column(String(20))
    country = Column(String(100), default="US")

    # Relationships
    interactions = relationship("Interaction", back_populates="hcp")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<HCP(id={self.id}, name='{self.full_name}', specialty='{self.specialty.value}')>"