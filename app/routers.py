"""API routers for Notes and Tags."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user_id
from app.crud import (
    create_note,
    create_tag,
    delete_note,
    delete_tag,
    get_note,
    get_notes,
    get_tag,
    get_tag_by_name,
    get_tags,
    update_note,
    update_tag,
)
from app.database import get_db
from app.models import Tag
from app.schemas import NoteCreate, NoteResponse, NoteUpdate, TagCreate, TagResponse
from app.security import sanitize_input

router = APIRouter()


# Notes CRUD
@router.post("/notes", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
def create_note_endpoint(
    note: NoteCreate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    """Create a new note (owner-only)."""
    # Sanitize inputs
    note_data = note.model_dump(exclude={"tag_names"})
    note_data["title"] = sanitize_input(note_data["title"], max_length=200)
    note_data["body"] = sanitize_input(note_data["body"], max_length=10000)

    # Sanitize tag names
    sanitized_tags = [sanitize_input(tag, max_length=50) for tag in note.tag_names]

    return create_note(db, note_data, current_user_id, sanitized_tags)


@router.get("/notes", response_model=List[NoteResponse])
def get_notes_endpoint(
    tag: str | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    """Get notes for current user, optionally filtered by tag."""
    return get_notes(db, current_user_id, tag, skip, limit)


@router.get("/notes/{note_id}", response_model=NoteResponse)
def get_note_endpoint(
    note_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    """Get a note by ID (owner-only)."""
    note = get_note(db, note_id, current_user_id)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    return note


@router.put("/notes/{note_id}", response_model=NoteResponse)
def update_note_endpoint(
    note_id: int,
    note: NoteUpdate,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    """Update a note (owner-only)."""
    db_note = get_note(db, note_id, current_user_id)
    if not db_note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    note_data = note.model_dump(exclude_unset=True, exclude={"tag_names"})
    tag_names = note.tag_names if note.tag_names is not None else None
    return update_note(db, db_note, note_data, tag_names)


@router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note_endpoint(
    note_id: int,
    db: Session = Depends(get_db),
    current_user_id: int = Depends(get_current_user_id),
):
    """Delete a note (owner-only)."""
    db_note = get_note(db, note_id, current_user_id)
    if not db_note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Note not found"
        )
    delete_note(db, db_note)
    return None


# Tags CRUD
@router.post("/tags", response_model=TagResponse, status_code=status.HTTP_201_CREATED)
def create_tag_endpoint(
    tag: TagCreate,
    db: Session = Depends(get_db),
):
    """Create a new tag."""
    # Sanitize tag name
    sanitized_name = sanitize_input(tag.name, max_length=50)
    if not sanitized_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Tag name cannot be empty"
        )

    # Check if tag already exists (case-insensitive)
    existing_tag = db.query(Tag).filter(Tag.name.ilike(sanitized_name)).first()
    if existing_tag:
        # Return existing tag instead of error
        return existing_tag
    return create_tag(db, sanitized_name)


@router.get("/tags", response_model=List[TagResponse])
def get_tags_endpoint(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """Get all tags."""
    return get_tags(db, skip, limit)


@router.get("/tags/{tag_id}", response_model=TagResponse)
def get_tag_endpoint(
    tag_id: int,
    db: Session = Depends(get_db),
):
    """Get a tag by ID."""
    tag = get_tag(db, tag_id)
    if not tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
    return tag


@router.put("/tags/{tag_id}", response_model=TagResponse)
def update_tag_endpoint(
    tag_id: int,
    tag: TagCreate,
    db: Session = Depends(get_db),
):
    """Update a tag."""
    db_tag = get_tag(db, tag_id)
    if not db_tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
    existing_tag = get_tag_by_name(db, tag.name)
    if existing_tag and existing_tag.id != tag_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tag with this name already exists",
        )
    return update_tag(db, db_tag, tag.name)


@router.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag_endpoint(
    tag_id: int,
    db: Session = Depends(get_db),
):
    """Delete a tag."""
    db_tag = get_tag(db, tag_id)
    if not db_tag:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Tag not found"
        )
    delete_tag(db, db_tag)
    return None
