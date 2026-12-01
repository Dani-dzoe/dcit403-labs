# Lab 4: Defined Workflows and Reusable Agent Skills (SKILL.md): Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. A bank wants every loan enquiry classified as personal, business or mortgage and answered by a specialist template. Which pattern is this? Workflow or agent?

_Your answer:_
- This is the **Routing** pattern, and it is a **workflow** (not an agent) because the classification step and the three specialist paths are fixed in advance by the designer.


## Q2. Name the five workflow patterns and give a one-line Ghanaian business example of each.

_Your answer:_
- **Prompt chaining:** A mobile money app drafts a transaction dispute summary and then passes it to a second step to check for missing reference numbers.
- **Routing:** A telecom customer-care bot classifies incoming messages into airtime, fibre internet, or mobile money and sends each to a dedicated handler.
- **Parallelisation:** An online shop checks product stock availability and calculates delivery fees to Kumasi at the same time before quoting a total.
- **Orchestrator–worker:** A wedding planner system breaks a client request into catering, venue, and photography subtasks and assigns each to a specialist worker.
- **Evaluator–optimizer:** A legal assistant drafts a tenancy agreement clause, checks it against Ghana Rent Act rules, and revises it until compliant.


## Q3. Why is the `description` field the most important line in a SKILL.md?

_Your answer:_
 - The `description` states *what* the skill does and *when* to trigger it. An agent or orchestrator reads the `description` to decide whether to load that skill for a given task—if it is vague, the skill will either never be selected or get loaded at the wrong time.



## Q4. Should "look up a customer's balance" be a skill or a tool? Why?

_Your answer:_
- It should be a **tool**, because checking a live account balance requires querying an external database or API for real-time data, whereas a **skill** only provides static instructions, formatting rules, and domain know-how.

