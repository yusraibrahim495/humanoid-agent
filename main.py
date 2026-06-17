import os
import time
from world import World
from agent import get_action

def run():
    print("=" * 60)
    print("  HUMANOID AGENT - LLM in a Virtual World")
    print("=" * 60)
    print("Task: Pick up the KEY → Open the DOOR → Reach the GOAL")
    print("=" * 60)

    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("\n❌ ERROR: ANTHROPIC_API_KEY not set.")
        print("Run: export ANTHROPIC_API_KEY=your-key-here\n")
        return

    world = World()
    observation = world.get_observation()
    history = []
    done = False

    print("\n🌍 World initialised. Starting agent loop...\n")
    print(observation)

    while not done:
        print("\n🤖 Agent thinking...")
        time.sleep(0.5)  # Small pause so output is readable

        action, full_reply = get_action(observation, history)

        print(f"\n💬 Agent reply:\n{full_reply}")
        print(f"\n▶ Executing action: {action}")

        # Store in history so Claude remembers what it did
        history.append({"role": "user", "content": observation})
        history.append({"role": "assistant", "content": full_reply})

        # Keep history manageable (last 10 turns)
        if len(history) > 20:
            history = history[-20:]

        observation, done, message = world.step(action)

        print(f"📍 Result: {message}")
        print("\n" + observation)

        if done:
            if "GOAL REACHED" in message:
                print("\n✅ SUCCESS! The agent completed the task!")
            else:
                print("\n❌ Agent failed to complete the task.")
            print(f"Total steps used: {world.steps}")
            break

if __name__ == "__main__":
    run()
