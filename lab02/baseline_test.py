import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
MODEL = os.getenv("LLM_MODEL")

questions = [
    "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?",
    "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?",
    "I have GHS 1,200. I want 4 bags of rice at GHS 185 each and 3 gallons of oil at GHS 95 each. How much will I have left?",
    "What is the capital of the Bono East Region in Ghana?",
    "What is the population of Techiman according to the 2021 Ghana census?",
]

for i, q in enumerate(questions, 1):
    resp = completion(model=MODEL, messages=[{"role": "user", "content": q}], temperature=0.7)
    print(f"--- Run {i} ---\nQ: {q}\nA: {resp.choices[0].message.content.strip()}\n")

