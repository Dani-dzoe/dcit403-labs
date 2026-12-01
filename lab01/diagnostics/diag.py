import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

if not MODEL:
    print("Error: LLM_MODEL is not set. Please configure your .env file.")
    sys.exit(1)

base_dir = Path(__file__).parent
questions_file = base_dir / "questions.txt"
answers_file = base_dir / "answers.md"

questions = [q.strip() for q in questions_file.read_text(encoding="utf-8").splitlines() if q.strip()]

total_tokens = 0
output_lines = ["# Diagnostic Answers\n"]

for i, q in enumerate(questions, start=1):
    resp = completion(
        model=MODEL,
        messages=[{"role": "user", "content": q}],
        temperature=0,
    )
    ans = resp.choices[0].message.content.strip()
    tokens = getattr(resp.usage, "total_tokens", 0)
    total_tokens += tokens
    output_lines.append(f"## Question {i}: {q}\n{ans}\n")

output_lines.append(f"**Total tokens used:** {total_tokens}\n")
answers_file.write_text("\n".join(output_lines), encoding="utf-8")
print(f"Done. Wrote answers to {answers_file} (Total tokens: {total_tokens})")