from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.db.mongo import get_db
from app.dependencies.auth import get_current_user_id
from app.schemas.event import EventCreate, EventOut, EventUpdate

router = APIRouter(prefix="/api/events", tags=["Events"])


def _serialize(doc: dict) -> EventOut:
    return EventOut(
        id=str(doc["_id"]),
        title=doc["title"],
        description=doc.get("description"),
        starts_at=doc["starts_at"],
        ends_at=doc.get("ends_at"),
        location=doc.get("location"),
        owner_id=doc["owner_id"],
        created_at=doc["created_at"],
    )


@router.get("", response_model=list[EventOut])
async def list_events(user_id: str = Depends(get_current_user_id)):
    db = get_db()
    cursor = db["events"].find({"owner_id": user_id}).sort("starts_at", 1)
    return [_serialize(doc) async for doc in cursor]


@router.post("", response_model=EventOut, status_code=status.HTTP_201_CREATED)
async def create_event(payload: EventCreate, user_id: str = Depends(get_current_user_id)):
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        **payload.model_dump(),
        "owner_id": user_id,
        "created_at": now,
    }
    res = await db["events"].insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize(doc)


@router.patch("/{event_id}", response_model=EventOut)
async def update_event(
    event_id: str, payload: EventUpdate, user_id: str = Depends(get_current_user_id)
):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event id")
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}

    db = get_db()
    doc = await db["events"].find_one_and_update(
        {"_id": ObjectId(event_id), "owner_id": user_id},
        {"$set": updates},
        return_document=True,
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return _serialize(doc)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(event_id: str, user_id: str = Depends(get_current_user_id)):
    if not ObjectId.is_valid(event_id):
        raise HTTPException(status_code=400, detail="Invalid event id")
    db = get_db()
    res = await db["events"].delete_one({"_id": ObjectId(event_id), "owner_id": user_id})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Event not found")
