from typing import List

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.crud.team import team_crud
from app.models.user import User
from app.schemas import team as schemas
from app.services import team_service

router = APIRouter(prefix="/teams", tags=["teams"])


@router.post("", response_model=schemas.TeamOut, status_code=201)
def create_team(
    payload: schemas.TeamCreate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return team_service.create_team(db, payload)


@router.get("", response_model=List[schemas.TeamOut])
def list_teams(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return team_crud.get_multi(db, skip=skip, limit=limit)


@router.get("/{team_id}", response_model=schemas.TeamOut)
def get_team(team_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return team_service.get_team(db, team_id)


@router.patch("/{team_id}", response_model=schemas.TeamOut)
def update_team(
    team_id: int,
    payload: schemas.TeamUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    return team_service.update_team(db, team_id, payload)


@router.delete("/{team_id}", status_code=204)
def delete_team(team_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    team_service.delete_team(db, team_id)
    return Response(status_code=204)
