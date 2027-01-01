from fastapi import FastAPI
from database import init_db
from routes.contracts import contracts_router
from routes.analysis import analysis_router

app = FastAPI(
    title="Vakeel Contracts API",
    description="AI-Powered Contract Analysis using Gemini LLM",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

@app.on_event("startup")
async def startup_event():
    # Perform any startup tasks here, such as connecting to a database
    init_db()  # Initialize the database and create indexes if needed

app.include_router(contracts_router)
app.include_router(analysis_router)

@app.get("/")
async def root():
    return {
        "app": "Vakeel Contracts API",
        "version": "1.0.0",
        "endpoints": {
            "Post /contract/upload": "Upload a PDF or TXT contract for analysis",
            "GET /contracts": "Retrieve details of all uploaded contracts",
            "GET /contract/{contract_id}": "Retrieve details of a specific contract by ID",
            "POST /analysis/analyse/{contract_id}": "Analyze a contract using Gemini LLM",
            "GET /analysis/results/{contract_id}": "Retrieve analysis results for a specific contract",
            "GET /analysis/results/{contract_id}/summary": "Retrieve a summary of the analysis results for a specific contract"
        },
    }
