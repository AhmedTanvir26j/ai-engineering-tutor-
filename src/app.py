from fastapi import FastAPI, UploadFile, File, Form
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain_openai import OpenAI
from langchain_core.prompts import PromptTemplate
from langgraph.graph import StateGraph, END
from langchain_core.documents import Document
import os
from dotenv import load_dotenv
from typing import TypedDict

load_dotenv()

app = FastAPI(title="Multi-Agent RAG Engineering Tutor System")

# Global vectorstore
vectorstore = None
embeddings = OpenAIEmbeddings()
llm = OpenAI(temperature=0)

# Define state
class AgentState(TypedDict):
    query: str
    documents: list[Document]
    response: str

# Functions
def retrieve(state: AgentState):
    if vectorstore:
        docs = vectorstore.similarity_search(state['query'], k=5)
    else:
        docs = []
    return {"documents": docs}

def explain(state: AgentState):
    docs_text = "\n".join([doc.page_content for doc in state['documents']])
    prompt = f"Explain the following topic using the provided documents.\n\nDocuments:\n{docs_text}\n\nQuery: {state['query']}"
    response = llm(prompt)
    return {"response": response}

def solve_problem(state: AgentState):
    docs_text = "\n".join([doc.page_content for doc in state['documents']])
    prompt = f"Solve the following engineering problem using the provided documents.\n\nDocuments:\n{docs_text}\n\nProblem: {state['query']}"
    response = llm(prompt)
    return {"response": response}

def generate_material(state: AgentState):
    docs_text = "\n".join([doc.page_content for doc in state['documents']])
    prompt = f"Generate study materials on the following topic using the provided documents.\n\nDocuments:\n{docs_text}\n\nTopic: {state['query']}"
    response = llm(prompt)
    return {"response": response}

# Router (simple keyword based)
def router(state: AgentState):
    query = state['query'].lower()
    if "explain" in query or "what is" in query:
        return "explain"
    elif "solve" in query or "calculate" in query or "problem" in query:
        return "solve"
    elif "generate" in query or "study" in query or "material" in query:
        return "generate"
    else:
        return "explain"  # default

# Graph
graph = StateGraph(AgentState)
graph.add_node("retrieve", retrieve)
graph.add_node("explain", explain)
graph.add_node("solve", solve_problem)
graph.add_node("generate", generate_material)

graph.add_edge("retrieve", "explain")
graph.add_edge("retrieve", "solve")
graph.add_edge("retrieve", "generate")

graph.set_entry_point("retrieve")

# Conditional routing
def route_to_agent(state: AgentState):
    agent = router(state)
    return agent

graph.add_conditional_edges("retrieve", route_to_agent, {"explain": "explain", "solve": "solve", "generate": "generate"})

graph.add_edge("explain", END)
graph.add_edge("solve", END)
graph.add_edge("generate", END)

app_graph = graph.compile()

# Process document
def process_document(file_path: str):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    docs = text_splitter.split_documents(documents)
    global vectorstore
    if vectorstore is None:
        vectorstore = Chroma.from_documents(docs, embeddings, persist_directory="./chroma_db")
    else:
        vectorstore.add_documents(docs)
    vectorstore.persist()

# Endpoints
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # Save file temporarily
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as f:
        content = await file.read()
        f.write(content)
    try:
        process_document(temp_path)
        return {"message": "Document processed and added to knowledge base"}
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

@app.post("/query")
async def query_system(query: str = Form(...)):
    if vectorstore is None:
        return {"error": "No documents uploaded yet"}
    result = app_graph.invoke({"query": query, "documents": [], "response": ""})
    return {"response": result['response']}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)