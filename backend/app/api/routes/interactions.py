from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import InteractionCreate, InteractionResponse, InteractionUpdate
from app.services import crud

router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.post("", response_model=InteractionResponse, status_code=status.HTTP_201_CREATED)
def create_interaction(payload: InteractionCreate, db: Session = Depends(get_db)):
    return crud.create_interaction(db, payload)


@router.get("", response_model=list[InteractionResponse])
def list_interactions(db: Session = Depends(get_db)):
    return crud.list_interactions(db)


@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(interaction_id: int, payload: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = crud.get_interaction(db, interaction_id)
    if not interaction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interaction not found")
    return crud.update_interaction(db, interaction, payload)
