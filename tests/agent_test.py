
import asyncio
import logging

from dataclasses import dataclass

from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
    wrap_tool_call
)
from langchain_core.messages import AIMessage, ToolMessage
from langchain_ollama import ChatOllama
from langchain.tools import tool, ToolRuntime


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class CurrentUser:
    user_id: str
    tenant_id: str
    permissions: frozenset[str]


@wrap_tool_call
async def debug_tool_call(request, handler):

    # BREAKPOINT 1
    print("Executing tool:", request.tool_call)

    try:
        result = await handler(request)

        # BREAKPOINT 2
        print("Tool response:", result)

        return result

    except Exception:
        logger.exception("Tool execution failed")
        raise


@tool
def calculate_replenishment(
    product: str,
    runtime: ToolRuntime[CurrentUser]
) -> dict:
    """
    Retrieve inventory stock and calculate replenishment
    requirements for a product.

    Args:
        product: Product name or SKU.
    """

    # BREAKPOINT 3
    print("Tool called successfully")

    current_user = runtime.context

    # BREAKPOINT 4
    print("Product:", product)
    print("Current user:", current_user)

    if "inventory.read" not in current_user.permissions:
        return {"error": "Access denied"}

    proposal = {
        "product": product,
        "current_stock": 20,
        "required_stock": 100,
        "reorder_quantity": 80
    }

    # BREAKPOINT 5
    return proposal


model = ChatOllama(
    model="qwen3-vl:4b",
    base_url="http://localhost:11434",
    temperature=0,
    num_ctx=4096,
    num_predict=1024,
    client_kwargs={"timeout": 120}
)


agent = create_agent(
    model=model,
    tools=[calculate_replenishment],
    context_schema=CurrentUser,
    debug=True,
    middleware=[
        debug_tool_call,
        ModelCallLimitMiddleware(run_limit=5),
        ToolCallLimitMiddleware(run_limit=5)
    ],
    system_prompt="""
    You are a procurement agent.

    Use calculate_replenishment to retrieve
    inventory information.

    For inventory or replenishment questions,
    call calculate_replenishment with the product name.

    Do not ask users for stock information.

    Explain the result returned by the tool.
    """
)


async def main():

    current_user = CurrentUser(
        user_id="user-101",
        tenant_id="tenant-a",
        permissions=frozenset({
            "inventory.read"
        })
    )

    # Inspect tool schema exposed to the LLM
    print(
        calculate_replenishment
        .tool_call_schema
        .model_json_schema()
    )

    # BREAKPOINT 6
    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Should we replenish "
                        "laptop inventory?"
                    )
                }
            ]
        },
        context=current_user,
        config={
            "recursion_limit": 15
        }
    )

    tool_executed = False

    # BREAKPOINT 7
    for item in result["messages"]:

        if isinstance(item, AIMessage):

            print("AI content:", item.content)
            print("Tool calls:", item.tool_calls)
            print(
                "Invalid tool calls:",
                item.invalid_tool_calls
            )

        elif isinstance(item, ToolMessage):

            print("Tool name:", item.name)
            print("Tool result:", item.content)

            if item.name == "calculate_replenishment":
                tool_executed = True

    if not tool_executed:
        print("FAILED: Model did not execute the tool.")
        return

    response = result["messages"][-1]

    print("\nFinal response:")
    print(response.content)


if __name__ == "__main__":
    asyncio.run(main())
