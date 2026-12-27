from sentence_transformers import SentenceTransformer
import math
model = SentenceTransformer('all-MiniLM-L6-v2')
docs = ["Check kubectl describe pod, logs, image tag and probes.", "Check node disk, clear logs, expand volume if needed"]
question = "Pod keeps restarting, what check?"
def cos(a,b):
    return sum(x*y for x,y in zip(a,b)) / (math.sqrt(sum(x*x for x in a))* math.sqrt(sum(y*y for y in b)))
q = model.encode(question)
scores = [(cos(q, model.encode(doc)), doc) for doc in docs]
print(scores)
print(docs[scores.index(max(scores))])

import os
from openai import OpenAI
context = max(scores)[1]
client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=os.environ.get("NVIDIA_API_KEY"))
r = client.chat.completions.create(model="nvidia/nemotron-3.5-lightning-30b-a3b", messages=[{"role": "user", "content": f"Answer using only: {context}. Question: {question}"}], max_tokens=1000)
print(r.choices[0].message.content)