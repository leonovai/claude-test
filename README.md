# Interactive Scientific Papers Reader

A modern web application for reading and interacting with scientific papers using AI assistance.

## Features

- 📄 **PDF Parsing**: Advanced PDF parsing with Docling to extract text and images
- 🤖 **AI Chat Interface**: Multi-tab chat interface powered by local LLMs (via Ollama)
- ✏️ **Annotations**: Highlight text, make notes, and interact with the paper
- 💬 **Context-Aware Chat**: Annotations automatically flow to the AI for better context
- 🎨 **Modern UI**: Clean two-column interface (paper viewer + chat)

## Architecture

### Backend
- **FastAPI** - REST API framework
- **Docling** - PDF parsing and content extraction
- **Ollama** - Local LLM inference
- **LangChain** - LLM orchestration and agent framework
- **SQLite** - Database for annotations and chat history
- **Python 3.10+**

### Frontend
- **Vue 3** - Progressive JavaScript framework (Composition API)
- **Vite** - Build tool and dev server
- **TailwindCSS** - Utility-first CSS framework
- **Markdown-it** - Markdown rendering for chat
- **PDF.js** - PDF rendering with annotation support

## Project Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Configuration, settings
│   │   ├── models/       # Database models
│   │   └── services/     # Business logic (PDF, LLM, annotations)
│   ├── tests/            # Backend tests
│   └── requirements.txt  # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/   # Vue components
│   │   ├── views/        # Page views
│   │   ├── services/     # API clients
│   │   └── stores/       # State management
│   └── package.json      # Node dependencies
└── docs/                 # Additional documentation
```

## Getting Started

### Prerequisites

- Python 3.10+
- Node.js 18+
- Ollama installed and running

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The application will be available at `http://localhost:5173`

### Ollama Setup

Install Ollama from [ollama.ai](https://ollama.ai) and pull a model:

```bash
ollama pull llama3.2  # or mistral, phi3, etc.
```

## Usage

1. **Upload a PDF**: Click "Upload Paper" and select a scientific paper
2. **Read & Annotate**: Highlight text, add notes in the left column
3. **Chat**: Ask questions about the paper in the right column
4. **Multiple Chats**: Create multiple chat tabs for different topics

## Development

### Backend Development

```bash
cd backend
# Run with auto-reload
uvicorn app.main:app --reload --port 8000

# Run tests
pytest
```

### Frontend Development

```bash
cd frontend
# Run dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## API Endpoints

- `POST /api/upload` - Upload and parse PDF
- `GET /api/papers/{paper_id}` - Get paper content
- `POST /api/annotations` - Create annotation
- `GET /api/annotations/{paper_id}` - Get all annotations
- `POST /api/chat` - Send chat message
- `GET /api/chat/{session_id}` - Get chat history

## Configuration

### Backend Configuration

Edit `backend/app/core/config.py`:

```python
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "llama3.2"
DATABASE_URL = "sqlite:///./papers.db"
```

### Frontend Configuration

Edit `frontend/src/config.js`:

```javascript
export const API_BASE_URL = 'http://localhost:8000'
```

## Contributing

This is a personal project, but feel free to fork and adapt it for your needs!

## License

MIT License - feel free to use this for your research and projects.

## Troubleshooting

### Ollama Connection Issues
- Ensure Ollama is running: `ollama serve`
- Check the model is downloaded: `ollama list`

### PDF Parsing Issues
- Large PDFs may take time to process
- Check backend logs for Docling errors

### Frontend CORS Issues
- Ensure backend CORS settings allow frontend origin
- Check `backend/app/main.py` CORS configuration

## Roadmap

- [ ] Support for multiple PDF formats
- [ ] Export annotations to Markdown/JSON
- [ ] Collaborative features (multiple users)
- [ ] Cloud deployment guide
- [ ] Docker containerization
- [ ] Citation extraction and linking
- [ ] Reference management integration

---

**Built with ❤️ for researchers and paper readers**
