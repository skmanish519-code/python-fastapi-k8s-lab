from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    alert: str
    severity: str
    action: str
    summary: str

def summarize(s: State):
    return {"summary": f"LLM summary: {s['alert']} needs investigation"}

def decide(s: State):
    return {"action": "Page on-call" if "CrashLoop" in s["alert"]else "Create ticket"}

graph = StateGraph(State)
graph.add_node("summarize", summarize)
graph.add_node("decide", decide)
graph.add_edge(START, "summarize")
graph.add_edge("summarize", "decide")
graph.add_edge("decide", END)
app = graph.compile()
print(app.invoke({"alert": "AKS pod CrashLoopBackOff", "summary": "", "action": ""}))