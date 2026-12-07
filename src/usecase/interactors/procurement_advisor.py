from src.domain.models.procurement import (
    CurrentUser,
    ReplenishmentProposal,
    ProcurementResponse
)
from src.usecase.interfaces.ports import  InventoryRepository, DemandForecaster, ProcurementAgent

class ReplenishmentCalculator:
    def __init__(self, repository: InventoryRepository,
                  forecaster: DemandForecaster):
        self.repository = repository
        self.forecaster = forecaster

    def calculate(self, current_user: CurrentUser, product: str) ->ReplenishmentProposal:
        if (
            "inventory.read"
               not in current_user.permissions
        ):
            raise PermissionError("Access denied")
        item = self.repository.get(
            current_user.tenant_id,
            product
        )
        if item is None:
            raise LookupError("Product not found")
        
        predicted_demand = (
            self.forecaster.predict(
                item.product,
                item.lead_time_days
            )
        )
        inventory_position = (
            item.on_hand
            + item.on_order
            - item.reserved
        )

        reorder_point = (
            predicted_demand
            + item.safety_stock
        )

        stock_gap = max(
            0,
            reorder_point - inventory_position
        )

        return  ReplenishmentProposal(
            product=item.product,
            inventory_position=inventory_position,
            forecast_demand=predicted_demand,
            reorder_point=reorder_point,
            stock_gap=stock_gap,
            requires_review=(
                inventory_position <= reorder_point
            )
        )
class ProcurementAdvisor:
    def __init__(
        self,
        agent: ProcurementAgent
    ):
        self.agent = agent
    async def execute(
        self,
        message: str,
        current_user: CurrentUser
    ) -> ProcurementResponse:
        if not message.strip():
            raise ValueError("Message is required")
        answer = await self.agent.execute(
            message,
            current_user
        )
        return ProcurementResponse(
            answer=answer
        )
