# 🚀 Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- pip (Python package manager)
- npm (Node.js package manager)

## One-Command Setup

### Option 1: Automatic Startup (Recommended)

```bash
./start.sh
```

This will:
1. Start the backend server on `http://localhost:8000`
2. Start the frontend on `http://localhost:3000`
3. Open your browser to the application

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python main.py
```

Backend will run on `http://localhost:8000`

#### Frontend Setup (in a new terminal)

```bash
cd frontend
npm install
npm run dev
```

Frontend will run on `http://localhost:3000`

## Using the Application

### Example Queries

1. **Check Scan Results**:
   ```
   What are the scan results for project_123?
   ```

2. **Lookup CVE Information**:
   ```
   Tell me about CVE-2024-12345
   ```

3. **Create Security Ticket**:
   ```
   Create a high severity ticket for SQL injection in login.py
   ```

### Available Projects
- `project_123` - Contains 2 SAST issues and 1 DAST issue
- `project_456` - Contains 1 critical SAST issue

### Available CVEs
- `CVE-2024-12345` - Critical severity Log4j vulnerability
- `CVE-2024-67890` - High severity SQL injection
- `CVE-2023-11111` - Medium severity XSS vulnerability

## Understanding the Response

Each response shows:
1. **Model Decision** - What the AI decided to do
2. **AI Response** - Natural language explanation
3. **Tool Calls** - Detailed information about:
   - Which tool was called
   - Arguments passed to the tool
   - Results returned from the tool

## Configuration

### Using OpenAI (Optional)

By default, the app runs in **mock mode** (no API key needed).

To use real OpenAI:
1. Create `.env` file in the `backend` directory:
   ```bash
   cd backend
   cp .env.example .env
   ```
2. Edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-key-here
   ```
3. Restart the backend

## Troubleshooting

### Port Already in Use

**Backend (8000)**:
```bash
lsof -ti:8000 | xargs kill -9
```

**Frontend (3000)**:
```bash
lsof -ti:3000 | xargs kill -9
```

### Dependencies Not Installing

**Backend**:
```bash
cd backend
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

**Frontend**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Database Issues

The SQLite database is auto-created. To reset:
```bash
rm backend/data/tickets.db
# Restart backend - it will recreate the database
```

## API Documentation

Once the backend is running, visit:
- Interactive API docs: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

## Testing the API Directly

```bash
# Health check
curl http://localhost:8000/

# List available tools
curl http://localhost:8000/api/tools

# Ask a question
curl -X POST http://localhost:8000/api/ai-assistant \
  -H "Content-Type: application/json" \
  -d '{"prompt":"What are the scan results for project_123?"}'
```

## Project Structure

```
tool assistant/
├── backend/          # FastAPI application
│   ├── main.py      # API endpoints and LLM integration
│   ├── tools.py     # Security tools implementation
│   └── data/        # Mock data files
├── frontend/         # React application
│   └── src/         # React components
├── README.md        # Full documentation
├── QUICKSTART.md    # This file
└── start.sh         # Startup script
```

## Next Steps

1. Try the example queries above
2. Check the logs in the terminal for model decisions
3. View tool calls in the web interface
4. Modify `data/scan_results.json` or `data/cve_data.json` to add your own data
5. Optionally configure OpenAI API for real AI responses

## Need Help?

- Check the main README.md for detailed documentation
- View logs in the terminal for debugging
- Ensure both backend and frontend are running
- Check that ports 8000 and 3000 are available

---

**Task 1 Complete** ✅
- FastAPI service with AI assistant endpoint
- Three security tools (scan, CVE lookup, ticket creation)
- LLM-based tool selection
- Comprehensive logging
- React frontend
- Mock mode for testing without API costs
