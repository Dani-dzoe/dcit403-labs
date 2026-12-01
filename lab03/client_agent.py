import asyncio
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
BASE_DIR = Path(__file__).parent
LOG_FILE = BASE_DIR / "evidence" / "tool_calls.jsonl"

SYSTEM_PROMPT = """You are a helpful community pharmacy stock assistant.
Use the available MCP tools to answer stock questions and record sales accurately.
Always check stock before answering availability or price questions. Never guess inventory numbers."""

def log_tool_call(tool_name: str, args: dict, result_text: str, duration_ms: float) -> None:
    LOG_FILE.parent.mkdir(exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "tool": tool_name,
        "arguments": args,
        "result_summary": result_text[:160],
        "duration_ms": round(duration_ms, 2),
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

async def ask_agent(session: ClientSession, schemas: list[dict], question: str) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]

    for _ in range(5):
        await asyncio.sleep(2)  # Avoid Groq TPM rate limits
        resp = await acompletion(model=MODEL, messages=messages, tools=schemas, temperature=0)
        msg = resp.choices[0].message
        messages.append(msg.model_dump())

        if not msg.tool_calls:
            return (msg.content or "").strip()

        for tc in msg.tool_calls:
            name = tc.function.name
            args = json.loads(tc.function.arguments or "{}")
            t0 = time.perf_counter()
            call_res = await session.call_tool(name, args)
            elapsed_ms = (time.perf_counter() - t0) * 1000

            result_text = "\n".join(
                c.text for c in call_res.content if hasattr(c, "text")
            )
            log_tool_call(name, args, result_text, elapsed_ms)

            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result_text,
            })

    return "Stopped after reaching step limit."

async def main():
    if LOG_FILE.exists():
        LOG_FILE.unlink()

    params = StdioServerParameters(command="python", args=[str(BASE_DIR / "server.py")])
    test_questions = [
        "Do we have amoxicillin 500mg?",
        "Which items expire within 60 days?",
        "What do 2 packs of paracetamol cost?",
        "Search our inventory for any syrup items.",
        "Record a sale of 2 packs of amoxicillin 500mg.",
        "Record a sale of 500 packs of amoxicillin 500mg.",
    ]

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools
            schemas = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.inputSchema,
                    },
                }
                for t in tools
            ]

            for i, q in enumerate(test_questions, start=1):
                print(f"\n--- Q{i}: {q} ---")
                ans = await ask_agent(session, schemas, q)
                print(f"Assistant: {ans}")

if __name__ == "__main__":
    asyncio.run(main())
