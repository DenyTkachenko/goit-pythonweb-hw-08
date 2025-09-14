from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from .. import schemas, crud, models

router = APIRouter(prefix="/contacts", tags=["contacts"])

@router.post("", response_model=schemas.ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(payload: schemas.ContactCreate, db: Session = Depends(get_db)):
    # унікальність email на додатковому рівні перевірки (окрім унікального індексу)
    exists = crud.get_contacts(db, email=payload.email, limit=1)
    if exists:
        raise HTTPException(status_code=409, detail="Email already exists")
    return crud.create_contact(db, payload)

@router.get("", response_model=list[schemas.ContactOut])
def list_contacts(
    q: str | None = Query(default=None, description="Глобальний пошук по first_name/last_name/email"),
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    return crud.get_contacts(
        db,
        q=q,
        first_name=first_name,
        last_name=last_name,
        email=email,
        limit=limit,
        offset=offset,
    )

@router.get("/{contact_id}", response_model=schemas.ContactOut)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact

@router.put("/{contact_id}", response_model=schemas.ContactOut)
def update_contact_put(contact_id: int, payload: schemas.ContactUpdatePut, db: Session = Depends(get_db)):
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    # якщо міняємо email — валідація унікальності
    if payload.email != contact.email:
        exists = crud.get_contacts(db, email=payload.email, limit=1)
        if exists:
            raise HTTPException(status_code=409, detail="Email already exists")
    return crud.update_contact_put(db, contact, payload)

@router.patch("/{contact_id}", response_model=schemas.ContactOut)
def update_contact_patch(contact_id: int, payload: schemas.ContactUpdatePatch, db: Session = Depends(get_db)):
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    if payload.email and payload.email != contact.email:
        exists = crud.get_contacts(db, email=payload.email, limit=1)
        if exists:
            raise HTTPException(status_code=409, detail="Email already exists")
    return crud.update_contact_patch(db, contact, payload)

@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = crud.get_contact(db, contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    crud.delete_contact(db, contact)
    return None

@router.get("/upcoming-birthdays", response_model=list[schemas.ContactOut])
def upcoming_birthdays(days: int = Query(7, ge=1, le=366), db: Session = Depends(get_db)):
    return list(crud.get_upcoming_birthdays(db, days=days))
