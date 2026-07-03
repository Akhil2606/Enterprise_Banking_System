from pydantic import BaseModel


class BranchCreateRequest(BaseModel):
    branch_name: str
    branch_code: str
    address: str
    city: str
    state: str
    ifsc_code: str