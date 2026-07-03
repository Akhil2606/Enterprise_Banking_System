from pydantic import BaseModel


class CardCreateRequest(BaseModel):
    account_id: int
    card_type: str
    card_limit: float = 0