from fastapi import Request
from src.domain.models.procurement import (
    CurrentUser
)
from src.usecase.interactors.procurement_advisor import (
    ProcurementAdvisor
)

def get_current_user() -> CurrentUser:
    # Local demonstration identity.
    # Replace with verified OAuth/OIDC claims.
    return CurrentUser(
        user_id="user-101",
        tenant_id="tenant-a",
        permissions=frozenset({
            "inventory.read"
        })
    )
def get_advisor(
    request: Request
) -> ProcurementAdvisor:
    return request.app.state.procurement_advisor