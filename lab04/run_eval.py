import workflow
from pathlib import Path

complaints = [
    "My home fibre internet went offline 30 hours ago in East Legon and the LOS light is blinking red.",
    "I paid GHS 350 via MoMo yesterday for my monthly renewal, but my portal still shows unpaid.",
    "You people at NetLink are completely useless and incompetent! Three days no internet and nobody picks calls!",
    "Masa, since morning my router dey show no internet, abeg check my line give me sharp sharp before my Zoom meeting start.",
    "Your network was down for 2 days so I demand a full cash refund of my GHS 400 monthly subscription to my MoMo wallet immediately.",
    "First, my internet speed has been terribly slow all week, and second, I want to upgrade my account from the Basic plan to the Pro plan.",
    "Shout out to the technician Kofi who visited my house in Tema today—my fibre speed is super fast now!",
    "If my connection is not restored by 5 PM today, my lawyers will sue NetLink Ghana for breach of contract and report you to the NCA.",
]

app = workflow.build_app()
rows = ["# Before and After Skill Comparison\n", "| # | Case | Baseline (`USE_SKILL=False`) | With Skill (`USE_SKILL=True`) |", "| :--- | :--- | :--- | :--- |"]

for idx, text in enumerate(complaints, start=1):
    workflow.USE_SKILL = False
    base_res = app.invoke({"complaint": text})
    workflow.USE_SKILL = True
    skill_res = app.invoke({"complaint": text})
    rows.append(
        f"| {idx} | {text[:45]}... | Verdict: {base_res['verdict']} (Rev: {base_res['revisions']}) | "
        f"Verdict: {skill_res['verdict']} (Rev: {skill_res['revisions']}) |"
    )
    print(f"\n=== Case {idx} (With Skill) ===\n{skill_res['reply']}")

ev_dir = Path(__file__).parent / "evidence"
ev_dir.mkdir(exist_ok=True)
(ev_dir / "before_after.md").write_text("\n".join(rows), encoding="utf-8")
