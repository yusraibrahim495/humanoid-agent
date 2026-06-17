import anthropic
import re

client = anthropic.Anthropic()

SYSTEM_PROMPT = """You are an agent navigating a grid world. Your goal is to:
1. Find and pick up the KEY
2. Use the key to open the DOOR
3. Reach the GOAL (G)

The grid uses these symbols:
  A = you (the agent)
  G = goal (reach this to win)
  K = key (pick it up first)
  D = door (open it with the key)
  # = wall (can't pass through)
  . = empty space

Available actions (you must reply with EXACTLY one of these):
  move_north   - move up (decrease row)
  move_south   - move down (increase row)
  move_west    - move left (decrease col)
  move_east    - move right (increase col)
  pick_up_key  - pick up key if you're standing on it
  open_door    - open the door if you're standing on it and have the key

Strategy tips:
- Row increases going DOWN, col increases going RIGHT
- To reach something south-east of you, move_south and move_east
- You MUST be on the same tile as the key to pick_up_key
- You MUST be on the same tile as the door to open_door
- Plan a path around walls (#)

Reply with ONLY your chosen action on a single line, then a brief reason.
Format:
ACTION: <action_name>
REASON: <one sentence explanation>
"""

def get_action(observation, history):
    """Send observation to Claude and get back an action."""
    messages = history + [{"role": "user", "content": observation}]

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        system=SYSTEM_PROMPT,
        messages=messages
    )

    reply = response.content[0].text.strip()

    # Parse action from reply
    action_match = re.search(r"ACTION:\s*(\w+)", reply, re.IGNORECASE)
    if action_match:
        action = action_match.group(1).lower()
    else:
        # Fallback: take first word
        action = reply.split()[0].lower()

    return action, reply
