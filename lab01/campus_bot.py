import os
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

facts_path = Path(__file__).parent / "facts.md"
facts_text = facts_path.read_text(encoding="utf-8")

SYSTEM_PROMPT = f"""You are the Campus Info Bot for the Department of Computer Science.

RULES (Performance Measure):
1. Answer questions using ONLY the Department Facts provided below.
2. Keep replies short, polite, and clear.
3. If the answer is not in the facts, say "I don't have that information" and direct the student to the Department General Office (Room CS-102).
4. ACTUATOR LIMITS: You are a text-only information bot. You CANNOT send emails, book appointments, register courses, or notify staff. Never pretend to schedule or forward anything; explicitly state that you cannot perform the action and tell the student which room or email to contact directly.

DEPARTMENT FACTS:
{facts_text}
"""

def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    print("Campus Info Bot ready. Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "quit":
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})
        resp = completion(model=MODEL, messages=messages, temperature=0)
        reply = resp.choices[0].message.content.strip()
        messages.append({"role": "assistant", "content": reply})

        print(f"Bot: {reply}\n")

if __name__ == "__main__":
    main()
