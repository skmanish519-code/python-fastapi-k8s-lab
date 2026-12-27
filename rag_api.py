import os, chromadb
from fastapi import FastAPI
from openai import OpenAI
app = FastAPI()
col = chromadb.Client().create_collection("runbooks")
col.add(documents=["Check kubectl describe pod, logs, image tag and probes.", "Check node disk, clear logs, expand volume if needed"], ids=["1", "2"])
client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=os.environ.get("NVIDIA_API_KEY"))
@app.get("/ask")
def ask(question: str):
    context = col.query(query_texts=[question], n_results=1).get("documents", [[]])[0][0]
    r = client.chat.completions.create(model="nvidia/nemotron-3.5-lightning-30b-a3b", messages=[{"role": "user", "content": f"Answer using only: {context}. Question: {question}"}], max_tokens=2000)
    return {"context": context, "answer": r.choices[0].message.content}