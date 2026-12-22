import asyncio
from schemas import (
    GraphSearchRoute,
    RoutingDecision,
    SQLSearchRoute,
    VectorSearchRoute,
)


class AgentRuntime:
    def __init__(self, max_concurrency: int = 3) -> None:
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.connected = True

    async def close(self) -> None:
        self.connected = False


async def run_single_route(route: RoutingDecision, runtime: AgentRuntime) -> str:
    async with runtime.semaphore:
        try:
            async with asyncio.timeout(1.5):
                await asyncio.sleep(0.2)
                if isinstance(route, VectorSearchRoute):
                    return f"qdrant:{route.semantic_query} (top_k={route.top_k})"
                if isinstance(route, GraphSearchRoute):
                    return f"neo4j:{route.entity_name} (hops={route.hop_depth})"
                if isinstance(route, SQLSearchRoute):
                    return f"postgres:{route.table_name}.{route.filter_column}"
        except TimeoutError:
            return f"{route.store_type}:timeout"
    return f"{route.store_type}:unknown"


async def execute_routes(routes: list[RoutingDecision], runtime: AgentRuntime) -> list[str]:
    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(run_single_route(route, runtime)) for route in routes]
    return [task.result() for task in tasks]
