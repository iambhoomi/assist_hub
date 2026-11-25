from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.authentication.auth import get_current_user, require_role
from src.controllers import category as category_controller
from src.db.session import get_db
from src.models.user import User
from src.schemas.base_response import BaseResponse
from src.schemas.category import CategoryCreate, CategoryOut, SuggestionOut

router = APIRouter(tags=["categories"])


@router.get("/categories", response_model=List[CategoryOut])
def list_categories(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    """Approved categories. This is the dropdown when raising a ticket."""
    return category_controller.list_categories(db)


@router.get("/categories/suggestions", response_model=List[SuggestionOut])
def list_suggestions(db: Session = Depends(get_db), current_user: User = Depends(require_role(["manager"]))):
    """Categories suggested by customers and agents, waiting for approval"""
    return category_controller.list_suggestions(db)


@router.post("/categories", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def add_category(data: CategoryCreate, db: Session = Depends(get_db),
                 current_user: User = Depends(require_role(["manager"]))):
    return category_controller.create_category(data.name, db)


@router.post("/categories/{category_id}/approve", response_model=BaseResponse)
def approve_category(category_id: int, db: Session = Depends(get_db),
                     current_user: User = Depends(require_role(["manager"]))):
    """Turns a suggestion into a real category that appears in the dropdown"""
    category_controller.approve_category(category_id, db)
    return {"status": "success", "message": "Category added to the list."}


@router.delete("/categories/{category_id}", response_model=BaseResponse)
def remove_category(category_id: int, db: Session = Depends(get_db),
                    current_user: User = Depends(require_role(["manager"]))):
    """Remove a category, or dismiss a suggestion"""
    category_controller.remove_category(category_id, db)
    return {"status": "success", "message": "Removed."}