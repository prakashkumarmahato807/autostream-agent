# AutoStream AI Agent

A conversational AI agent for AutoStream — an automated video editing SaaS platform.
Built using LangGraph + Groq (LLaMA 3.1) with RAG-based knowledge retrieval and smart lead capture.

## How to Run Locally

### Step 1 — Clone the repository
```bash
git clone https://github.com/prakashkumarmahato807/autostream-agent.git
cd autostream-agent
```

### Step 2 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3 — Set your API key
```bash
# Windows
set GROQ_API_KEY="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"

# Mac/Linux
export GROQ_API_KEY=your-groq-key
```

### Step 4 — Run the agent
```bash
python main.py
```

## Architecture Explanation

This agent is built using **LangGraph** to manage a stateful, multi-turn conversation flow.

**Why LangGraph?**
LangGraph allows us to define explicit nodes and edges in a conversation graph. Unlike simple chains, LangGraph lets us conditionally route the conversation based on what we know about the user — whether they are just browsing, asking about pricing, or ready to sign up. This makes the agent's behavior predictable and easy to debug.

**How State is Managed:**
The `AgentState` TypedDict holds the full conversation history, current detected intent, lead fields (name, email, platform), and an `awaiting` flag that tracks which piece of information we are currently collecting from the user. This state is passed through every node and persists across all conversation turns — so the agent always remembers what was said before and what still needs to be collected.

**RAG Pipeline:**
Product information and company policies are stored in a local `knowledge_base.json` file. When a user asks about pricing or features, the `retrieve_knowledge()` function searches for relevant sections using keyword matching and injects them into the LLM prompt as grounded context. This prevents the agent from making up incorrect pricing or policy information.

**Intent Detection:**
Every new user message is classified into one of three intents — greeting, product inquiry, or high intent — using a focused LLM prompt. This classification drives the routing logic inside LangGraph.

**Tool Calling:**
The `mock_lead_capture()` function is only triggered after all three fields (name, email, platform) are successfully collected. This ensures the tool is never called prematurely with incomplete data.

## WhatsApp Deployment via Webhooks

To deploy this agent on WhatsApp:

1. **Create a Meta Developer App** at developers.facebook.com and enable the WhatsApp Business API.
2. **Set a Webhook URL** — deploy this agent as a FastAPI or Flask server and give Meta your public endpoint URL.
3. **Receive messages** — every time a user messages on WhatsApp, Meta sends a POST request to your webhook with the sender's phone number and message text.
4. **Session management** — use the phone number as a unique session ID. Store each user's `AgentState` in a database like Redis so the conversation memory persists between messages.
5. **Send replies** — after the agent processes the message, send the reply back using the WhatsApp Cloud API via a POST request to Meta's `/messages` endpoint.
6. **Verify webhook** — complete Meta's one-time challenge-response token verification to activate the webhook.

This approach makes the agent fully stateful and production-ready for WhatsApp deployment.