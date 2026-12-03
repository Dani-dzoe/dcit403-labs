import os
import re
import time
import litellm
from pathlib import Path
from typing import TypedDict
from dotenv import load_dotenv
from litellm import completion
from langgraph.graph import StateGraph, START, END

litellm.drop_params = True

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
BASE_DIR = Path(__file__).parent

# Toggle this flag for Step 5 before-and-after testing
USE_SKILL = True

SKILL_TEXT = (BASE_DIR / "skills" / "complaint-reply" / "SKILL.md").read_text(encoding="utf-8")
POLICY_TEXT = (BASE_DIR / "skills" / "complaint-reply" / "references" / "policy.md").read_text(encoding="utf-8")

class State(TypedDict, total=False):
    complaint: str
    category: str
    sentiment: str
    team: str
    next_steps: str
    reply: str
    verdict: str
    check_reason: str
    revisions: int

def llm(system: str, user: str) -> str:
    time.sleep(1.5)  # Prevent Groq free-tier rate limits
    r = completion(
        model=MODEL,
        temperature=0,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    return r.choices[0].message.content.strip()

def classify(state: State) -> dict:
    sys_msg = (
        "Classify the NetLink Ghana customer message into EXACTLY ONE word from: billing, network, account, other.\n"
        "- billing: invoices, overcharges, payments, refunds, wallet credits.\n"
        "- network: slow internet, fibre outage, no signal, router connection drops.\n"
        "- account: password reset, plan upgrade, ownership change, KYC.\n"
        "- other: general feedback, praise, or unclassified inquiries.\n"
        "Output ONLY the single lowercase category word."
    )
    cat = llm(sys_msg, state["complaint"]).lower().strip()
    if cat not in {"billing", "network", "account", "other"}:
        cat = "other"
    return {"category": cat}

def sentiment(state: State) -> dict:
    sys_msg = (
        "Classify the customer's tone into EXACTLY ONE word from: positive, neutral, negative, angry.\n"
        "Output ONLY that single lowercase word."
    )
    sent = llm(sys_msg, state["complaint"]).lower().strip()
    if sent not in {"positive", "neutral", "negative", "angry"}:
        sent = "neutral"
    return {"sentiment": sent}

def billing(state: State) -> dict:
    return {"team": "Billing & Wallet Team", "next_steps": "Audit account ledger and apply eligible credit within 3 working days."}

def network(state: State) -> dict:
    return {"team": "Network Operations Center", "next_steps": "Run line diagnostics and dispatch technician within 24–48 hours."}

def account(state: State) -> dict:
    return {"team": "Customer Accounts Desk", "next_steps": "Verify subscriber ID and update account profile within 24 hours."}

def other(state: State) -> dict:
    return {"team": "General Customer Relations", "next_steps": "Review message and respond or escalate within 24 hours."}

def draft(state: State) -> dict:
    if USE_SKILL:
        sys_msg = (
            "You are a NetLink Ghana support specialist. Follow this Skill and Policy strictly:\n\n"
            f"{SKILL_TEXT}\n\n{POLICY_TEXT}"
        )
    else:
        sys_msg = "You are a helpful customer support assistant for NetLink Ghana. Write a reply to the customer."

    user_msg = (
        f"Customer message: {state['complaint']}\n"
        f"Category: {state.get('category')}\n"
        f"Sentiment: {state.get('sentiment')}\n"
        f"Assigned Team: {state.get('team')}\n"
        f"Recommended Next Steps: {state.get('next_steps')}"
    )
    return {"reply": llm(sys_msg, user_msg), "revisions": state.get("revisions", 0)}

def check(state: State) -> dict:
    sys_msg = (
        "You are a strict QA evaluator for NetLink Ghana replies.\n"
        "Check if the reply contains:\n"
        "1. An apology (unless the customer message was purely positive praise).\n"
        "2. A ticket number in the format NL-2026-XXXX.\n"
        "3. A clear next step with a timeframe.\n"
        "4. No unauthorized cash refund promises.\n\n"
        "Reply on the first line with ONLY 'PASS' or 'FAIL', followed by a one-sentence reason on the second line."
    )
    res = llm(sys_msg, f"Customer message: {state['complaint']}\n\nDraft reply:\n{state['reply']}")
    lines = res.splitlines()
    verdict = "PASS" if lines and "PASS" in lines[0].upper() else "FAIL"
    reason = lines[1] if len(lines) > 1 else res
    return {"verdict": verdict, "check_reason": reason}

def revise(state: State) -> dict:
    sys_msg = (
        "Revise the customer reply to fix the QA failure reason below while obeying NetLink Ghana's Skill and Policy:\n"
        f"{SKILL_TEXT}\n\n{POLICY_TEXT}"
    )
    user_msg = (
        f"Original message: {state['complaint']}\n"
        f"Previous draft:\n{state['reply']}\n"
        f"QA Failure Reason: {state.get('check_reason')}"
    )
    return {"reply": llm(sys_msg, user_msg), "revisions": state.get("revisions", 0) + 1}

def route_after_check(state: State) -> str:
    if state.get("verdict") == "FAIL" and state.get("revisions", 0) < 1:
        return "revise"
    return END

def build_app():
    g = StateGraph(State)
    for name, fn in [
        ("classify", classify),
        ("sentiment", sentiment),
        ("join", lambda s: {}),
        ("billing", billing),
        ("network", network),
        ("account", account),
        ("other", other),
        ("draft", draft),
        ("check", check),
        ("revise", revise),
    ]:
        g.add_node(name, fn)

    # Parallel start -> join
    g.add_edge(START, "classify")
    g.add_edge(START, "sentiment")
    g.add_edge(["classify", "sentiment"], "join")

    # Conditional routing
    g.add_conditional_edges(
        "join",
        lambda s: s["category"],
        {"billing": "billing", "network": "network", "account": "account", "other": "other"},
    )

    # All teams -> draft -> check -> conditional revise loop
    for team_node in ["billing", "network", "account", "other"]:
        g.add_edge(team_node, "draft")

    g.add_edge("draft", "check")
    g.add_conditional_edges("check", route_after_check, {"revise": "revise", END: END})
    g.add_edge("revise", "check")

    return g.compile()

if __name__ == "__main__":
    app = build_app()
    print("=== MERMAID GRAPH ===")
    print(app.get_graph().draw_mermaid())

    sample = "My fibre light has been blinking red since Tuesday morning! Fix this now!"
    out = app.invoke({"complaint": sample})
    print("\n=== SAMPLE RUN ===")
    print(f"Category: {out['category']} | Sentiment: {out['sentiment']} | Verdict: {out['verdict']} (Revisions: {out['revisions']})")
    print(out["reply"])
