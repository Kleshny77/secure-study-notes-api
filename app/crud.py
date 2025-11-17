"""CRUD operations for Notes and Tags."""

from sqlalchemy.orm import Session

from app.models import Note, Tag


def get_note(db: Session, note_id: int, user_id: int) -> Note | None:
    """Get note by ID, ensuring it belongs to the user."""
    return db.query(Note).filter(Note.id == note_id, Note.owner_id == user_id).first()


def get_notes(
    db: Session,
    user_id: int,
    tag_name: str | None = None,
    skip: int = 0,
    limit: int = 100,
):
    """Get notes for a user, optionally filtered by tag."""
    query = db.query(Note).filter(Note.owner_id == user_id)
    if tag_name:
        query = query.join(Note.tags).filter(Tag.name == tag_name)
    return query.offset(skip).limit(limit).all()


def create_note(
    db: Session, note_data: dict, user_id: int, tag_names: list[str] = None
):
    """Create a new note with tags."""
    note = Note(
        title=note_data["title"],
        body=note_data["body"],
        owner_id=user_id,
    )
    if tag_names:
        tags = []
        for tag_name in tag_names:
            tag = db.query(Tag).filter(Tag.name == tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.add(tag)
            tags.append(tag)
        note.tags = tags
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


def update_note(
    db: Session, note: Note, note_data: dict, tag_names: list[str] | None = None
):
    """Update a note."""
    if "title" in note_data and note_data["title"] is not None:
        note.title = note_data["title"]
    if "body" in note_data and note_data["body"] is not None:
        note.body = note_data["body"]
    if tag_names is not None:
        tags = []
        for tag_name in tag_names:
            tag = db.query(Tag).filter(Tag.name == tag_name).first()
            if not tag:
                tag = Tag(name=tag_name)
                db.add(tag)
            tags.append(tag)
        note.tags = tags
    db.commit()
    db.refresh(note)
    return note


def delete_note(db: Session, note: Note):
    """Delete a note."""
    db.delete(note)
    db.commit()


def get_tag(db: Session, tag_id: int) -> Tag | None:
    """Get tag by ID."""
    return db.query(Tag).filter(Tag.id == tag_id).first()


def get_tag_by_name(db: Session, tag_name: str) -> Tag | None:
    """Get tag by name."""
    return db.query(Tag).filter(Tag.name == tag_name).first()


def get_tags(db: Session, skip: int = 0, limit: int = 100):
    """Get all tags."""
    return db.query(Tag).offset(skip).limit(limit).all()


def create_tag(db: Session, tag_name: str) -> Tag:
    """Create a new tag."""
    tag = Tag(name=tag_name)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def update_tag(db: Session, tag: Tag, tag_name: str) -> Tag:
    """Update a tag."""
    tag.name = tag_name
    db.commit()
    db.refresh(tag)
    return tag


def delete_tag(db: Session, tag: Tag):
    """Delete a tag."""
    db.delete(tag)
    db.commit()
