runbook = {
    "crashloop": "Check kubectl describe pod, logs, image tag and probes.",
    "disk": "Check node disk, clear logs, expand volume if needed",
}
question = "AKS pod CrashLoopBackOff, what do?"
context = runbook["crashloop"] if "crashloop" in question.lower() else "No runbook found"
print(context)

import os
from openai import OpenAI
client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=os.environ.get("NVIDIA_API_KEY"))

r = client.chat.completions.create(model="nvidia/nemotron-3.5-lightning-30b-a3b", messages=[{"role": "user", "content": f"Answer using only this runbook: {context}. Question: {question}"}], max_tokens=500)
print(r.choices[0].message.content)