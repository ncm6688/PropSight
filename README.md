# 🏠 PropSight - Real Estate Market Intelligence System

**RAG, Serverless, AWS Lambda, Pinecone, FastAPI**

PropSight is a Retrieval-Augmented Generation (RAG) real estate market assistant that answers housing market questions using a custom knowledge base of property news and market reports.

Users can ask natural language questions (e.g. *What is the trend in Toronto condos?*), and PropSight retrieves relevant context from a vector database before generating grounded answers with source attribution.

## Repository Scope (What’s included here)

PropSight is built and deployed as an **AWS serverless system** that **automatically ingests** real estate market content from a set of fixed sources on a schedule (EventBridge → Lambda), deduplicates it, and serves grounded Q&A via a retrieval API.

This GitHub repository publishes a **local runnable version** (Streamlit + local ingestion + evaluation) so the core RAG flow can be reproduced end-to-end **without AWS credentials**. Some cloud-specific deployment wiring and certain ingestion connectors are intentionally omitted or disabled in this public version.

![unknown](assets/unknown.png)

![know](assets/know.png)


---

## Key Outcomes

- **Source-grounded Q&A** with curated evaluation showing **90%+ faithfulness (RAGAS)**.
- **Serverless architecture** on AWS with separated ingestion vs. retrieval paths for scalable operation.
- **Two-layer deduplication** (URL-hash + vector similarity) to reduce redundant indexing and keep the knowledge base consistent.
- **FastAPI on AWS Lambda Function URLs** and **S3 hosting** for low-ops serving without persistent server costs.
- **CloudWatch monitoring** (dashboards + alarms) to shorten detection time for failures and regressions.

---

## Features

- RAG-based question answering over a domain-specific knowledge base
- Document ingestion pipeline with chunking and embeddings (local reproducible version)
- Vector search using Chroma (local) / Pinecone (cloud)
- LLM-powered answer generation 
- Source citation for retrieved evidence

---

## Architecture

### Local (Public repo: reproducible MVP)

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

### AWS Serverless (Production)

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

## Mock Data vs. Automated Ingestion

This repo includes `mock_data.py` as a **public, reproducible input format** for local runs. In the deployed serverless system, data is **automatically ingested from fixed sources on a schedule** and refreshed continuously.

- Regardless of where data comes from (mock or live), PropSight applies **two-layer deduplication**:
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

- Improve evaluation coverage (more curated queries, regression tracking)
- Expand region-specific analytics dashboards and alerting rules
- Harden infrastructure automation (IaC, CI/CD, secrets management) where needed

---
