from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .models import GenerateRequest, GenerateResponse
from .solver import solve

app = FastAPI(title="KEA Scheduler API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten to your Netlify domain later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    assignments, obj, diagnostics = solve(req)
    return GenerateResponse(assignments=assignments, objective=obj, diagnostics=diagnostics)
