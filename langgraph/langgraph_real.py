from typing import TypedDict
from langgraph.graph import StateGraph, START, END

class State(TypedDict):
    alert: str
    severity: str
    action: str

def classify(s: State):
    text = s["alert"].lower()
    return {"severity": "high" if "crashloop" in text else "low"}
def page_oncall(s: State):
    return {"action": "Page on-call + open incident ticket"}
def create_ticket(s: State):
    return {"action": "Create ticket for next business day"}
def route(s: State):
    return "page_oncall" if s["severity"] == "high" else "create_ticket"

graph = StateGraph(State)
graph.add_node("classify", classify)
graph.add_node("page_oncall", page_oncall)
graph.add_node("create_ticket", create_ticket)
graph.add_edge(START, "classify")
graph.add_conditional_edges("classify", route)
graph.add_edge("page_oncall", END)
graph.add_edge("create_ticket", END)
app = graph.compile()

result = app.invoke({"alert": "AKS pod CrashLoopBackOff", "severity": "", "action": ""})
print(result)