from sqlalchemy import Column, Integer, String, DateTime, Text, LargeBinary, Float, Index
from sqlalchemy.sql import func
from database import Base


class Complaint(Base):
    """Complaint table model"""
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(String(50), unique=True, index=True, nullable=False)
    pothole_image = Column(LargeBinary, nullable=True)
    ward_no = Column(String(50), nullable=False, index=True)
    address_json = Column(Text, nullable=False)
    generated_meme = Column(Text, nullable=True)
    latitude = Column(Float, nullable=True, index=True)
    longitude = Column(Float, nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Create composite index for location-based queries
    __table_args__ = (
        Index('idx_complaints_location', 'latitude', 'longitude'),
        Index('idx_complaints_ward', 'ward_no'),
    )
