# Ticket Intelligence — AI Support Ticket Classifier

An AI-powered web application that automatically classifies customer support tickets into categories using GPT-4o-mini. Built with Python, React, and Docker.

## What it does

Paste any support ticket and the system will instantly tell you:
- **Category** — what type of issue it is
- **Confidence score** — how sure the AI is
- **Priority** — High, Medium, or Low
- **Assigned team** — which team should handle it
- **AI reasoning** — why it was classified this way

## Screenshots

### Dashboard with live metrics
![Dashboard](screenshots/screenshot1.png)

### Classification result with AI reasoning
![Result](screenshots/screenshot2.png)

## Categories
| Category | Example tickets |
|---|---|
| Technical Support | App crashes, API errors, website not loading |
| Billing & Payments | Wrong charges, refund requests, invoice issues |
| IT Support | VPN issues, software installation, printer problems |
| Account Management | Password reset, email change, plan upgrades |
| Shipping & Delivery | Order delays, wrong items, missing packages |
| General Inquiry | How-to questions, pricing, feature requests |

## Tech Stack
| Part | Technology |
|---|---|
| Frontend | React + Tailwind CSS |
| Backend | Python + FastAPI |
| AI Model | OpenAI GPT-4o-mini |
| Database | SQLite |
| Web Server | Nginx |
| Container | Docker + Docker Compose |

## Project Structure
```
ticket-tagging-app/
├── backend/
│   ├── main.py              # FastAPI server and API routes
│   ├── classifier.py        # Calls GPT and saves results
│   ├── prompt_builder.py    # Builds few-shot prompts for GPT
│   ├── models.py            # Data shapes (request and response)
│   ├── database.py          # SQLite database operations
│   ├── dataset.csv          # 30 labeled tickets for few-shot examples
│   ├── evaluate.py          # Accuracy evaluation script (89% accuracy)
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.jsx      # Main dashboard page
│   │   │   ├── ClassifyForm.jsx   # Ticket input form and results
│   │   │   ├── CategoryChart.jsx  # Category breakdown bar chart
│   │   │   └── MetricCard.jsx     # Reusable stat card
│   │   └── services/
│   │       └── api.js             # All backend API calls
│   ├── nginx.conf           # Nginx configuration for Docker
│   └── Dockerfile
├── backend/Dockerfile
├── docker-compose.yml
└── README.md
```

## How to run

### Option 1 — Docker (recommended)

Make sure Docker Desktop is running, then:

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/ticket-tagging-app.git
cd ticket-tagging-app

# Add your OpenAI API key
echo "OPENAI_API_KEY=your-key-here" > backend/.env

# Start everything
docker-compose up --build
```

Open http://localhost in your browser.

### Option 2 — Local development

**Backend:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Create backend/.env and add:
# OPENAI_API_KEY=your-key-here

uvicorn main:app --reload
```

**Frontend** (in a new terminal):
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Health check |
| GET | /health | Server status |
| POST | /classify | Classify a ticket |
| GET | /stats | Get dashboard metrics |
| GET | /tickets | Get all ticket history |

Interactive API docs available at http://localhost:8000/docs

## Evaluation Results

Tested on 18 tickets not used in training examples:

| Category | Accuracy |
|---|---|
| Technical Support | 67% |
| Billing & Payments | 100% |
| IT Support | 67% |
| Account Management | 100% |
| Shipping & Delivery | 100% |
| General Inquiry | 100% |
| **Overall** | **89%** |

Run the evaluation yourself:
```bash
cd backend
python evaluate.py
```

## Environment Variables

Create a file called `.env` inside the `backend/` folder:

```
OPENAI_API_KEY=your-openai-api-key-here
```

Get your API key from https://platform.openai.com/api-keys

**Never commit your `.env` file to GitHub.**
