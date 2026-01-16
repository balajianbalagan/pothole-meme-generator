from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ComplaintBase(BaseModel):
    complaint_id: str
    ward_no: str
    address_json: str


class ComplaintCreate(ComplaintBase):
    pothole_image: Optional[bytes] = None


class ComplaintUpdate(BaseModel):
    ward_no: Optional[str] = None
    address_json: Optional[str] = None
    pothole_image: Optional[bytes] = None
    generated_meme: Optional[str] = None


class ComplaintResponse(ComplaintBase):
    id: int
    pothole_image: Optional[bytes] = None
    generated_meme: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CouncillorBase(BaseModel):
    ward_id: str
    name: str


class CouncillorCreate(CouncillorBase):
    image_url: Optional[str] = None
    contact: Optional[str] = None
    zone: Optional[str] = None


class CouncillorUpdate(BaseModel):
    name: Optional[str] = None
    image_url: Optional[str] = None
    contact: Optional[str] = None
    zone: Optional[str] = None


class CouncillorResponse(CouncillorBase):
    id: int
    image_url: Optional[str] = None
    contact: Optional[str] = None
    zone: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CouncillorSimple(BaseModel):
    """Simplified councillor response without timestamps"""
    id: Optional[int] = None
    ward_id: str
    name: str
    image_url: Optional[str] = None
    contact: Optional[str] = None
    zone: Optional[str] = None
    complaint_count: int = 0
    latest_generated_meme: Optional[str] = None


class ComplaintUploadResponse(BaseModel):
    """Response for complaint upload endpoint with councillor details"""
    complaint_id: str
    ward_no: str
    address_json: dict
    councillor: Optional[CouncillorSimple] = None
    generated_meme: Optional[str] = None
    message: str
    twitter_share_text: Optional[str] = None
    whatsapp_share_text: Optional[str] = None


class ComplaintGalleryResponse(ComplaintBase):
    """Response for gallery endpoint - excludes binary image data"""
    id: int
    generated_meme: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LeaderboardEntryResponse(BaseModel):
    """Single entry in the leaderboard - grouped by ward"""
    rank: int
    ward_no: str
    councillor_name: str
    councillor_zone: Optional[str] = None
    complaint_count: int
    meme_image_url: Optional[str] = None
    contact: Optional[str] = None


class LeaderboardResponse(BaseModel):
    """Complete leaderboard response"""
    total_councillors: int
    total_complaints: int
    entries: list[LeaderboardEntryResponse]
