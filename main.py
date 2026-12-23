from fastapi import FastAPI
app = FastAPI()

@app.get("/health")
def health():
    return {"status": "OK"}

@app.get("/predict")
def predict(text: str):
    return {"input": text, "output": text.upper()}

@app.get("/burn")
def burn():
    x = 0
    for i in range(50000000):
        x +=i
    return {"x": x}