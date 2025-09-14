from typing import Iterable, Sequence
from sqlalchemy.orm import Session
from sqlalchemy import select, or_, extract, func

from . import models, schemas

def create_contact(db: Session, data: schemas.ContactCreate) -> models.Contact:
    contact = models.Contact(**data.model_dump())
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact

def get_contact(db: Session, contact_id: int) -> models.Contact | None:
    return db.get(models.Contact, contact_id)

def get_contacts(
    db: Session,
    *,
    q: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> Sequence[models.Contact]:
    stmt = select(models.Contact)

    if q:
        like = f"%{q}%"
        stmt = stmt.where(
            or_(
                models.Contact.first_name.ilike(like),
                models.Contact.last_name.ilike(like),
                models.Contact.email.ilike(like),
            )
        )
    else:
        if first_name:
            stmt = stmt.where(models.Contact.first_name.ilike(f"%{first_name}%"))
        if last_name:
            stmt = stmt.where(models.Contact.last_name.ilike(f"%{last_name}%"))
        if email:
            stmt = stmt.where(models.Contact.email.ilike(f"%{email}%"))

    stmt = stmt.order_by(models.Contact.id).limit(limit).offset(offset)
    return db.execute(stmt).scalars().all()

def update_contact_put(db: Session, contact: models.Contact, data: schemas.ContactUpdatePut) -> models.Contact:
    for k, v in data.model_dump().items():
        setattr(contact, k, v)
    db.commit()
    db.refresh(contact)
    return contact

def update_contact_patch(db: Session, contact: models.Contact, data: schemas.ContactUpdatePatch) -> models.Contact:
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(contact, k, v)
    db.commit()
    db.refresh(contact)
    return contact

def delete_contact(db: Session, contact: models.Contact) -> None:
    db.delete(contact)
    db.commit()

def get_upcoming_birthdays(db: Session, *, days: int = 7) -> Iterable[models.Contact]:
    days = max(1, min(days, 366))
    today_md = func.extract("month", func.current_date()) * 100 + func.extract("day", func.current_date())
    end_date = func.current_date() + func.make_interval(days=days)
    end_md = func.extract("month", end_date) * 100 + func.extract("day", end_date)

    birthday_md = extract("month", models.Contact.birthday) * 100 + extract("day", models.Contact.birthday)

    same_year_span = today_md <= end_md
    stmt_same = select(models.Contact).where(birthday_md.between(today_md, end_md))
    stmt_wrap = select(models.Contact).where(
        or_(birthday_md >= today_md, birthday_md <= end_md)
    )

    stmt = stmt_same if same_year_span else stmt_wrap
    stmt = stmt.order_by(birthday_md, models.Contact.last_name, models.Contact.first_name)
    return db.execute(stmt).scalars().all()
