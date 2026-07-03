import random

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.permissions import require_roles
from app.core.dependencies import get_current_user

from app.models.account import Account
from app.models.card import Card

from app.schemas.card import CardCreateRequest

router = APIRouter(
    prefix="/cards",
    tags=["Cards"]
)


@router.post("/")
def issue_card(
        card_data: CardCreateRequest,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    account = db.query(Account).filter(
        Account.id == card_data.account_id
    ).first()

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    if card_data.card_type not in [
        "DEBIT",
        "CREDIT"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Card type must be DEBIT or CREDIT"
        )

    card_number = str(
        random.randint(
            1000000000000000,
            9999999999999999
        )
    )

    card = Card(
        account_id=card_data.account_id,
        card_number=card_number,
        card_type=card_data.card_type,
        card_limit=card_data.card_limit
    )

    db.add(card)
    db.commit()

    return {
        "message": f"{card_data.card_type} card issued successfully",
        "card_number": card_number
    }


@router.get("/")
def get_all_cards(
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user)
):

    return db.query(Card).all()

@router.put("/{card_id}/generate-pin")
def generate_pin(
        card_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN",
                    "EMPLOYEE"
                ]
            )
        )
):

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    pin = str(
        random.randint(
            1000,
            9999
        )
    )

    card.pin = pin

    db.commit()

    return {
        "message": "PIN generated successfully",
        "generated_pin": pin
    }

@router.put("/{card_id}/block")
def block_card(
        card_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    card.status = "BLOCKED"

    db.commit()

    return {
        "message": "Card blocked successfully"
    }

@router.put("/{card_id}/unblock")
def unblock_card(
        card_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    card.status = "ACTIVE"

    db.commit()

    return {
        "message": "Card unblocked successfully"
    }

@router.put("/{card_id}/limit")
def update_card_limit(
        card_id: int,
        new_limit: float,
        db: Session = Depends(get_db),
        current_user=Depends(
            require_roles(
                [
                    "SUPER_ADMIN",
                    "ADMIN"
                ]
            )
        )
):

    card = db.query(Card).filter(
        Card.id == card_id
    ).first()

    if not card:
        raise HTTPException(
            status_code=404,
            detail="Card not found"
        )

    if card.card_type != "CREDIT":
        raise HTTPException(
            status_code=400,
            detail="Card limit can only be updated for CREDIT cards"
        )

    card.card_limit = new_limit

    db.commit()

    return {
        "message": "Card limit updated successfully",
        "new_limit": card.card_limit
    }