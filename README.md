# AI Tool-Calling Security Assistant

A DevSecOps assistant powered by AI with dynamic function calling capabilities. This application demonstrates LLM integration with FastAPI and React.

## 🎯 Features

- **Three Security Tools**:
  - `get_scan_results(project_id)` - Retrieves SAST/DAST scan results
  - `create_ticket(issue)` - Creates security tickets in SQLite database
  - `get_cve_info(cve_id)` - Looks up CVE vulnerability details

- **AI-Powered Decision Making**: LLM automatically decides which tools to call based on user queries
- **Comprehensive Logging**: All model decisions and tool calls are logged
- **Clean Architecture**: Separation of tool logic, AI layer, and API layer
- **Mock Mode**: Works without OpenAI API key for testing

## 📁 Project Structure

```
tool assistant/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── tools.py                # Security tools implementation
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment variables template
│   └── data/
│       ├── scan_results.json  # Mock SAST/DAST data
│       ├── cve_data.json      # CVE information
│       └── tickets.db         # SQLite database (auto-created)
├── frontend/
│   ├── src/
│   │   ├── App.jsx            # Main React component
│   │   ├── main.jsx           # React entry point
│   │   └── index.css          # Styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## 🚀 Setup Instructions

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables** (Optional - for OpenAI integration):
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```
   
   **Note**: The application works in mock mode without an API key for testing purposes.

4. **Start the FastAPI server**:
   ```bash
   python main.py
   ```
   
   The backend will be available at `http://localhost:8000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install Node.js dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```
   
   The frontend will be available at `http://localhost:3000`

## 🧪 Testing the Application

### Example Queries

Try these example queries to test the AI assistant:

1. **Get Scan Results**:
   - "What are the scan results for project_123?"
   - "Show me the vulnerabilities in project_456"

2. **CVE Lookup**:
   - "Tell me about CVE-2024-12345"
   - "What is CVE-2024-67890?"
   - "Look up CVE-2023-11111"

3. **Create Ticket**:
   - "Create a ticket for a high severity SQL injection in login.py"
   - "Create a critical ticket for command injection vulnerability"

### Expected Behavior

- The AI will analyze your query
- Decide which tool(s) to call
- Execute the tools
- Display the results with:
  - Model's decision reasoning
  - AI's natural language response
  - Detailed tool call information (arguments and results)

## 🔧 API Endpoints

- `GET /` - Health check
- `POST /api/ai-assistant` - Main assistant endpoint
  ```json
  {
    "prompt": "Your security question here"
  }
  ```
- `GET /api/tools` - List available tools

## 📊 Mock vs OpenAI Mode

### Mock Mode (Default)
- No API key required
- Uses keyword-based logic to simulate LLM decisions
- Perfect for testing and development
- Activated when `OPENAI_API_KEY` is not set or is the default value

### OpenAI Mode
- Requires valid OpenAI API key
- Uses GPT-4 with function calling
- Real AI-powered decision making
- Activated by setting `OPENAI_API_KEY` in `.env`

## 🏗️ Architecture

### Backend Components

1. **main.py**: FastAPI application with endpoints and LLM integration
2. **tools.py**: Security tool implementations with clear logging
3. **Data Files**: JSON files for mock scan results and CVE data
4. **SQLite DB**: Persistent storage for security tickets

### Frontend Components

1. **App.jsx**: Main React component with form and results display
2. **index.css**: Modern, responsive styling
3. **Vite**: Fast development server and build tool

## 📝 Key Features Implemented

✅ FastAPI service with `/api/ai-assistant` endpoint  
✅ Three required security tools with mock data  
✅ LLM function calling (OpenAI style)  
✅ Structured JSON responses  
✅ Comprehensive logging of model decisions  
✅ Minimal React frontend with results display  
✅ Mock mode for testing without API costs  
✅ Clean separation of concerns  
✅ Input validation and error handling  

## 🔒 Security Notes

- Mock data is used for demonstration
- SQLite database is local only
- No authentication implemented (as per task requirements)
- Suitable for development and testing environments

## 🛠️ Troubleshooting

**Backend won't start**:
- Ensure Python 3.8+ is installed
- Check all dependencies are installed: `pip install -r requirements.txt`

**Frontend won't start**:
- Ensure Node.js 16+ is installed
- Delete `node_modules` and run `npm install` again

**API connection error**:
- Ensure backend is running on port 8000
- Check CORS settings in `main.py`

**Mock mode not working**:
- Check logs for "Using mock LLM" message
- Ensure `.env` is not set or has default value

## 📚 Additional Information

This implementation fulfills all requirements for Task 1:
- ✅ FastAPI service with AI assistant endpoint
- ✅ Three security tools with proper functionality
- ✅ LLM-based tool selection and execution
- ✅ Clear logging of all decisions
- ✅ React frontend for user interaction
- ✅ Clean, modular architecture
- ✅ Input validation and error handling

The application is production-ready for development environments and can be easily extended with additional tools or features.
