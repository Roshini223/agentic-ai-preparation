import asyncio
import time

async def call_agent_tool(tool_name: str, delay: int) -> str:
    print(f"[{tool_name}] Sending request...")
    await asyncio.sleep(delay)  # Pauses here so other tools can run concurrently!
    print(f"[{tool_name}] Response received!")
    return f"{tool_name}_data"

async def main():
    start = time.perf_counter()
    
    # asyncio.gather executes all coroutines concurrently
    results = await asyncio.gather(
        call_agent_tool("VectorDB_RAG", 2),
        call_agent_tool("MCP_Database_Tool", 2),
        call_agent_tool("Web_Search_Tool", 2),
    )
    
    elapsed = time.perf_counter() - start
    print(f"\nResults: {results}")
    print(f"Total Execution Time: {elapsed:.2f}s (Saved 4 seconds!)")

if __name__ == "__main__":
    asyncio.run(main())