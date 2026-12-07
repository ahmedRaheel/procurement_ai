from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from src.domain.models.procurement import CurrentUser
from langchain_ollama import ChatOllama
from langchain.tools import tool, ToolRuntime
from src.usecase.interactors.procurement_advisor import ReplenishmentCalculator

class LangChainProcurementAgent:
    def __init__(self, calculator: ReplenishmentCalculator):
        @tool
        def calculate_replenishment(
            product: str,
            runtime: ToolRuntime[CurrentUser]
        ) -> dict:
            """Calculate a product's replenishment needs."""
            try:
                proposal = calculator.calculate(
                    runtime.context,
                    product
                )
                return proposal.model_dump()
            except PermissionError:
                return {
                    "error": "Access denied"
                }
            except LookupError:
                return {
                    "error": "Product not found"
                }
        model = ChatOllama(
                model="qwen2.5:0.5b",
                base_url="http://localhost:11434/",
                temperature=0,
                num_ctx=8192,
                num_predict=1024,
                client_kwargs={"timeout": 120}
            )

        self.agent = create_agent(
            model=model,
            tools=[
                calculate_replenishment
            ],
            context_schema=CurrentUser,
            middleware=[
                ModelCallLimitMiddleware(
                    run_limit=5
                ),
                ToolCallLimitMiddleware(
                    run_limit=5
                )
            ],
            system_prompt="""
            You are an enterprise procurement advisor.
            Always retrieve replenishment values
            using calculate_replenishment.
            Explain inventory position, predicted
            demand, reorder point and stock gap.
            Forecasts are estimates.
            Never claim a purchase order was created.
            Never invent or modify calculated values.
            """
        )

    async def execute(
        self,
        message: str,
        current_user: CurrentUser
    ) -> str:
        result = await self.agent.ainvoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": message
                    }
                ]
            },
            context=current_user,
            config={
                "recursion_limit": 15
            }
        )
        response = result["messages"][-1]
        if not isinstance(
            response.content,
            str
        ):
            raise RuntimeError(
                "Unexpected model response"
            )
        return response.content





