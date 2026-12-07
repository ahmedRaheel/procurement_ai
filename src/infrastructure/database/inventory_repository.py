from src.domain.models.procurement import  InventoryItem

class InMemoryInventoryRepository:
    def __init__(self):
        self.items = {
            ("tenant-a", "laptop"): InventoryItem(
                product="laptop",
                on_hand=40,
                on_order=10,
                reserved=5,
                safety_stock=20,
                lead_time_days=5
            ),
            ("tenant-b", "laptop"): InventoryItem(
                product="laptop",
                on_hand=500,
                on_order=50,
                reserved=10,
                safety_stock=20,
                lead_time_days=5
            )
        }
    def get(
        self,
        tenant_id: str,
        product: str
    ) -> InventoryItem | None:
        return self.items.get((
            tenant_id,
            product.lower().strip()
        ))
