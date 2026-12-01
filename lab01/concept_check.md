# Lab 1: Agents Then and Now: PEAS and Your First LLM Call: Concept Check

Answer in your own words before the Wednesday session (independent work). Your answers feed Section 2 of your lab report (Concept and classical root).

## Q1. Give the PEAS description of a self-checkout machine at a supermarket.

_Your answer:_
Performance Measure: At a supermarker, there should be correct items scanning and correct pricing. There should also be correct weight verification to prevent theft. There should be fast checkout speed to prevent congestion and an accurate payment processing and change dispensing.

Environment: It includes the supermarket checkout lane, shoppers, grocery items, shopping bags, store product database and store attendants

Actuators: It includes the display screen, speaker, receipt printer, cash/coin dispenser, card terminal prompt etc.

Sensors: The barcode scanner, weight scale, touchscreen input, card reader, anti-theft cameras.


## Q2. Is the Campus Info Bot's environment episodic or sequential? Justify your answer using what the bot needs to remember.

_Your answer:_ The campus info Bot's environment is sequential because;
1. There is reliance of conversation history: In a multi-turn conversation, current questions often depend on earlier messages. For example, if a student asks "Where is the Head of Department's office?" and follows up with "When does it open?", the bot must remember what "it" refers to from the previous turn.
2. Earlier turns in the conversation shape how the bot must respond later, this means each interaction is not an isolated episode. The bot has to keep the full conversation history in memory to answer accurately. 


## Q3. Which part of an LLM agent plays the role of the percept sequence?

_Your answer:_ The message list, that is the full conversation history.


## Q4. An agent gives a wrong office location because its facts block was out of date. Was it irrational? Explain.

_Your answer:_ No, the agent was not irrational. 
Rationality means making the best possible decision based on the it's current percepts and built-in knowledge. It does not mean it is all-knowing and always right.

