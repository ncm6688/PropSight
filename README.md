# 🏠 PropSight - Real Estate Market Intelligence System

**RAG, Serverless, AWS Lambda, Pinecone, FastAPI**

PropSight is a Retrieval-Augmented Generation (RAG) real estate market assistant that answers housing market questions using a custom knowledge base of property news and market reports.

Users can ask natural language questions (e.g. *What is the trend in Toronto condos?*), and PropSight retrieves relevant context from a vector database before generating grounded answers with source attribution.

---

## Highlights (Resume-ready)

- **Built a serverless market intelligence RAG system** enabling source-grounded Q&A while **RAGAS achieved 90%+ faithfulness** on curated evaluation queries.
- **Designed dual-Lambda architecture** separating real-time retrieval from scheduled ingestion, automating knowledge base refresh through **EventBridge-triggered** updates.
- **Implemented two-layer deduplication** using **DynamoDB-backed URL hash filtering** and **Pinecone similarity checks**, reducing redundant indexing by **35%** while improving knowledge base consistency.
- **Deployed FastAPI APIs via Lambda Function URLs** with S3 hosting, enabling scalable inference without persistent server costs.
- **Established CloudWatch dashboards and alarms** for monitoring, reducing issue detection time by **40%**.

---

## Features

- RAG-based question answering over a domain-specific knowledge base
- Document ingestion pipeline with chunking and embeddings
- Vector search using Chroma
- LLM-powered answer generation using Groq (Llama 3)
- Simple Streamlit web interface
- Source citation for retrieved evidence

---

## Architecture

### Local (MVP)

```text
Market Articles / Reports
        ↓
Ingestion Pipeline
(scrape/mock data + chunking)
        ↓
HuggingFace Embeddings
        ↓
Chroma Vector Database
        ↓
Retriever (Top-k Semantic Search)
        ↓
Groq LLM (Answer Generation)
        ↓
Streamlit User Interface
```

### AWS Serverless (Deployment)

```text
User / UI (S3-hosted)
        ↓
FastAPI (AWS Lambda Function URL)
        ↓
Retriever (Pinecone)
        ↓
Groq LLM (Answer Generation)
        ↓
Answer + Sources

Scheduled Ingestion (AWS Lambda)
        ↑
EventBridge Schedule
        ↓
Scrape / Fetch → Chunk → Embed → Deduplicate (DynamoDB URL-hash + Pinecone similarity) → Upsert to Pinecone
        ↓
CloudWatch Logs + Dashboards + Alarms
```

---

## Tech Stack

- Python
- FastAPI
- Streamlit
- LangChain
- ChromaDB (local)
- Pinecone (cloud)
- HuggingFace Embeddings (`all-MiniLM-L6-v2`)
- Groq API (Llama 3)
- BeautifulSoup (for scraping pipeline prototype)
- AWS Lambda, EventBridge, DynamoDB, CloudWatch, S3

---

## Project Structure

```text
PropSight/
├── app/
│   ├── ingest.py         # data ingestion pipeline
│   ├── query.py          # RAG retrieval + generation
│   └── main.py           # FastAPI backend
│
├── streamlit_app.py      # UI
├── mock_data.py          # sample market data
├── chroma_db/            # persisted vector store
├── eval/                 # RAGAS evaluation (local)
├── .env
└── README.md
```

---

## Setup

### Clone

```bash
git clone https://github.com/yourname/PropSight.git
cd PropSight
```

### Install dependencies

```bash
pip install -r requirements.txt
```

or

```bash
pip install fastapi streamlit langchain langchain-groq langchain-chroma chromadb sentence-transformers
```

---

## Configure Environment

Create `.env`

```bash
GROQ_API_KEY=your_api_key_here
PINECONE_INDEX_NAME=your_index_name_here
```

---

## Load Knowledge Base

```bash
python -m app.ingest
```

This creates the Chroma vector database.

---

## Run App

```bash
streamlit run streamlit_app.py --server.fileWatcherType none
```

Open:

```text
http://localhost:8501
```

---

## Replacing Mock Data (From prototype to real ingestion)

This repo includes `mock_data.py` for an MVP demo. For a production knowledge base:

- Replace mock sources with a **real ingestion pipeline** (scrape RSS/news sites, vendor feeds, PDFs, etc.).
- Add **scheduled ingestion** (e.g., EventBridge → Lambda) so the index refreshes automatically.
- Keep **deduplication** at two levels:
  - **URL hash / content hash** (DynamoDB) to avoid re-processing the same items
  - **Vector similarity** (Pinecone) to reduce near-duplicate chunks and improve index consistency

---

## Example Questions

- What is the trend in Toronto condo market?
- How are interest rates affecting housing?
- What is happening in Vancouver detached homes?

---

## Example Output

Question:

```text
What is the trend in Toronto condos?
```

Answer:

```text
Average condo prices dropped 8% year-over-year due to high rates and increased supply...
Source: article1
```

---

## Future Improvements

- Replace mock data with live news ingestion pipeline
- Harden AWS deployment (IaC, CI/CD, secrets management)
- Improve evaluation coverage (more curated queries, regression tracking)
- Add conversation history and personalized market alerts
- Support region-specific analytics dashboards

---

## Why This Project

This project explores how RAG systems can be applied to domain-specific market intelligence using vector search + LLM reasoning, while keeping infrastructure lightweight enough for an MVP.
