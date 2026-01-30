from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal, Optional
from backend import HallucinationTrap

# Initialize FastAPI app
app = FastAPI(title="Hallucination Trap API", version="2.0")

# --- CORS CONFIGURATION ---
origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- GLOBAL DEPENDENCY ---
# Initialize the HallucinationTrap once at startup
trap = HallucinationTrap()

# --- DATA MODELS ---
class AnalyzeRequest(BaseModel):
    prompt: str

class AnalyzeResponse(BaseModel):
    text: str
    status: Literal["STABLE", "UNCERTAIN", "UNSTABLE"]
    score: float
    reasoning: str

# --- ENDPOINTS ---
@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_prompt(request: AnalyzeRequest):
    if not request.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt cannot be empty")
    
    try:
        # Run analysis using the global trap instance
        result = trap.analyze_prompt(request.prompt)
        
        # Construct and return the response strictly matching the model
        return AnalyzeResponse(
            text=result["text"],
            status=result["status"],
            score=result["score"],
            reasoning=result["reasoning"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def read_root():
    return {"message": "Hallucination Trap API is running"}
