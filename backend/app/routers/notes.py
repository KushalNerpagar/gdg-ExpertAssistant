from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.db.mongo import get_db
from app.dependencies.auth import get_current_user_id
from app.schemas.note import NoteCreate, NoteOut, NoteUpdate

router = APIRouter(prefix="/api/notes", tags=["Notes"])


def _serialize(doc: dict) -> NoteOut:
    return NoteOut(
        id=str(doc["_id"]),
        title=doc["title"],
        content=doc["content"],
        tags=doc.get("tags", []),
        category_id=doc.get("category_id"),
        owner_id=doc["owner_id"],
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


@router.get("", response_model=list[NoteOut])
async def list_notes(user_id: str = Depends(get_current_user_id)):
    db = get_db()
    cursor = db["notes"].find({"owner_id": user_id}).sort("updated_at", -1)
    return [_serialize(doc) async for doc in cursor]


@router.post("", response_model=NoteOut, status_code=status.HTTP_201_CREATED)
async def create_note(payload: NoteCreate, user_id: str = Depends(get_current_user_id)):
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        **payload.model_dump(),
        "owner_id": user_id,
        "created_at": now,
        "updated_at": now,
    }
    res = await db["notes"].insert_one(doc)
    doc["_id"] = res.inserted_id
    return _serialize(doc)


@router.patch("/{note_id}", response_model=NoteOut)
async def update_note(
    note_id: str, payload: NoteUpdate, user_id: str = Depends(get_current_user_id)
):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note id")
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    updates["updated_at"] = datetime.now(timezone.utc)

    db = get_db()
    doc = await db["notes"].find_one_and_update(
        {"_id": ObjectId(note_id), "owner_id": user_id},
        {"$set": updates},
        return_document=True,
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return _serialize(doc)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(note_id: str, user_id: str = Depends(get_current_user_id)):
    if not ObjectId.is_valid(note_id):
        raise HTTPException(status_code=400, detail="Invalid note id")
    db = get_db()
    res = await db["notes"].delete_one({"_id": ObjectId(note_id), "owner_id": user_id})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
