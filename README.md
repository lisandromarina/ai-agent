# AI Agent Backend

A FastAPI-based backend service for an AI-powered agent that can handle natural language conversations and perform calendar booking operations using Google Calendar integration.

## Features

- 🤖 **AI-Powered Chat**: Natural language processing using OpenAI's ChatGPT
- 📅 **Calendar Integration**: Automatic calendar booking via Google Calendar API
- 🚀 **FastAPI**: High-performance async API framework
- 🔄 **CORS Support**: Configured for frontend integration
- 📝 **Structured Logging**: Comprehensive logging with Loguru

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- Google Calendar API credentials (for calendar booking functionality)
- OpenAI API key (for AI agent functionality)

## Installation

### 1. Create a Virtual Environment

```bash
python -m venv venv
```

### 2. Activate the Virtual Environment

**On Windows (PowerShell):**
```powershell
venv\Scripts\activate
```

**On Windows (Command Prompt):**
```cmd
venv\Scripts\activate.bat
```

**On Linux/macOS:**
```bash
source venv/bin/activate
```

### 3. Upgrade pip (Recommended)

```bash
pip install --upgrade pip
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the root directory (`AI-Agent-backend/`) with the following variables:

```env
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Google Calendar API Configuration
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=your_redirect_uri
```

**Note:** Make sure to add `.env` to your `.gitignore` (already included) to keep your credentials secure.

## Running the Application

### Option 1: Using PowerShell Script (Windows)

Simply run:
```powershell
.\run.ps1
```

This will activate the virtual environment and start the server.

### Option 2: Manual Start

1. Activate the virtual environment (see Installation step 2)
2. Run the application:
```bash
python src/main.py
```

The server will start on `http://localhost:8000`

### Option 3: Using Uvicorn Directly

```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### Base URL
```
http://localhost:8000
```

### Endpoints

#### POST `/agent/chat`
Send a message to the AI agent and potentially book a calendar event.

**Request Body:**
```json
{
  "prompt": "Schedule a meeting tomorrow at 2 PM"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Booked successfully!"
}
```

Or if the agent needs more information:
```json
{
  "status": "pending",
  "message": "What is the duration of the meeting?"
}
```

### API Documentation

Once the server is running, you can access:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Project Structure

```
AI-Agent-backend/
├── src/
│   ├── agent/
│   │   ├── agent.py          # ChatGPT agent implementation
│   │   └── router.py         # API routes
│   ├── tools/
│   │   └── calendar_service.py  # Google Calendar integration
│   ├── utils/
│   │   └── logger.py         # Logging configuration
│   └── main.py               # FastAPI application entry point
├── venv/                     # Virtual environment (not in git)
├── requirements.txt          # Python dependencies
├── run.ps1                   # PowerShell script to run backend
├── run-all.ps1              # Script to run both backend and frontend
├── install.bash              # Installation script for Linux/macOS
└── .gitignore               # Git ignore rules
```

## Development

### Code Formatting

The project uses `black` for code formatting:

```bash
black src/
```

### Linting

Linting is done with `flake8`:

```bash
flake8 src/
```

### Testing

Run tests with pytest:

```bash
pytest
```

## CORS Configuration

The API is configured to accept requests from:
- `http://localhost:3000` (React default port)
- `http://localhost:5173` (Vite default port)

To modify CORS settings, edit `src/main.py`.

## Troubleshooting

### Virtual Environment Issues
- Make sure you're using Python 3.10 or higher
- If activation fails, try using the full path: `.\venv\Scripts\Activate.ps1`

### Import Errors
- Ensure the virtual environment is activated
- Verify all dependencies are installed: `pip list`
- Reinstall dependencies if needed: `pip install -r requirements.txt`

### API Key Issues
- Verify your `.env` file exists and contains all required variables
- Check that environment variables are being loaded correctly
- Ensure API keys are valid and have proper permissions
