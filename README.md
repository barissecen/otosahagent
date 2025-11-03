# Otosaha Agent

An intelligent agentic application that combines Retrieval Augmented Generation (RAG) with web search to provide comprehensive answers to user queries.

## Features

- **Hybrid Vector Search**: Searches your internal knowledge base using Qdrant's hybrid search (dense + sparse vectors)
- **Web Search Integration**: Complements knowledge base with real-time web search using Tavily
- **Intelligent Synthesis**: Uses OpenAI's GPT models to generate comprehensive, descriptive answers
- **Modern UI**: Beautiful, responsive Next.js frontend with dark mode support
- **FastAPI Backend**: High-performance async API built with Python 3.12

## Architecture

```
┌─────────────┐
│  Frontend   │  Next.js + React + Tailwind CSS
│   (UI)      │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────────────────────────────┐
│      FastAPI Backend                │
│  ┌───────────────────────────────┐  │
│  │         Agent                 │  │
│  └─────┬─────────────────┬───────┘  │
│        │                 │          │
│  ┌─────▼──────┐   ┌──────▼──────┐  │
│  │  Qdrant    │   │   Tavily    │  │
│  │  Service   │   │   Service   │  │
│  └────────────┘   └─────────────┘  │
│                                    │
│  ┌───────────────────────────────┐  │
│  │      LLM Service (OpenAI)     │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
```

## Prerequisites

- Python 3.12+
- **uv** package manager (install from https://github.com/astral-sh/uv)
- Node.js 18+ and npm
- Qdrant vector database (running locally or cloud)
- OpenAI API key
- Tavily API key

## Installation

### 1. Clone and Navigate to Project

```bash
cd otosahaAgent
```

### 2. Set Up Backend

```bash
# Create virtual environment using uv
uv venv .venv

# Activate virtual environment
# On macOS/Linux:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate

# Install dependencies using uv
uv pip install -r requirements.txt
```

Or use the startup script:
```bash
./start_backend.sh
```

### 3. Set Up Frontend

```bash
cd frontend

# Install dependencies
npm install

cd ..
```

### 4. Configure Environment Variables

```bash
# Copy example environment file
cp env.example .env

# Edit .env with your API keys and configuration
nano .env  # or use your preferred editor
```

Required environment variables:
- `OPENAI_API_KEY`: Your OpenAI API key
- `TAVILY_API_KEY`: Your Tavily API key
- `QDRANT_URL`: Qdrant instance URL (default: http://localhost:6333)
- `QDRANT_COLLECTION_NAME`: Name of your Qdrant collection

## Running the Application

### Start Backend

```bash
# Activate virtual environment if not already active
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run FastAPI server
python -m backend.main

# Or use uvicorn directly
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at `http://localhost:8000`

### Start Frontend

```bash
# In a new terminal
cd frontend
npm run dev
```

The frontend will be available at `http://localhost:3000`

## Usage

1. Open your browser and navigate to `http://localhost:3000`
2. Enter your question in the search box
3. The agent will:
   - Search your Qdrant knowledge base
   - Search the web using Tavily
   - Generate a comprehensive answer using OpenAI
4. View the response along with sources from both knowledge base and web

## API Endpoints

### POST /query

Submit a query to the agent.

**Request:**
```json
{
  "query": "What is the capital of France?",
  "qdrant_limit": 5,
  "tavily_limit": 5
}
```

**Response:**
```json
{
  "response": "Comprehensive answer...",
  "query": "What is the capital of France?",
  "sources": {
    "qdrant": [...],
    "tavily": [...]
  }
}
```

### GET /health

Check backend health status.

## Project Structure

```
otosahaAgent/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── agent.py             # Agent orchestration
│   ├── config.py            # Configuration management
│   └── services/
│       ├── __init__.py
│       ├── qdrant_service.py    # Qdrant integration
│       ├── tavily_service.py    # Tavily integration
│       └── llm_service.py       # OpenAI integration
├── frontend/
│   ├── app/
│   │   ├── layout.tsx       # Root layout
│   │   ├── page.tsx         # Main page
│   │   └── globals.css      # Global styles
│   ├── components/
│   │   ├── QueryInput.tsx   # Search input component
│   │   ├── ResponseDisplay.tsx  # Results display
│   │   └── LoadingSpinner.tsx   # Loading indicator
│   └── lib/
│       ├── api.ts           # API client
│       └── utils.ts         # Utilities
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── .gitignore
└── README.md
```

## Development

### Backend Development

The backend uses FastAPI with async/await for high performance. Key features:
- Structured logging
- Error handling
- CORS configuration
- Type hints throughout

### Frontend Development

The frontend is built with Next.js 14 (App Router) and React 18:
- TypeScript for type safety
- Tailwind CSS for styling
- Dark mode support
- Responsive design

## Troubleshooting

### Backend won't start
- Ensure Python 3.12+ is installed
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify Qdrant is running: `curl http://localhost:6333/health`

### Frontend won't connect to backend
- Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env`
- Verify CORS settings in `backend/main.py`

### No results from Qdrant
- Verify your collection name in `.env`
- Check that your collection has data indexed
- Ensure hybrid search is configured in Qdrant

### API key errors
- Double-check all API keys in `.env`
- Ensure `.env` file is in the project root
- Restart the backend after changing `.env`

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

