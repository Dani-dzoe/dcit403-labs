# PEAS Analysis: Campus Info Bot

| PEAS Element | Description |
| :--- | :--- |
| **Performance Measure** | Gives accurate answers using only provided facts; admits when information is missing and redirects to the department office; refuses out-of-scope actions; keeps replies brief and polite. |
| **Environment** | New Computer Science students using a terminal chat interface, department office facts (`facts.md`), and the physical department office staff. |
| **Actuators** | Text replies displayed in the terminal; redirecting students to human staff. |
| **Sensors** | Typed user messages and the conversation history (`messages` list). |

## Environment Properties
1. **Partially Observable:** The bot sees the student's typed text but cannot see their student records, schedule, or unstated intentions.
2. **Stochastic:** Students can ask unpredictable questions in different ways, making the next user input uncertain.
3. **Sequential:** Follow-up questions depend on earlier turns in the conversation, so past messages affect current decisions.
4. **Static:** The department facts and environment do not change while the bot is generating a reply during a turn.
5. **Discrete:** Interaction happens in distinct, turn-by-turn text messages rather than continuous real-time signals.
6. **Multi-Agent:** Both the bot and the student (acting with their own goals) interact in the environment.
