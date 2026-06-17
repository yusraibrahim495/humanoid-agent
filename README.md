# Humanoid Agent — LLM in a Virtual World

An autonomous LLM-powered agent that navigates a grid world, reasons about its environment, and completes goal-directed tasks using the Claude API.

## What it does

The agent is placed in an 8×8 grid world and must:
1. Navigate to and **pick up a KEY**
2. Find the **DOOR** and open it using the key
3. Reach the **GOAL** tile to complete the task

At each step, the agent receives a structured observation of its surroundings, reasons about what to do next, and selects from a defined action space — entirely autonomously.

## Project structure

```
humanoid-agent/
├── world.py     # The grid environment (state, rendering, action execution)
├── agent.py     # Claude API integration and action parsing
├── main.py      # Main loop that connects agent to world
└── README.md
```

## Setup & Installation

**Requirements:** Python 3.8+, an Anthropic API key (free credits available at console.anthropic.com)

```bash
pip3 install anthropic
```

Set your API key:
```bash
export ANTHROPIC_API_KEY=sk-ant-your-key-here
```

Run the agent:
```bash
python3 main.py
```

## Example output

```
========================================================
  HUMANOID AGENT - LLM in a Virtual World
========================================================
Task: Pick up the KEY → Open the DOOR → Reach the GOAL

🌍 World initialised. Starting agent loop...

--- OBSERVATION (Step 0/60) ---
Your position: row 0, col 0
Carrying key: False
...

🤖 Agent thinking...
💬 Agent reply:
ACTION: move_south
REASON: I need to head towards the key at row 3, col 2, so moving south first.

▶ Executing action: move_south
📍 Result: Moved to row 1, col 0.
...
✅ SUCCESS! The agent completed the task!
```

## Design choices

**Observation format:** I give the agent both a text description of adjacent tiles AND a full ASCII map of the grid. This dual representation means the agent can do local reasoning ("there's a wall to my north") and global planning ("the key is 3 rows away") simultaneously.

**Action space:** Kept deliberately minimal — 4 movement directions plus `pick_up_key` and `open_door`. Constrained action spaces reduce hallucination risk; the agent can't invent invalid actions.

**Structured output:** The agent is prompted to reply in `ACTION: / REASON:` format. This makes parsing reliable and also produces a readable reasoning trace, which is useful for debugging agent behaviour.

**Conversation history:** The agent receives a rolling window of the last 10 turns of conversation. This gives it short-term memory of what it's already tried without overloading the context window.

**Task design:** The key → door → goal sequence was chosen deliberately. A single "go to goal" task can be solved by a simple greedy algorithm. The key/door mechanic requires the agent to pursue a sub-goal first, demonstrating genuine planning rather than reactive movement.

## What worked and what didn't

**Worked well:**
- Structured observation format gave Claude enough context to plan effectively
- Dual ASCII map + text description reduced navigation errors significantly
- Rolling history window helped the agent remember it had picked up the key

**Challenges:**
- Early versions without the map caused the agent to get confused about relative positions
- Very long histories caused the agent to repeat earlier mistakes — trimming to 10 turns helped
- Parsing free-form LLM output is fragile; the structured ACTION/REASON format made this reliable
