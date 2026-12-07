from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.infrastructure.database.inventory_repository import (
    InMemoryInventoryRepository
)
from src.infrastructure.ml.demand_forecaster import (
    LinearDemandForecaster
)
from src.infrastructure.adapters.langchain_agent import (
    LangChainProcurementAgent
)

from src.usecase.interactors.procurement_advisor import ReplenishmentCalculator,ProcurementAdvisor

from src.api.routes.procurement_route import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    repository = InMemoryInventoryRepository()
    forecaster = LinearDemandForecaster()
    calculator = ReplenishmentCalculator(
        repository,
        forecaster
    )
    agent = LangChainProcurementAgent(
        calculator
    )
    app.state.procurement_advisor = (
        ProcurementAdvisor(agent)
    )
    yield

app = FastAPI(
    title="StockDesk Procurement AI",
    version="1.0.0",
    lifespan=lifespan
)
app.include_router(
    router,
    prefix="/api/v1"
)
@app.get("/health")
def health():
    return {"status": "healthy"}
