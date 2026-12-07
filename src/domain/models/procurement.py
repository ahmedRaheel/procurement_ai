from dataclasses import dataclass
from pydantic import BaseModel, Field

@dataclass(frozen=True, slots=True)
class CurrentUser:
    user_id: str
    tenant_id: str
    permissions: frozenset[str]

@dataclass(frozen=True, slots=True)
class InventoryItem:
    product: str
    on_hand: int
    on_order: int
    reserved: int
    safety_stock: int
    lead_time_days: int

class ProcurementRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )
class ReplenishmentProposal(BaseModel):
    product: str
    inventory_position: int
    forecast_demand: int
    reorder_point: int
    class ProcurementRequest(BaseModel):
        message: str = Field(
        min_length=1,
        max_length=2000
    )
class ReplenishmentProposal(BaseModel):
    product: str
    inventory_position: int
    forecast_demand: int
    reorder_point: int
    stock_gap: int
    requires_review: bool
    
class ProcurementResponse(BaseModel):
    answer: str

