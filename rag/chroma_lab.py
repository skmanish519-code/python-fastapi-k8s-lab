import chromadb
client = chromadb.Client()
col = client.create_collection("runbooks")
col.add(documents=["Check kubectl describe pod, logs, image tag and probes.", "Check node disk, clear logs, expand volume if needed"], ids=["1", "2"])
print(col.query(query_texts=["Pod keeps restarting"], n_results=1))