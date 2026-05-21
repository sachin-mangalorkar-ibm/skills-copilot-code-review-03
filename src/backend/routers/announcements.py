"""
Announcement endpoints for the High School Management System API
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import List, Optional
from datetime import datetime
from ..database import db

router = APIRouter(
    prefix="/announcements",
    tags=["announcements"]
)

announcements_collection = db['announcements']


def announcement_serializer(announcement):
    return {
        "id": str(announcement.get("_id")),
        "message": announcement.get("message"),
        "start_date": announcement.get("start_date"),
        "end_date": announcement.get("end_date"),
    }

@router.get("/", response_model=List[dict])
def get_announcements():
    """Get all announcements (optionally filter by date)"""
    now = datetime.utcnow().isoformat()
    announcements = announcements_collection.find({
        "$or": [
            {"end_date": {"$gte": now}},
            {"end_date": None}
        ]
    })
    return [announcement_serializer(a) for a in announcements]

@router.post("/", response_model=dict)
def create_announcement(message: str, end_date: str, start_date: Optional[str] = None):
    """Create a new announcement"""
    if not message or not end_date:
        raise HTTPException(status_code=400, detail="Message and expiration date are required.")
    doc = {
        "message": message,
        "start_date": start_date,
        "end_date": end_date
    }
    result = announcements_collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return announcement_serializer(doc)

@router.put("/{announcement_id}", response_model=dict)
def update_announcement(announcement_id: str, message: Optional[str] = None, end_date: Optional[str] = None, start_date: Optional[str] = None):
    """Update an announcement"""
    update = {}
    if message is not None:
        update["message"] = message
    if end_date is not None:
        update["end_date"] = end_date
    if start_date is not None:
        update["start_date"] = start_date
    if not update:
        raise HTTPException(status_code=400, detail="No update fields provided.")
    result = announcements_collection.update_one({"_id": announcement_id}, {"$set": update})
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found.")
    doc = announcements_collection.find_one({"_id": announcement_id})
    return announcement_serializer(doc)

@router.delete("/{announcement_id}")
def delete_announcement(announcement_id: str):
    """Delete an announcement"""
    result = announcements_collection.delete_one({"_id": announcement_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Announcement not found.")
    return JSONResponse(content={"detail": "Deleted"})
