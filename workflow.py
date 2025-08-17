
from langgraph.graph import StateGraph, END
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain.schema import HumanMessage, AIMessage

from typing import _TypedDict
from chatbot import get_completion, classify_query
from news_api import fetch_news


class WorkflowState(_TypedDict):
    input: str
    output: str
    query_type: str
    category: str

# Define shared memory class
class ConversationState:
    def __init__(self):
        self.history = ChatMessageHistory()

    def add_user_message(self, message):
        self.history.add_user_message(message)

    def add_ai_message(self, message):
        self.history.add_ai_message(message)


def classify(state: WorkflowState) -> WorkflowState:
    query = state["input"]
    qtype = classify_query(query)
    state["query_type"] = qtype
    return state

# Node: handle general query
def handle_general(state: WorkflowState):
    answer = get_completion(state["input"])
    state["output"] = answer
    return state

# Node: handle news
def handle_news(state: WorkflowState):
    inputcategory = state.get("category", "technology")
    inputQuery = state.get("input", "Altest News")
    news_items = fetch_news(inputcategory,inputQuery)
   
    state["output"] = news_items or "No news found."
    print(state["output"])
    return state

# Build the LangGraph workflow
def build_newsgenie_workflow():
    workflow = StateGraph(WorkflowState)

    # Define states
    workflow.add_node("classify", classify)
    workflow.add_node("handle_general", handle_general)
    workflow.add_node("handle_news", handle_news)

    
    workflow.set_entry_point("classify")
    workflow.add_edge("__start__", "classify")

    workflow.add_conditional_edges (
        "classify",
        lambda state: state["query_type"],
        {
            "general": "handle_general",
            "news": "handle_news"
        }
    )

    workflow.add_edge("handle_general", END)
    workflow.add_edge("handle_news", END)

    return workflow.compile()

