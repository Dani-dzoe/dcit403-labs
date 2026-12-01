# Lab 3: Percepts and Actions as Tools: Function Calling and MCP: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. List one advantage and one disadvantage of native function calling compared with the Lab 2 text protocol.

_Your answer:_
- **Advantage:** The API enforces JSON schemas for tool names and arguments, which eliminates regex parsing failures and malformed tool inputs.
- **Disadvantage:** It only works with models and API providers that natively support tool-calling schemas, whereas a plain-text protocol works on any basic text completion model.

## Q2. In MCP, what is the difference between a tool and a resource? Give a pharmacy example of each.

_Your answer:_
- **Tool:** An executable function that the model actively invokes with arguments to query or modify state (e.g., `check_stock(item="amoxicillin", strength="500mg")` or `record_sale(...)`).
- **Resource:** Read-only contextual data exposed by the server that an application can load directly into context without running an action (e.g., `pharmacy://stock-summary` or the full `pharmacy_stock.csv` catalog).


## Q3. Why should `record_sale` check the quantity even though the system prompt already says "never oversell"?

_Your answer:_
- System prompts are probabilistic guidelines that an LLM can ignore, miscalculate, or be tricked out of via prompt injection. Enforcing `qty <= 0` and `qty > available_stock` in Python code guarantees deterministic safety so inventory cannot become negative.


## Q4. Which messages in the worked example are percepts?

_Your answer:_
- Message 1 (`user: Do we have amoxicillin 500mg?`) and Message 3 (`tool: [{"item":"Amoxicillin",...}]`) are percepts, because they provide external observations from the environment to the model.

