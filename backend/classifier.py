import os
import json
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from models import TicketRequest, TicketResponse, AlternativeCategory
from database import save_ticket

MODEL_DIR = os.path.join(os.path.dirname(__file__), "saved_model")

TEAM_MAPPING = {
    "Technical Support": "Engineering Squad",
    "IT Support": "IT Helpdesk Squad",
    "Billing and Payments": "Finance Squad",
    "Product Support": "Product Squad",
    "Returns and Exchanges": "Logistics Squad",
    "Customer Service": "Customer Success Squad",
    "Service Outages and Maintenance": "Infrastructure Squad",
}

PRIORITY_MAPPING = {
    "Technical Support": "High",
    "IT Support": "High",
    "Service Outages and Maintenance": "High",
    "Billing and Payments": "High",
    "Returns and Exchanges": "Medium",
    "Product Support": "Medium",
    "Customer Service": "Low",
}

print("Loading DeBERTa model...")
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

device = next(model.parameters()).device
print(f"Model loaded on: {device}")

with open(os.path.join(MODEL_DIR, "label_mapping.json")) as f:
    label_mapping = json.load(f)

print(f"Categories: {len(label_mapping)}")


def classify_ticket(ticket: TicketRequest) -> TicketResponse:
    text = f"{ticket.subject}. {ticket.description}"

    inputs = tokenizer(
        text,
        truncation=True,
        max_length=256,
        padding=True,
        return_tensors="pt"
    )

    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)
        probabilities = F.softmax(outputs.logits, dim=-1)[0]

    sorted_indices = torch.argsort(probabilities, descending=True)

    top_idx = sorted_indices[0].item()
    category = label_mapping[str(top_idx)]
    confidence = round(probabilities[top_idx].item() * 100)

    alternatives = []
    for idx in sorted_indices[1:3]:
        alt_category = label_mapping[str(idx.item())]
        alt_confidence = round(probabilities[idx].item() * 100)
        alternatives.append(
            AlternativeCategory(
                category=alt_category,
                confidence=alt_confidence
            )
        )

    priority = PRIORITY_MAPPING.get(category, "Medium")
    assigned_team = TEAM_MAPPING.get(category, "Customer Success Squad")

    reasoning = (
        f"Classified as '{category}' with {confidence}% confidence "
        f"based on the ticket content. "
        f"Next closest categories were "
        f"'{alternatives[0].category}' ({alternatives[0].confidence}%) and "
        f"'{alternatives[1].category}' ({alternatives[1].confidence}%)."
    )

    result = TicketResponse(
        category=category,
        confidence=confidence,
        priority=priority,
        assigned_team=assigned_team,
        reasoning=reasoning,
        alternatives=alternatives
    )

    save_ticket(
        ticket_data=ticket.model_dump(),
        result_data={
            "category": result.category,
            "confidence": result.confidence,
            "priority": result.priority,
            "assigned_team": result.assigned_team,
            "reasoning": result.reasoning
        },
        alternatives=[
            {"category": alt.category, "confidence": alt.confidence}
            for alt in alternatives
        ]
    )

    return result