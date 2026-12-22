from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Request
from app import AgentRuntime, execute_routes
from schemas import GatewayRequest, QueryResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.runtime = AgentRuntime(max_concurrency=3)
    yield
    await app.state.runtime.close()


app = FastAPI(
    title="Agentic AI Gateway",
    description="Production-style async API for LangGraph & MCP agents",
    version="1.0.0",
    lifespan=lifespan,
)


def get_runtime(request: Request) -> AgentRuntime:
    return request.app.state.runtime


def log_invocation(user_id: str, executed_tools: list[str]) -> None:
    print(f"[audit] user={user_id} tools={executed_tools}")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/agent/invoke", response_model=QueryResponse)
async def invoke_agent(
    request: GatewayRequest,
    background_tasks: BackgroundTasks,
    runtime: Annotated[AgentRuntime, Depends(get_runtime)],
):
    if not runtime.connected:
        raise HTTPException(status_code=503, detail="Agent runtime unavailable.")
    if "drop table" in request.prompt.lower():
        raise HTTPException(status_code=400, detail="Blocked by safety guardrail.")

    executed = await execute_routes(request.routes, runtime)
    background_tasks.add_task(log_invocation, request.user_id, executed)

    return QueryResponse(
        response=f"Agent processed: {request.prompt}",
        executed_tools=executed,
    )
