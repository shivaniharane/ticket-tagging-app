from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import TicketRequest, TicketResponse, StatsResponse, TicketHistory
from classifier import classify_ticket
from database import init_db, get_all_tickets, get_stats

app = FastAPI(
    title="Ticket Tagging API",
    description="Automatically classifies customer support tickets using GPT-4o-mini",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def root():
    return {"message": "Ticket Tagging API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/stats", response_model=StatsResponse)
def stats():
    return get_stats()


@app.get("/tickets", response_model=list[TicketHistory])
def tickets():
    return get_all_tickets()


@app.post("/classify", response_model=TicketResponse)
def classify(ticket: TicketRequest):
    try:
        result = classify_ticket(ticket)
        return result
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))