import csv
import json
import os
import time
from openai import OpenAI
from dotenv import load_dotenv
from prompt_builder import build_prompt, get_few_shot_examples, load_dataset
from models import TicketRequest

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def classify_for_eval(ticket: TicketRequest) -> dict:
    from prompt_builder import build_prompt
    prompt = build_prompt(ticket)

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
    return json.loads(raw_text)


def run_evaluation():
    all_tickets = load_dataset()
    few_shot_subjects = {e["subject"] for e in get_few_shot_examples(examples_per_category=2)}
    
    test_tickets = [t for t in all_tickets if t["subject"] not in few_shot_subjects]

    print(f"\n{'='*60}")
    print(f"  TICKET CLASSIFIER EVALUATION REPORT")
    print(f"{'='*60}")
    print(f"  Total dataset size  : {len(all_tickets)} tickets")
    print(f"  Used as examples    : {len(few_shot_subjects)} tickets")
    print(f"  Used for testing    : {len(test_tickets)} tickets")
    print(f"{'='*60}\n")

    correct = 0
    total = 0
    wrong_predictions = []
    category_results = {cat: {"correct": 0, "total": 0} for cat in [
        "Technical Support", "Billing & Payments", "IT Support",
        "Account Management", "Shipping & Delivery", "General Inquiry"
    ]}

    for i, ticket_row in enumerate(test_tickets):
        ticket = TicketRequest(
            customer_name="Test User",
            customer_email="test@test.com",
            subject=ticket_row["subject"],
            description=ticket_row["description"]
        )

        true_category = ticket_row["category"]
        true_priority = ticket_row["priority"]

        try:
            result = classify_for_eval(ticket)
            predicted_category = result["category"]
            confidence = result["confidence"]

            is_correct = predicted_category == true_category
            total += 1
            category_results[true_category]["total"] += 1

            if is_correct:
                correct += 1
                category_results[true_category]["correct"] += 1
                status = "CORRECT"
            else:
                wrong_predictions.append({
                    "subject": ticket_row["subject"],
                    "true": true_category,
                    "predicted": predicted_category,
                    "confidence": confidence
                })
                status = "WRONG  "

            print(f"  [{status}] {ticket_row['subject'][:45]:<45} | True: {true_category:<22} | Pred: {predicted_category}")
            time.sleep(0.5)

        except Exception as e:
            print(f"  [ERROR  ] {ticket_row['subject'][:45]:<45} | Error: {e}")
            total += 1
            category_results[true_category]["total"] += 1

    accuracy = (correct / total * 100) if total > 0 else 0

    print(f"\n{'='*60}")
    print(f"  OVERALL ACCURACY: {correct}/{total} = {accuracy:.1f}%")
    print(f"{'='*60}")

    print(f"\n  ACCURACY BY CATEGORY:")
    print(f"  {'-'*50}")
    for category, counts in category_results.items():
        if counts["total"] > 0:
            cat_accuracy = counts["correct"] / counts["total"] * 100
            bar = "█" * int(cat_accuracy / 10) + "░" * (10 - int(cat_accuracy / 10))
            print(f"  {category:<25} {bar} {cat_accuracy:.0f}%  ({counts['correct']}/{counts['total']})")

    if wrong_predictions:
        print(f"\n  MISCLASSIFIED TICKETS:")
        print(f"  {'-'*50}")
        for w in wrong_predictions:
            print(f"  Subject   : {w['subject']}")
            print(f"  True      : {w['true']}")
            print(f"  Predicted : {w['predicted']} ({w['confidence']}% confidence)")
            print()

    print(f"{'='*60}\n")


if __name__ == "__main__":
    run_evaluation()