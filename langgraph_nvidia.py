import os
from typing import TypedDict
from openai import OpenAI
from langgraph.graph import StateGraph, START, END

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=os.environ.get("NVIDIA_API_KEY"))

class State(TypedDict):
    alert: str
    summary: str

def summarize(s: State):
    r = client.chat.completions.create(model="nvidia/nemotron-3.5-lightning-30b-a3b", messages=[{"role": "user", "content": f"Summarize this AKS alert in one line: {s['alert']}"}], max_tokens=500)
    return {"summary": r.choices[0].message.content}

graph = StateGraph(State)
graph.add_node("summarize", summarize)
graph.add_edge(START, "summarize")
graph.add_edge("summarize", END)
print(graph.compile().invoke({"alert": "AKS pod CrashLoopBackOff payments", "summary": ""}))