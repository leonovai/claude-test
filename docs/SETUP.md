# Setup Guide - Interactive Scientific Papers Reader

This guide will walk you through setting up the application from scratch.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10 or higher** - [Download Python](https://www.python.org/downloads/)
- **Node.js 18 or higher** - [Download Node.js](https://nodejs.org/)
- **Ollama** - [Install Ollama](https://ollama.ai/)

## Step 1: Install Ollama and Download a Model

### 1.1 Install Ollama

Visit [ollama.ai](https://ollama.ai/) and follow the installation instructions for your operating system.

### 1.2 Start Ollama Service

```bash
# Start Ollama (usually runs automatically after installation)
ollama serve
```

### 1.3 Download a Model

Choose and download one of these recommended models:

```bash
# Recommended: Llama 3.2 (good balance of speed and quality)
ollama pull llama3.2

# Alternative: Mistral (faster, slightly less capable)
ollama pull mistral

# Alternative: Phi-3 (very fast, good for testing)
ollama pull phi3
```

Verify the model is installed:

```bash
ollama list
```

## Step 2: Set Up the Backend

### 2.1 Navigate to Backend Directory

```bash
cd backend
```

### 2.2 Create a Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 2.3 Install Dependencies

```bash
pip install -r requirements.txt
```

This may take a few minutes as it installs all the required packages including:
- FastAPI for the API
- Docling for PDF parsing
- LangChain for LLM orchestration
- Ollama for local LLM inference
- SQLAlchemy for database management

### 2.4 Configure Environment Variables (Optional)

If you want to customize settings, copy the example environment file:

```bash
cp .env.example .env
```

Then edit `.env` to change:
- `OLLAMA_MODEL` - Change the model name if you downloaded a different one
- `OLLAMA_BASE_URL` - If Ollama is running on a different host/port
- Database settings, upload limits, etc.

### 2.5 Start the Backend Server

```bash
uvicorn app.main:app --reload
```

The backend API will start at `http://localhost:8000`

You can access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

**Keep this terminal window open!**

## Step 3: Set Up the Frontend

Open a **new terminal window** for the frontend.

### 3.1 Navigate to Frontend Directory

```bash
cd frontend
```

### 3.2 Install Dependencies

```bash
npm install
```

This will install all frontend dependencies including:
- Vue 3 for the UI framework
- Vite for fast development and building
- TailwindCSS for styling
- Markdown-it for rendering markdown
- Axios for API calls

### 3.3 Start the Development Server

```bash
npm run dev
```

The frontend will start at `http://localhost:5173`

**Keep this terminal window open too!**

## Step 4: Access the Application

Open your web browser and navigate to:

```
http://localhost:5173
```

You should see the Interactive Scientific Papers Reader homepage!

## Step 5: Test the Application

### 5.1 Upload a Paper

1. Click the upload area or drag-and-drop a PDF file
2. Wait for the paper to be processed (this may take 30 seconds to a few minutes depending on the paper size)
3. You'll be automatically redirected to the paper view

### 5.2 Interact with the Paper

- **Left Column**: Read the paper content
  - Select text and click "Highlight" to create a highlight
  - Select text and click "Note" to add a note with your thoughts

- **Right Column**: Chat with AI about the paper
  - Type questions in the chat input
  - The AI has access to the full paper content and your annotations
  - Create multiple chat tabs for different topics

### 5.3 Example Questions to Ask

- "What is the main contribution of this paper?"
- "Can you explain the methodology in simpler terms?"
- "What are the limitations mentioned by the authors?"
- "How does this relate to [some other concept]?"

## Troubleshooting

### Backend Issues

#### "Ollama not available" Error

**Problem**: Backend can't connect to Ollama

**Solutions**:
1. Make sure Ollama is running: `ollama serve`
2. Check if the model is downloaded: `ollama list`
3. Try pulling the model again: `ollama pull llama3.2`
4. Check if Ollama is on a different port (default is 11434)

#### PDF Parsing Fails

**Problem**: PDF upload succeeds but parsing fails

**Solutions**:
1. Try a different PDF - some PDFs are scanned images and require OCR
2. Check backend logs for specific errors
3. Ensure the PDF is not password-protected or corrupted
4. Make sure you have enough disk space in the uploads directory

#### Database Errors

**Problem**: Database-related errors on startup

**Solutions**:
1. Delete the database file: `rm papers.db`
2. Restart the backend - it will create a fresh database
3. Check file permissions in the backend directory

### Frontend Issues

#### "Cannot connect to backend" Error

**Problem**: Frontend can't reach the backend API

**Solutions**:
1. Make sure backend is running on port 8000
2. Check CORS settings in `backend/app/main.py`
3. Clear browser cache and reload

#### Markdown Not Rendering Properly

**Problem**: Chat messages or paper content looks broken

**Solutions**:
1. Clear browser cache
2. Check browser console for JavaScript errors
3. Try a different browser

### Performance Issues

#### Slow PDF Processing

**Solutions**:
1. Large PDFs (>100 pages) take longer to process
2. First upload after startup is slower (models loading)
3. Consider using a faster machine or reducing PDF size

#### Slow Chat Responses

**Solutions**:
1. Use a smaller/faster model like `phi3`
2. Reduce context length in backend config
3. Make sure your computer meets Ollama's requirements
4. Close other heavy applications

## Development Tips

### Backend Development

```bash
# Run with auto-reload (already enabled with --reload)
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Run tests (if you add them)
pytest

# Check code style
black app/
flake8 app/
```

### Frontend Development

```bash
# Run dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code (if configured)
npm run lint
```

### Database Management

```bash
# View database contents (install sqlite3)
sqlite3 papers.db

# In sqlite3 shell:
.tables                          # List tables
SELECT * FROM papers;            # View papers
SELECT * FROM annotations;       # View annotations
SELECT * FROM chat_sessions;     # View chat sessions
```

## Next Steps

### Customization Ideas

1. **Change Models**: Try different Ollama models for different trade-offs
2. **Adjust Context**: Modify `MAX_CONTEXT_LENGTH` to include more/less context
3. **Custom Prompts**: Edit the system prompt in `backend/app/services/llm_service.py`
4. **UI Themes**: Customize TailwindCSS colors in `frontend/tailwind.config.js`
5. **Add Features**:
   - Export annotations to Markdown
   - Collaborative features
   - Citation extraction
   - Integration with reference managers

### Deployment

For production deployment, consider:

1. **Backend**:
   - Use production ASGI server (Gunicorn + Uvicorn)
   - Use PostgreSQL instead of SQLite
   - Add authentication/authorization
   - Set up proper logging and monitoring

2. **Frontend**:
   - Build for production: `npm run build`
   - Serve with Nginx or similar
   - Enable HTTPS
   - Configure proper CORS

3. **Ollama**:
   - Consider using a GPU for faster inference
   - Set up on a separate server if needed
   - Monitor resource usage

## Getting Help

- Check the main `README.md` for project overview
- Review API documentation at `http://localhost:8000/docs`
- Check backend logs for detailed error messages
- Check browser console for frontend errors

## System Requirements

### Minimum Requirements
- CPU: 4 cores
- RAM: 8 GB
- Disk: 10 GB free space
- OS: Windows 10/11, macOS 11+, or Linux

### Recommended Requirements
- CPU: 8+ cores
- RAM: 16+ GB
- Disk: 20+ GB free space (more for large paper collections)
- GPU: Optional, but speeds up LLM inference significantly

## Common Configuration Options

### Backend Configuration (`.env` or `config.py`)

```bash
# Use a different model
OLLAMA_MODEL="mistral"

# Adjust temperature (0.0 = deterministic, 1.0 = creative)
OLLAMA_TEMPERATURE=0.5

# Increase context window
MAX_CONTEXT_LENGTH=16000

# Change upload size limit (in bytes)
MAX_UPLOAD_SIZE=104857600  # 100MB
```

### Frontend Configuration

Edit `frontend/src/services/api.js` to change the API URL if deploying remotely:

```javascript
const API_BASE_URL = 'https://your-backend-domain.com/api'
```

---

**Congratulations!** You should now have a fully functional Interactive Scientific Papers Reader. Enjoy exploring scientific papers with AI assistance! 🎉
