from typing import Protocol
from src.domain.models.procurement import CurrentUser, InventoryItem

class InventoryRepository(Protocol):
    def get(self, tenant_id: str, product: str) -> InventoryItem | None : ...

class DemandForecaster(Protocol):
    def predict(self, product: str, days: int) ->int: ...


class ProcurementAgent(Protocol):
    async def execute(self, question: str, current_user: CurrentUser) -> str : ...
