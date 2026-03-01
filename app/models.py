from pydantic import BaseModel

class Note(BaseModel):
    id: str | None = None
    title: str
    content: str

class NoteUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
