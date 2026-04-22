from agent import build_agent, get_initial_state

def run():
    agent = build_agent()
    state = get_initial_state()

    print("🤖 AutoStream Agent — 'exit' write and close\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if not user_input:
            continue

        state["messages"].append({"role": "user", "content": user_input})

        state = agent.invoke(state)

        for msg in reversed(state["messages"]):
            if msg["role"] == "assistant":
                print(f"\nAgent: {msg['content']}\n")
                break

        if state.get("lead_captured"):
            print("✅ Lead capture complete!")
            break

if __name__ == "__main__":
    run()