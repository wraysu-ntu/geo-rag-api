from fastapi import FastAPI

app = FastAPI(title="Geo RAG API", description="地標解析與RAG系統API")

@app.get("/")
def root():
    return {"status": "Geo RAG API running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
