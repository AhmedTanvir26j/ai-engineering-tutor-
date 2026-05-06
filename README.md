# Multi-Agent RAG Engineering Tutor System

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-0.1+-orange.svg)](https://www.langchain.com/)

An AI-powered assistant that helps engineering students learn, solve problems, and generate study materials using uploaded documents (PDFs, notes, books). Built with multi-agent RAG (Retrieval-Augmented Generation) using LangChain and LangGraph.

## Features

- **Document Upload**: Upload PDF documents to build a personalized knowledge base
- **Intelligent Querying**: Ask questions and get responses based on your uploaded documents
- **Multi-Agent Reasoning**: Uses specialized agents for explaining concepts, solving problems, and generating study materials
- **Vector Search**: Efficient retrieval using ChromaDB vector database
- **API-Driven**: RESTful API for easy integration with other tools
- **n8n Integration**: Automated workflows for document processing and notifications

## Architecture

```
User / Google Drive / App
        ↓
        n8n (automation trigger)
        ↓
LangChain (processing + RAG)
        ↓
Vector Database (ChromaDB)
        ↓
LangGraph (multi-agent reasoning)
        ↓
Function Calling (tools)
        ↓
LLM Response (OpenAI)
        ↓
LangSmith (monitoring & evaluation)
```

## Prerequisites

- Python 3.8 or higher
- OpenAI API key
- LangSmith API key (optional, for monitoring)

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/engineering-tutor.git
   cd engineering-tutor
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables in `.env`:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   LANGCHAIN_API_KEY=your_langsmith_api_key_here
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_PROJECT=engineering-tutor
   ```

## Usage

### Running the Server

Start the FastAPI server:
```bash
python src/app.py
```

The server will start on http://localhost:8000. You can access the interactive API documentation at http://localhost:8000/docs.

### API Endpoints

#### Upload Document
**POST** `/upload`

Upload a PDF document to add to the knowledge base.

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/upload" \
     -F "file=@your_document.pdf"
```

**Response:**
```json
{
  "message": "Document processed and added to knowledge base"
}
```

#### Query the System
**POST** `/query`

Ask a question based on the uploaded documents. The system will automatically route to the appropriate agent (explain, solve problem, or generate material).

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/query" \
     -d "query=Explain Newton's laws of motion"
```

**Response:**
```json
{
  "response": "Newton's laws of motion are..."
}
```

### n8n Workflow

The project includes an n8n workflow (`n8n/engineering-tutor-workflow.json`) for automating document processing from Google Drive and sending notifications.

To use:
1. Import the workflow into your n8n instance
2. Configure the Google Drive and webhook nodes
3. Set up the API endpoint to point to your running server

## Development

### Project Structure
```
.
├── README.md
├── requirements.txt
├── n8n/
│   └── engineering-tutor-workflow.json
└── src/
    └── app.py
```

### Running Tests

(Add tests if implemented)

### Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [LangChain](https://www.langchain.com/) for the RAG framework
- [LangGraph](https://www.langchain.ai/langgraph) for multi-agent orchestration
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [OpenAI](https://openai.com/) for the LLM capabilities
```

### Query the System
POST to `/query` with a query string.

Example:
```bash
curl -X POST "http://localhost:8000/query" -d "query=Explain Newton's laws"
```

The system uses multi-agent reasoning to:
- Retrieve relevant documents
- Route to appropriate agent (explain, solve problem, generate study material)
- Generate response using LLM

## Integration with n8n

Set up n8n workflow to:
1. Monitor Google Drive for new uploads
2. Send the file to the `/upload` endpoint
3. Optionally, trigger queries or notifications

A sample n8n workflow is available in `n8n/engineering-tutor-workflow.json`.

## Monitoring

LangSmith is used for tracing and evaluation of the LangChain operations.