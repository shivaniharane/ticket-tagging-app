import csv
import os
from models import TicketRequest

CATEGORIES = [
    "Technical Support",
    "Billing & Payments",
    "IT Support",
    "Account Management",
    "Shipping & Delivery",
    "General Inquiry"
]

TEAM_MAPPING = {
    "Technical Support": "Engineering Squad",
    "Billing & Payments": "Finance Squad",
    "IT Support": "IT Helpdesk Squad",
    "Account Management": "Customer Success Squad",
    "Shipping & Delivery": "Logistics Squad",
    "General Inquiry": "Front-line Support Squad"
}


def load_dataset(filepath: str = None) -> list[dict]:
    if filepath is None:
        filepath = os.path.join(os.path.dirname(__file__), "dataset.csv")
    
    tickets = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tickets.append(row)
    return tickets


def get_few_shot_examples(examples_per_category: int = 2) -> list[dict]:
    all_tickets = load_dataset()
    
    selected = []
    for category in CATEGORIES:
        category_tickets = [t for t in all_tickets if t["category"] == category]
        selected.extend(category_tickets[:examples_per_category])
    
    return selected


def build_examples_text() -> str:
    examples = get_few_shot_examples(examples_per_category=2)
    examples_text = ""

    for i, example in enumerate(examples):
        examples_text += f"""
Example {i + 1}:
Subject: {example['subject']}
Description: {example['description']}
Answer:
{{
  "category": "{example['category']}",
  "confidence": 95,
  "priority": "{example['priority']}",
  "reasoning": "Classified as {example['category']} based on the ticket content.",
  "alternatives": []
}}
"""
    return examples_text


def build_prompt(ticket: TicketRequest) -> str:
    categories_text = "\n".join([f"- {cat}" for cat in CATEGORIES])
    examples_text = build_examples_text()

    prompt = f"""You are an expert customer support ticket classifier.
Your job is to read a support ticket and classify it into exactly one category.

The available categories are:
{categories_text}

Here are some examples of how to classify tickets:
{examples_text}

Now classify this new ticket:
Subject: {ticket.subject}
Description: {ticket.description}
Customer: {ticket.customer_name} ({ticket.customer_email})

You must respond with ONLY a valid JSON object in exactly this format, no other text:
{{
  "category": "one of the categories listed above",
  "confidence": a number between 0 and 100,
  "priority": "High or Medium or Low",
  "reasoning": "2-3 sentences explaining why you chose this category",
  "alternatives": [
    {{"category": "second most likely category", "confidence": a number}},
    {{"category": "third most likely category", "confidence": a number}}
  ]
}}

Rules:
- category must be exactly one of the 6 categories listed, word for word
- confidence must be an integer between 0 and 100
- priority must be exactly High, Medium, or Low
- alternatives must contain exactly 2 other categories with their confidence scores
- respond with JSON only, no markdown, no explanation outside the JSON
"""
    return prompt


def get_team(category: str) -> str:
    return TEAM_MAPPING.get(category, "Front-line Support Squad")