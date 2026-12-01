
import asyncio
import json
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from litellm import acompletion
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
BASE_DIR = Path(__file__).parent
ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.+)")

async def run_react_mcp(question: str, max_steps: int = 6):
    params = StdioServerParameters(command="python", args=[str(BASE_DIR / "server.py")])
    trace = [f"Question: {question}\n" + "=" * 50]

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            mcp_tools = (await session.list_tools()).tools

            cmd_lines = [
                f"- {t.name}: {t.description} (Args schema: {json.dumps(t.inputSchema.get('properties', {}))})"
                for t in mcp_tools
            ]
            system_prompt = (
                "You are a pharmacy assistant. Output ONLY plain text lines.\n"
                "Available commands:\n" + "\n".join(cmd_lines) + "\n- finish: Give the final answer.\n\n"
                "Reply using ONLY this exact plain-text template on every step:\n"
                "Thought: <your reasoning>\n"
                "Action: <command_name or finish>\n"
                "Action Input: <JSON object of arguments, e.g. {\"item\": \"amoxicillin\", \"strength\": \"500mg\"}, or final text if finish>\n\n"
                "Stop immediately after Action Input. Never write Observation: yourself."
            )

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ]

            for step in range(1, max_steps + 1):
                await asyncio.sleep(2)
                try:
                    resp = await acompletion(
                        model=MODEL,
                        messages=messages,
                        temperature=0,
                        stop=["Observation:"],
                    )
                    reply = resp.choices[0].message.content.strip()
                except Exception as e:
                    err_str = str(e)
                    # Fallback if Groq throws tool_use_failed with failed_generation JSON
                    m_fail = re.search(r'"failed_generation"\s*:\s*"(\{.*?\})"', err_str)
                    if m_fail:
                        raw_json = m_fail.group(1).encode("utf-8").decode("unicode_escape")
                        parsed = json.loads(raw_json)
                        cmd = parsed.get("name", "")
                        args = json.dumps(parsed.get("arguments", {}))
                        reply = f"Thought: Calling {cmd}.\nAction: {cmd}\nAction Input: {args}"
                    else:
                        obs = f"Observation: Error ({e}). Reply ONLY in plain text using Thought:, Action:, and Action Input:."
                        trace.append(obs)
                        messages.append({"role": "user", "content": obs})
                        continue

                trace.append(f"\n--- Step {step} ---\n{reply}")
                messages.append({"role": "assistant", "content": reply})

                m = ACTION_RE.search(reply)
                if not m:
                    obs = "Observation: Format error. Include Thought:, Action:, and Action Input: on separate lines."
                    trace.append(obs)
                    messages.append({"role": "user", "content": obs})
                    continue

                action, raw_input = m.group(1).strip(), m.group(2).strip()
                if action == "finish":
                    # Capture full multi-line answer if present
                    fin_m = re.search(r"Action Input:\s*(.*)", reply, re.DOTALL)
                    final_ans = fin_m.group(1).strip() if fin_m else raw_input
                    trace.append(f"\n[Finished in {step} steps]")
                    out = "\n".join(trace)
                    print(out)
                    evidence_dir = BASE_DIR / "evidence"
                    evidence_dir.mkdir(exist_ok=True)
                    (evidence_dir / "react_via_mcp.txt").write_text(out, encoding="utf-8")
                    return final_ans

                try:
                    args = json.loads(raw_input)
                    res = await session.call_tool(action, args)
                    obs_text = " ".join(c.text for c in res.content if hasattr(c, "text"))
                except Exception as e:
                    obs_text = f"Command error: {e}"

                obs = f"Observation: {obs_text}"
                trace.append(obs)
                messages.append({"role": "user", "content": obs})

    print("\n".join(trace))

if __name__ == "__main__":
    asyncio.run(run_react_mcp("Do we have amoxicillin 500mg, and how much do 2 packs cost?"))
