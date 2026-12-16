import asyncio
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Agentic AI Gateway",
    description="Production-style async API for LangGraph & MCP agents",
    version="1.0.0"
)

class QueryRequest(BaseModel):
    prompt: str = Field(..., min_length=3, description="User question for the agent")
    use_mcp_tools: bool = True

class QueryResponse(BaseModel):
    response: str
    executed_tools: list[str]

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/agent/invoke", response_model=QueryResponse)
async def invoke_agent(request: QueryRequest):
    if "drop table" in request.prompt.lower():
        raise HTTPException(status_code=400, detail="Blocked by safety guardrail.")
    
    # Simulate concurrent agent steps
    await asyncio.sleep(1)
    tools = ["RAG_Retriever", "MCP_Server"] if request.use_mcp_tools else ["RAG_Retriever"]
    
    return QueryResponse(
        response=f"Agent processed: {request.prompt}",
        executed_tools=tools
    )