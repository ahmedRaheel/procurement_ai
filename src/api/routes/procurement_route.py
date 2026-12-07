from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated

from src.domain.models.procurement import (
    CurrentUser,
    ProcurementRequest,
    ProcurementResponse
)
from src.main.ioc.dependencies import (
    get_current_user,
    get_advisor
)
from src.usecase.interactors.procurement_advisor import (
    ProcurementAdvisor
)
router = APIRouter(
    prefix="/procurement",
    tags=["AI Procurement"]
)

CurrentUserDep = Annotated[
    CurrentUser,
    Depends(get_current_user)
]

AdvisorDep = Annotated[
    ProcurementAdvisor,
    Depends(get_advisor)
]

@router.post(
    "/ask",
    response_model=ProcurementResponse
)
async def ask(
    request: ProcurementRequest,
    current_user: CurrentUserDep,
    advisor: AdvisorDep
):
    if not request.message.strip():
        raise HTTPException(
            status_code=422,
            detail="Message is required"
        )
    if (
        "inventory.read"
        not in current_user.permissions
    ):
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )
    return await advisor.execute(
        request.message,
        current_user
    )