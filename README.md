# Study Technique Recommendation Agent

A full-stack AI agent that recommends a study technique based on a student's problem. The backend uses FastAPI, LangChain, and OpenAI. The frontend uses React with Vite.

The prompt includes:

- 3 few-shot examples
- Simple visible reasoning steps
- Tree-of-thought style reasoning paths
- Scored candidate techniques
- Final recommendation and action plan

## Project Structure

```text
study-technique-agent/
├── backend/
│   ├── __init__.py
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   └── src/
│       ├── App.jsx
│       ├── main.jsx
│       └── styles.css
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Then add your OpenAI API key:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

## Backend

From the project root:

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Backend runs at:

```text
http://127.0.0.1:8000
```

API endpoint:

```text
POST http://127.0.0.1:8000/recommend
```

Example request:

```json
{
  "problem": "I forget topics after reading."
}
```

## Frontend

From the project root/frontend:

```bash
npm install
npm run dev
```

Frontend runs at:

```text
http://localhost:5173
```

## How It Works

The backend sends the student's problem to a LangChain `ChatOpenAI` model. The system prompt asks the model to:

1. Identify the problem.
2. Explore three reasoning paths.
3. Score each possible technique.
4. Select the best method.
5. Return a final recommendation and action plan as JSON.

## Example Student Problems

```text
I forget topics after reading.
I understand lectures but cannot solve exam questions.
I get distracted and cannot study for long.
I study a lot but still score low in tests.
I memorize formulas but do not know when to use them.
```
