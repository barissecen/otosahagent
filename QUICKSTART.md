# Quick Start Guide

Get your Otosaha Agent up and running in minutes!

## Prerequisites Check

- [ ] Python 3.12+ installed
- [ ] **uv package manager installed** (install from https://github.com/astral-sh/uv)
- [ ] Node.js 18+ and npm installed
- [ ] Qdrant running (local or cloud)
- [ ] OpenAI API key
- [ ] Tavily API key
- [ ] Your Qdrant collection is set up and populated

## Setup Steps

### 1. Configure Environment

```bash
# Copy the example environment file
cp env.example .env

# Edit .env with your API keys and configuration
nano .env  # or use your preferred editor
```

Minimum required configuration:
```env
OPENAI_API_KEY=sk-your-key-here
TAVILY_API_KEY=tvly-your-key-here
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION_NAME=documents
```

### 2. Set Up Embeddings

**Important**: You need to configure your embedding models before the agent can search your Qdrant database.

1. Edit `backend/services/embedding_service.py`
2. Implement `generate_embeddings()` method with your models
3. See `SETUP_EMBEDDINGS.md` for detailed instructions

Example using OpenAI:
```python
async def generate_embeddings(self, text: str):
    response = await self.client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )
    dense_vector = response.data[0].embedding
    sparse_vector = {}  # Your sparse implementation
    return dense_vector, sparse_vector
```

### 3. Start Backend

```bash
# Option 1: Using the startup script (recommended)
./start_backend.sh

# Option 2: Manual start with uv
uv venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
python -m backend.main
```

Backend will start at `http://localhost:8000`

### 4. Start Frontend (New Terminal)

```bash
# Option 1: Using the startup script
./start_frontend.sh

# Option 2: Manual start
cd frontend
npm install
npm run dev
```

Frontend will start at `http://localhost:3000`

### 5. Test the Application

1. Open `http://localhost:3000` in your browser
2. Type a question in the search box
3. Press Enter or click the search icon
4. Wait for the AI agent to:
   - Search your Qdrant knowledge base
   - Search the web with Tavily
   - Generate a comprehensive answer with OpenAI

## Verify Everything Works

### Test Backend Directly

```bash
curl http://localhost:8000/health
```

Should return:
```json
{"status":"healthy","message":"All services operational"}
```

### Test Query Endpoint

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is this knowledge base about?"}'
```

## Troubleshooting

### Backend won't start
```
Error: Failed to connect to Qdrant
```
**Solution**: Make sure Qdrant is running. Check `QDRANT_URL` in `.env`

### No results from Qdrant
```
Warning: No vectors provided for search
```
**Solution**: Configure your embedding models in `backend/services/embedding_service.py`

### Frontend can't connect
```
Backend service unavailable
```
**Solution**: Check backend is running on port 8000

### API key errors
```
Error: Invalid API key
```
**Solution**: Verify your API keys in `.env` file

## Next Steps

- Configure your embedding models (see `SETUP_EMBEDDINGS.md`)
- Customize the UI in `frontend/app/page.tsx`
- Adjust search limits in the query request
- Add more sophisticated error handling
- Implement caching for better performance

## Need Help?

- Check the full [README.md](README.md)
- See [SETUP_EMBEDDINGS.md](SETUP_EMBEDDINGS.md) for embedding setup
- Review backend logs in the terminal
- Check Qdrant logs for vector search issues

## Production Deployment

For production:
1. Set `DEBUG=false` in `.env`
2. Use a production build: `cd frontend && npm run build && npm start`
3. Use a proper WSGI server for backend (gunicorn, uvicorn with workers)
4. Configure proper CORS origins
5. Use environment-specific API keys
6. Enable HTTPS

