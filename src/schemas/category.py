from pydantic import BaseModel, ConfigDict, Field, field_validator
from src.utils.validators import clean_category


def _note(v):
    v = " ".join((v or "").split())
    return v[:300] or None


class CategoryCreate(BaseModel):
    name: str = Field(..., max_length=40)

    @field_validator("name")
    @classmethod
    def _name(cls, v):
        v = clean_category(v, "Category name")
        if not v:
            raise ValueError("Enter a category name")
        return v


class CategorySet(BaseModel):
    """Used by an agent or manager to set the category of one ticket."""
    category: str = Field(..., max_length=40)
    note: str | None = Field(default=None, max_length=300)

    @field_validator("category")
    @classmethod
    def _category(cls, v):
        v = clean_category(v)
        if not v:
            raise ValueError("Choose or enter a category")
        return v

    @field_validator("note")
    @classmethod
    def _n(cls, v):
        return _note(v)


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class SuggestionOut(BaseModel):
    id: int
    name: str
    description: str | None = None
    suggested_by: str | None = None