from fastapi import FastAPI, HTTPException
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from app.models import Note, NoteUpdate
from app.database import notes_collection

app = FastAPI()

# Helper function
def note_serializer(note) -> dict:
    return {
        "id": str(note["_id"]),
        "title": note["title"],
        "content": note["content"],
    }

def build_note_id_query(note_id: str) -> dict:
    if ObjectId.is_valid(note_id):
        return {"$or": [{"_id": note_id}, {"_id": ObjectId(note_id)}]}
    return {"_id": note_id}

@app.get("/")
def home():
    return {"message": "Notes API running 🚀"}

@app.post("/notes")
def create_note(note: Note):
    payload = note.dict(exclude_none=True)
    custom_id = payload.pop("id", None)
    if custom_id is not None:
        payload["_id"] = custom_id

    try:
        result = notes_collection.insert_one(payload)
    except DuplicateKeyError:
        raise HTTPException(status_code=400, detail="Note id already exists")

    new_note = notes_collection.find_one({"_id": result.inserted_id})
    return note_serializer(new_note)

@app.get("/notes")
def get_notes():
    notes = notes_collection.find()
    return [note_serializer(note) for note in notes]

@app.get("/notes/{note_id}")
def get_note(note_id: str):
    note = notes_collection.find_one(build_note_id_query(note_id))
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note_serializer(note)

@app.put("/notes/{note_id}")
def update_note(note_id: str, note: NoteUpdate):
    update_data = note.dict(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    result = notes_collection.update_one(
        build_note_id_query(note_id),
        {"$set": update_data},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")

    updated_note = notes_collection.find_one(build_note_id_query(note_id))
    return note_serializer(updated_note)

@app.delete("/notes/{note_id}")
def delete_note(note_id: str):
    result = notes_collection.delete_one(build_note_id_query(note_id))
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Note not found")
    return {"message": "Note deleted"}
