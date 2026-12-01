import os
import re
import time
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion
from tools import calculator, wiki_lookup

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

SYSTEM_PROMPT = """You are a helpful market and research assistant.
Output ONLY plain text lines. Never output JSON or XML.

Use these three commands one step at a time:
- calculator: Evaluates basic math expressions like 4*185 + 3*95
- wiki_lookup: Looks up a Wikipedia summary for a topic title like Techiman
- finish: Gives the final answer to the user

Reply using ONLY this exact format on every turn (one command per turn):
Thought: <your reasoning>
Action: calculator | wiki_lookup | finish
Action Input: <single line input for the tool, or final answer if finish>

Stop immediately after Action Input. Never write Observation: yourself."""

ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.+)")

TOOLS = {
    "calculator": calculator,
    "wiki_lookup": wiki_lookup,
}

def parse(text: str):
    m = ACTION_RE.search(text)
    if not m:
        return None, None
    action = m.group(1).strip()
    if action == "finish":
        # Allow multi-line final answers after Action Input:
        finish_match = re.search(r"Action Input:\s*(.*)", text, re.DOTALL)
        return action, finish_match.group(1).strip() if finish_match else m.group(2).strip()
    return action, m.group(2).strip()

def run_agent(question: str, max_steps: int = 6, trace_file: str | None = None) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    trace_lines = [f"Question: {question}\n" + "=" * 50]

    for step in range(1, max_steps + 1):
        time.sleep(3)  # Prevent Groq 8,000 TPM free-tier rate limit
        try:
            resp = completion(
                model=MODEL,
                messages=messages,
                temperature=0,
                tool_choice="none",
                stop=["Observation:"],
            )
            reply = resp.choices[0].message.content.strip()
        except Exception as e:
            obs = f"Observation: Error ({e}). Reply ONLY with plain text lines: Thought:, Action:, and Action Input:."
            trace_lines.append(obs)
            messages.append({"role": "user", "content": obs})
            continue

        trace_lines.append(f"\n--- Step {step} ---\n{reply}")
        messages.append({"role": "assistant", "content": reply})

        action, action_input = parse(reply)

        if not action:
            obs = "Observation: Format error. Include 'Thought:', 'Action:', and 'Action Input:' on separate lines."
            trace_lines.append(obs)
            messages.append({"role": "user", "content": obs})
            continue

        if action == "finish":
            trace_lines.append(f"\n[Finished in {step} steps]")
            final_text = "\n".join(trace_lines)
            print(final_text)
            if trace_file:
                Path(trace_file).write_text(final_text, encoding="utf-8")
            return action_input

        if action not in TOOLS:
            obs = f"Observation: Unknown tool '{action}'. Valid actions are: calculator, wiki_lookup, finish."
            trace_lines.append(obs)
            messages.append({"role": "user", "content": obs})
            continue

        result = TOOLS[action](action_input)
        obs = f"Observation: {result}"
        trace_lines.append(obs)
        messages.append({"role": "user", "content": obs})

    timeout_msg = f"\n[Stopped: Reached max_steps={max_steps} without finishing]"
    trace_lines.append(timeout_msg)
    final_text = "\n".join(trace_lines)
    print(final_text)
    if trace_file:
        Path(trace_file).write_text(final_text, encoding="utf-8")
    return "Could not complete within step limit."

if __name__ == "__main__":
    evidence_dir = Path(__file__).parent / "evidence"
    evidence_dir.mkdir(exist_ok=True)

    test_questions = [
        "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?",
        "Look up the year Ghana gained independence on Wikipedia, then calculate how many years ago that was from 2026.",
        "Find the year the University of Ghana was founded on Wikipedia and multiply that year by 2.",
        "Look up 'Makola_Secret_Underground_Tunnel_999' on Wikipedia and tell me what it says.",
        "Say hello to a Makola Market trader in one polite sentence.",
        "uhh 45 times... wait no, divide 100 by 0 or something maybe?",
    ]

    for idx, q in enumerate(test_questions, start=1):
        print(f"\nRunning Test {idx}...")
        run_agent(q, max_steps=6, trace_file=str(evidence_dir / f"trace_{idx}.txt"))
