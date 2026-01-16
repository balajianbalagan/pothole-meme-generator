from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from models import Complaint
from schemas import ComplaintCreate, ComplaintUpdate


# Complaint CRUD Operations

def create_complaint(db: Session, complaint: ComplaintCreate) -> Complaint:
    """Create a new complaint"""
    db_complaint = Complaint(
        complaint_id=complaint.complaint_id,
        pothole_image=complaint.pothole_image,
        ward_no=complaint.ward_no,
        address_json=complaint.address_json,
    )
    db.add(db_complaint)
    db.commit()
    db.refresh(db_complaint)
    return db_complaint


def get_complaint(db: Session, complaint_id: int) -> Complaint | None:
    """Get complaint by ID"""
    return db.query(Complaint).filter(Complaint.id == complaint_id).first()


def get_complaint_by_complaint_id(db: Session, complaint_id: str) -> Complaint | None:
    """Get complaint by complaint_id"""
    return db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()


def get_all_complaints(db: Session, skip: int = 0, limit: int = 100) -> list[Complaint]:
    """Get all complaints with pagination"""
    return db.query(Complaint).offset(skip).limit(limit).all()


def get_complaints_by_ward(db: Session, ward_no: str) -> list[Complaint]:
    """Get complaints by ward number"""
    return db.query(Complaint).filter(Complaint.ward_no == ward_no).all()


def update_complaint(db: Session, complaint_id: int, complaint_update: ComplaintUpdate) -> Complaint | None:
    """Update complaint"""
    db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not db_complaint:
        return None

    update_data = complaint_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_complaint, key, value)

    db.commit()
    db.refresh(db_complaint)
    return db_complaint


def delete_complaint(db: Session, complaint_id: int) -> bool:
    """Delete complaint"""
    db_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not db_complaint:
        return False

    db.delete(db_complaint)
    db.commit()
    return True



def get_complaint_by_id(db: Session, complaint_id: str) -> Complaint | None:
    """Get a complaint by its ID"""
    return db.query(Complaint).filter(Complaint.complaint_id == complaint_id).first()


# Leaderboard & Ward Analytics (built from Complaint data, not from Councillor table)

def get_ward_complaint_count(db: Session, ward_no: str) -> int:
    """Get total complaint count for a specific ward"""
    return db.query(func.count(Complaint.id)).filter(
        Complaint.ward_no == ward_no
    ).scalar() or 0


def get_latest_meme_for_ward(db: Session, ward_no: str) -> str | None:
    """Get the latest generated meme filename for a ward"""
    latest_complaint = (
        db.query(Complaint)
        .filter(Complaint.ward_no == ward_no, Complaint.generated_meme.isnot(None))
        .order_by(desc(Complaint.created_at))
        .first()
    )
    return latest_complaint.generated_meme if latest_complaint else None


def get_leaderboard(db: Session, limit: int = 50, offset: int = 0):
    """
    Build leaderboard from complaint data grouped by ward.
    Returns list of dicts with ward info and complaint counts.
    """
    # Get all unique wards with their complaint counts
    ward_stats = (
        db.query(
            Complaint.ward_no,
            func.count(Complaint.id).label('complaint_count')
        )
        .group_by(Complaint.ward_no)
        .order_by(desc(func.count(Complaint.id)))
        .offset(offset)
        .limit(limit)
        .all()
    )

    # For each ward, get the latest meme
    results = []
    for ward_no, complaint_count in ward_stats:
        latest_meme = get_latest_meme_for_ward(db, ward_no)
        results.append({
            'ward_no': ward_no,
            'complaint_count': complaint_count,
            'latest_generated_meme': latest_meme
        })

    return results


def get_total_unique_wards(db: Session) -> int:
    """Get total count of unique wards with complaints"""
    return db.query(
        func.count(func.distinct(Complaint.ward_no))
    ).scalar() or 0


def get_total_complaints(db: Session) -> int:
    """Get total count of all complaints"""
    return db.query(func.count(Complaint.id)).scalar() or 0
