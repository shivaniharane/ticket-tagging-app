from pydantic import BaseModel
from typing import Optional


class TicketRequest(BaseModel):
    customer_name: str
    customer_email: str
    subject: str
    description: str


class AlternativeCategory(BaseModel):
    category: str
    confidence: int


class TicketResponse(BaseModel):
    category: str
    confidence: int
    priority: str
    assigned_team: str
    reasoning: str
    alternatives: list[AlternativeCategory]


class CategoryCount(BaseModel):
    category: str
    count: int


class StatsResponse(BaseModel):
    total: int
    high_priority: int
    avg_confidence: int
    category_counts: list[CategoryCount]


class TicketHistory(BaseModel):
    id: int
    customer_name: str
    customer_email: str
    subject: str
    description: str
    category: str
    confidence: int
    priority: str
    assigned_team: str
    reasoning: str
    created_at: str
    alternatives: list[AlternativeCategory]