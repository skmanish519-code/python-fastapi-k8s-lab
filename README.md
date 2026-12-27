# Python FastAPI Kubernetes Lab

A hands-on lab demonstrating how a Python API is built, containerised, and deployed to Kubernetes — the same pattern used to serve ML/LLM inference APIs on AKS.

> **Note:** This is a practice lab built locally on a kind cluster, not a production system. It demonstrates deployment and operations concepts end to end.

## What this lab covers

- Python virtual environment and dependency management (`requirements.txt`)
- FastAPI service with health and inference-style endpoints
- Docker image build and local container run
- Kubernetes deployment on a local kind cluster
- Scaling, pod self-healing, logs, and `describe` for debugging
- Readiness/liveness probes and CPU/memory requests & limits
- Horizontal Pod Autoscaler (HPA) with metrics-server
- ConfigMap and Secret injected as environment variables
- Namespace isolation and RBAC (least-privilege service account)

## Architecture

```
Client ──► Kubernetes Service (port 8000)
              │
              ▼
        Deployment (python-lab)
              │
        ┌─────┴─────┐
        ▼           ▼
      Pod         Pod        (replicas managed by HPA, min 1 / max 5)
   FastAPI       FastAPI
   /health       /predict
```

## API endpoints

| Endpoint | Description | Example response |
|---|---|---|
| `GET /health` | Health check used by readiness/liveness probes | `{"status": "OK"}` |
| `GET /predict?text=hello` | Inference-style endpoint (input → transformed output) | `{"input": "hello", "output": "HELLO"}` |

`app/health.py` is a small standalone script that checks an external URL and prints its HTTP status code (200 = up), similar to a monitoring probe.

## Run locally (without Docker)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open:

- http://127.0.0.1:8000/health
- http://127.0.0.1:8000/predict?text=hello

## Run with Docker

```powershell
docker build -t python-lab .
docker run -p 8000:8000 python-lab
```

## Deploy to Kubernetes (kind)

```powershell
# Load the local image into the kind cluster
docker save python-lab -o python-lab.tar
kind load image-archive python-lab.tar --name helm-lab
kubectl config use-context kind-helm-lab

# Deploy (3 replicas, probes, resource requests/limits)
kubectl apply -f k8s/deployment.yaml
kubectl expose deployment python-lab --port=8000 --target-port=8000

# Verify
kubectl get pods
kubectl port-forward svc/python-lab 8000:8000
```

Then open http://127.0.0.1:8000/predict?text=hello

## Operations practised

```powershell
# Scale and self-healing (delete a pod, Kubernetes recreates it)
kubectl scale deployment python-lab --replicas=3
kubectl get pods -w

# Logs and debugging
kubectl logs -l app=python-lab --tail=20
kubectl describe deployment python-lab

# Autoscaling (requires metrics-server)
kubectl autoscale deployment python-lab --cpu-percent=50 --min=1 --max=5
kubectl get hpa
kubectl top pods

# Configuration and secrets (dummy values for the lab only;
# in production, secrets come from Azure Key Vault)
kubectl create configmap python-config --from-literal=APP_ENV=dev
kubectl create secret generic python-secret --from-literal=API_KEY=dummy123
kubectl set env deployment/python-lab --from=configmap/python-config
kubectl set env deployment/python-lab --from=secret/python-secret

# Namespace isolation and least-privilege RBAC
kubectl create namespace dev
kubectl create serviceaccount python-sa -n dev
kubectl create role pod-reader --verb=get,list --resource=pods -n dev
kubectl create rolebinding python-sa-read --role=pod-reader --serviceaccount=dev:python-sa -n dev
kubectl auth can-i list pods -n dev --as=system:serviceaccount:dev:python-sa    # yes
kubectl auth can-i delete pods -n dev --as=system:serviceaccount:dev:python-sa  # no
```

## Files

| File | Purpose |
|---|---|
| `app/main.py` | FastAPI application (`/health`, `/predict`) |
| `app/health.py` | Standalone HTTP health-check script |
| `Dockerfile` | Container image definition (python:3.12-slim) |
| `k8s/deployment.yaml` | Kubernetes Deployment with probes and resource limits |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Excludes `.venv/`, `__pycache__/`, and image tar files |

## Key learnings

- A health endpoint is what Kubernetes probes use to decide if a pod is ready for traffic or should be restarted.
- Resource requests drive scheduling and HPA calculations; limits protect the node.
- HPA needs metrics-server (built into AKS) and sustained CPU load to scale; a few light requests will not trigger it.
- ConfigMaps hold non-sensitive config; Secrets must come from a vault in production, never from Git or command history.
- RBAC should grant the minimum verbs needed — this lab's service account can list pods but cannot delete them.

## Author

Sai Manish Kodumuru — Infrastructure & DevOps Lead (Azure, AKS, Terraform, CI/CD)
[LinkedIn](https://linkedin.com/in/sai-manish-kodumuru-0a7156141) · [GitHub](https://github.com/skmanish519-code)

## LangGraph Lab

- `langgraph/langgraph_lab.py`: state, nodes, conditional routing concept
- `langgraph/langgraph_real.py`: real LangGraph StateGraph alert routing, lab practice

## LLM, RAG and Vector Search Labs (Dec 2026)

Hands-on lab practice, not production:

- `langgraph/langgraph_llm.py`: mock LLM node in a LangGraph flow (summarize → decide)
- `langgraph/langgraph_nvidia.py`: real NVIDIA LLM node (Nemotron) summarizing an AKS alert, API key from environment variable only
- `rag/rag_lab.py`: keyword runbook retrieval + LLM answer grounded in the retrieved runbook
- `rag/embed_lab.py`: local embeddings (`all-MiniLM-L6-v2`) + cosine similarity to pick the closest runbook by meaning, then LLM answer
- `rag/chroma_lab.py`: Chroma vector database storing runbook embeddings and querying by meaning
- `rag/rag_api.py`: FastAPI `/ask` endpoint — Chroma retrieves context, NVIDIA LLM answers using only that context
- `Dockerfile.rag`: container image for the RAG API (FastAPI, Chroma, OpenAI client)

The RAG API was also deployed to a local kind Kubernetes cluster: image loaded with `kind load`, API key injected from a Kubernetes Secret, `imagePullPolicy: Never` for the local image, tested via port-forward.

Interview summary: chunk runbooks → embeddings in a vector DB → retrieve top context → LLM grounded answer, served as a FastAPI endpoint, containerised and deployed to Kubernetes.

### RAG Architecture

```mermaid
flowchart LR
    Q[User question] --> API[FastAPI /ask]
    API --> EMB[Embeddings<br/>all-MiniLM-L6-v2]
    EMB --> CHROMA[(Chroma<br/>vector DB)]
    CHROMA --> CTX[Top runbook context]
    CTX --> LLM[NVIDIA Nemotron LLM]
    LLM --> ANS[Grounded answer]
    API -. Docker .-> DOCKER[rag-api container]
    DOCKER -. kind .-> K8S[Kubernetes pod<br/>Secret: API key]
```
