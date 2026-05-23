import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from models import TicketRequest, TicketResponse, AlternativeCategory
from prompt_builder import build_prompt, get_team
from database import save_ticket

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def classify_ticket(ticket: TicketRequest) -> TicketResponse:
    prompt = build_prompt(ticket)

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are a customer support ticket classifier. You always respond with valid JSON only."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.1,
            max_tokens=500
        )

        raw_text = response.choices[0].message.content.strip()
        parsed = json.loads(raw_text)

        alternatives = [
            AlternativeCategory(
                category=alt["category"],
                confidence=alt["confidence"]
            )
            for alt in parsed.get("alternatives", [])
        ]

        result = TicketResponse(
            category=parsed["category"],
            confidence=parsed["confidence"],
            priority=parsed["priority"],
            assigned_team=get_team(parsed["category"]),
            reasoning=parsed["reasoning"],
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

    except json.JSONDecodeError as e:
        raise ValueError(f"GPT returned invalid JSON: {e}")

    except Exception as e:
        raise ValueError(f"Classification failed: {e}")