# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- Python 3.10+
- Node.js 18+
- Ollama installed

## Setup

### 1. Install and Setup Ollama

```bash
# Install from https://ollama.ai
# Then pull a model:
ollama pull llama3.2
```

### 2. Start Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend will run at http://localhost:8000

### 3. Start Frontend (in a new terminal)

```bash
cd frontend
npm install
npm run dev
```

Frontend will run at http://localhost:5173

## Usage

1. Open http://localhost:5173 in your browser
2. Upload a PDF paper
3. Read the paper on the left, chat with AI on the right
4. Select text to highlight or add notes
5. Ask questions about the paper in the chat

## That's it! 🎉

For detailed setup and troubleshooting, see [docs/SETUP.md](docs/SETUP.md)
