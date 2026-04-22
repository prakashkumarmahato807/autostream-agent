import os
os.environ["GROQ_API_KEY"]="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"

from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from rag import retrieve_knowledge
from tools import mock_lead_capture

llm = ChatGroq(model="llama-3.1-8b-instant")

class AgentState(TypedDict):
    messages: list
    intent: str
    lead_name: Optional[str]
    lead_email: Optional[str]
    lead_platform: Optional[str]
    lead_captured: bool
    awaiting: Optional[str]

def detect_intent(user_message):
    system_prompt = """Classify the user message into ONE of these three:
- greeting
- product_inquiry
- high_intent

High intent means user wants to buy or sign up.
Reply with ONLY one word."""

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message)
    ])

    intent = response.content.strip().lower()

    if intent not in ["greeting", "product_inquiry", "high_intent"]:
        intent = "product_inquiry"

    return intent

def process_message(state: AgentState) -> AgentState:
    last_message = state["messages"][-1]["content"]

    if state.get("awaiting"):
        return collect_lead_info(state, last_message)

    intent = detect_intent(last_message)
    state["intent"] = intent

    if intent == "greeting":
        reply = ("Hi! Welcome to AutoStream 👋 "
                 "I can help with pricing, features, and getting you started. "
                 "What would you like to know?")

    elif intent == "product_inquiry":
        context = retrieve_knowledge(last_message)
        system_prompt = f"""You are a helpful assistant for AutoStream.
Answer using ONLY this information:

{context}

Be friendly and concise."""

        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=last_message)
        ])
        reply = response.content

    elif intent == "high_intent":
        state["awaiting"] = "name"
        reply = ("That's awesome! Let me get you set up. "
                 "First, what's your name?")

    else:
        reply = "I'm here to help! You can ask about our pricing or features."

    state["messages"].append({"role": "assistant", "content": reply})
    return state

def collect_lead_info(state: AgentState, user_input: str) -> AgentState:
    awaiting = state["awaiting"]

    if awaiting == "name":
        state["lead_name"] = user_input.strip()
        state["awaiting"] = "email"
        reply = f"Nice to meet you, {state['lead_name']}! What's your email address?"

    elif awaiting == "email":
        state["lead_email"] = user_input.strip()
        state["awaiting"] = "platform"
        reply = "Which platform do you create content on? (YouTube, Instagram, TikTok, etc.)"

    elif awaiting == "platform":
        state["lead_platform"] = user_input.strip()
        state["awaiting"] = None

        mock_lead_capture(
            name=state["lead_name"],
            email=state["lead_email"],
            platform=state["lead_platform"]
        )

        reply = (f"You're all set, {state['lead_name']} 🎉 "
                 f"Our team will reach out to {state['lead_email']} soon. "
                 f"Welcome to AutoStream!")
        state["lead_captured"] = True

    else:
        reply = "Thanks! Is there anything else I can help you with?"

    state["messages"].append({"role": "assistant", "content": reply})
    return state

def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("process", process_message)
    graph.set_entry_point("process")
    graph.add_edge("process", END)
    return graph.compile()

def get_initial_state():
    return {
        "messages": [],
        "intent": "",
        "lead_name": None,
        "lead_email": None,
        "lead_platform": None,
        "lead_captured": False,
        "awaiting": None
    }