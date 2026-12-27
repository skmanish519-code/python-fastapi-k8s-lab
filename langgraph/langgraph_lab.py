state = {"alert": "Disk usage at 72% on node pool", "severity": None, "action": None, "log": []}
def classify(s):
    text = s["alert"].lower()
    severity = "high" if "crashloop" in text or "down" in text else "low"
    return {"severity": severity, "log": s["log"] + [f"classified: {severity}"]}
def page_oncall(s):
    return {"action": "Page on-call + open incident ticket", "log": s["log"] + ["routed: high severity path"]}
def create_ticket(s):
    return {"action": "Create ticket for next business day", "log": s["log"] + ["routed: low severity path"]}
def route(s):
    return "page_oncall" if s["severity"] == "high" else "create_ticket"
nodes = {"classify": classify, "page_oncall": page_oncall, "create_ticket": create_ticket}

state.update(nodes["classify"](state))
next_node = route(state)
state.update(nodes[next_node](state))

print("Alert:", state["alert"])
print("Severity:", state["severity"])
print("Action:", state["action"])
print("Log:", " ->".join(state["log"]))