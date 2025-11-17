"""Pydantic schemas for request/response validation."""

from pydantic import BaseModel, EmailStr, Field


class NoteBase(BaseModel):
    """Base note schema."""

    title: str = Field(..., min_length=1, max_length=200)
    body: str = Field(..., min_length=1, max_length=10000)  # Size limit: 10KB


class NoteCreate(NoteBase):
    """Schema for creating a note."""

    tag_names: list[str] = Field(default_factory=list, max_length=10)


class NoteUpdate(BaseModel):
    """Schema for updating a note."""

    title: str | None = Field(None, min_length=1, max_length=200)
    body: str | None = Field(None, min_length=1, max_length=10000)
    tag_names: list[str] | None = Field(None, max_length=10)


class NoteResponse(NoteBase):
    """Schema for note response."""

    id: int
    owner_id: int
    tags: list["TagResponse"]

    model_config = {"from_attributes": True}


class TagBase(BaseModel):
    """Base tag schema."""

    name: str = Field(..., min_length=1, max_length=50)


class TagCreate(TagBase):
    """Schema for creating a tag."""

    pass


class TagResponse(TagBase):
    """Schema for tag response."""

    id: int

    model_config = {"from_attributes": True}


class UserBase(BaseModel):
    """Base user schema."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    """Schema for creating a user."""

    password: str = Field(..., min_length=8, max_length=100)


class UserResponse(UserBase):
    """Schema for user response."""

    id: int

    model_config = {"from_attributes": True}


# Update forward references
NoteResponse.model_rebuild()
