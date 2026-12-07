import pytest
from src.domain.models.procurement import (
    CurrentUser
)
from src.usecase.interactors.procurement_advisor import (
    ReplenishmentCalculator
)
from src.infrastructure.database.inventory_repository import (
    InMemoryInventoryRepository
)
from src.infrastructure.ml.demand_forecaster import (
    LinearDemandForecaster
)
@pytest.fixture
def calculator():
    return ReplenishmentCalculator(
        InMemoryInventoryRepository(),
        LinearDemandForecaster()
    )
def user(
    tenant_id="tenant-a",
    allowed=True
):
    return CurrentUser(
        user_id="user-101",
        tenant_id=tenant_id,
        permissions=frozenset(
            {"inventory.read"} if allowed else set()
        )
    )
def test_inventory_position(calculator):
    result = calculator.calculate(
        user(),
        "laptop"
    )
    assert result.inventory_position == 45
def test_forecast(calculator):
    result = calculator.calculate(
        user(),
        "laptop"
    )
    assert result.forecast_demand == 130
def test_reorder_point(calculator):
    result = calculator.calculate(
        user(),
        "laptop"
    )
    assert result.reorder_point == 150
def test_replenishment_required(calculator):
    result = calculator.calculate(
        user(),
        "laptop"
    )
    assert result.stock_gap == 105
    assert result.requires_review is True
def test_no_replenishment_required(calculator):
    result = calculator.calculate(
        user("tenant-b"),
        "laptop"
    )
    assert result.stock_gap == 0
    assert result.requires_review is False
def test_permission_denied(calculator):
    with pytest.raises(PermissionError):
        calculator.calculate(
            user(allowed=False),
"laptop"
)
def test_unknown_product(calculator):
    with pytest.raises(LookupError):
        calculator.calculate(
        user(),
        "unknown"
        )
def test_tenant_isolation(calculator):
    with pytest.raises(LookupError):
        calculator.calculate(
        user("unknown-tenant"),
        "laptop"
        )