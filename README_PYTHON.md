# Web Data Agent Pro - Python Version

An AI-powered web data retrieval and processing platform built with Python, featuring intelligent summarization and keyword extraction using Ollama local LLMs.

## Features

- **AI-Powered Analysis**: Intelligent summarization and keyword extraction using Ollama local LLMs
- **Universal Scraping**: Works with any website using BeautifulSoup and Selenium
- **Multiple Data Types**: Extract articles, prices, reviews, tables, and more
- **Flexible Output Formats**: JSON, CSV, or plain text
- **Professional Frontend**: Modern, responsive web interface with tabbed results

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌────────────────────┐
│   User Request  │───▶│  Flask Backend   │───▶│  Web Scraper       │
└─────────────────┘    └──────────────────┘    └────────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌────────────────────┐
│  Enhanced Data  │◀───│  Content Analyzer│◀───│   LLM Processor    │
└─────────────────┘    └──────────────────┘    └────────────────────┘
```

## Technology Stack

- **Backend**: Python, Flask, BeautifulSoup, Selenium
- **AI/LLM**: Ollama with local LLMs (Llama2, Mistral, etc.)
- **Frontend**: HTML5, CSS3, JavaScript
- **Web Scraping**: BeautifulSoup (static) + Selenium (dynamic)

## Setup Instructions

### Prerequisites

1. Python 3.8 or higher
2. ChromeDriver for Selenium (matching your Chrome version)
3. Ollama installed with a model (e.g., llama2, mistral)

### Backend Setup

1. Navigate to the python_backend directory:
   ```bash
   cd python_backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up your Ollama configuration in the `.env` file:
   ```bash
   OLLAMA_URL=http://localhost:11434/api/generate
   OLLAMA_MODEL=llama2  # or mistral, or any model you have installed
   ```

5. Run the backend server:
   ```bash
   python app.py
   ```
   The backend will be available at `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Run the frontend server:
   ```bash
   python server.py
   ```
   The frontend will be available at `http://localhost:3000`

## API Endpoints

### Health Check
```
GET http://localhost:5000/health
```

### Process Data Request
```
POST http://localhost:5000/api/data-agent/process
```

**Request Body:**
```json
{
  "url": "https://example.com",
  "dataType": "articles",
  "format": "json",
  "instructions": "Extract only titles and dates"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "title": "Example Domain",
    "summary": "AI-generated summary of the content",
    "keywords": ["example", "domain", "web"],
    // ... extracted data
  },
  "metadata": {
    "url": "https://example.com",
    "dataType": "articles",
    "format": "json",
    "extractedAt": "2025-09-27T10:00:00.000Z"
  }
}
```

## Usage Examples

### Extract Articles with AI Analysis
```json
{
  "url": "https://techcrunch.com",
  "dataType": "articles"
}
```

### Extract Product Prices
```json
{
  "url": "https://example-shop.com",
  "dataType": "prices",
  "format": "csv"
}
```

### Custom Instructions
```json
{
  "url": "https://news-site.com",
  "instructions": "Extract only the main headlines and their publication dates"
}
```

## Project Structure

```
├── python_backend/
│   ├── app.py              # Main Flask application
│   ├── scraper.py          # Web scraping logic
│   ├── analyzer.py         # AI content analysis
│   ├── requirements.txt    # Python dependencies
│   └── .env               # Environment variables
├── frontend/
│   ├── index.html          # Main frontend page
│   ├── server.py           # Simple server for frontend
│   └── assets/            # CSS, JS, images
└── README_PYTHON.md       # This file
```

## Configuration

Environment variables in `.env`:
- `OLLAMA_URL`: Ollama API endpoint (default: http://localhost:11434/api/generate)
- `OLLAMA_MODEL`: Model to use (default: llama2)
- `PORT`: Backend server port (default: 5000)

## License

MIT