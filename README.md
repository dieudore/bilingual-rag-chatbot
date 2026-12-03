# Bilingual Context-Aware AI Chatbot (RAG + MySQL)

An interactive, bilingual (English & French) conversational AI assistant capable of answering domain-specific questions accurately using custom uploaded documents (PDFs and text files), while persisting session histories and interaction metrics in MySQL.

## Overview

This project combines Retrieval-Augmented Generation (RAG) with relational database logging to provide grounded, context-aware answers across multi-page documents in both French and English. Built with a clean Streamlit interface, it reduces information retrieval time while capturing structured analytics on chatbot usage and user feedback.

## Key Features

- **Bilingual Support (EN/FR):** Understands and responds naturally in both English and French based on user queries and uploaded documents.
- **Custom Document Ingestion:** Supports uploading and indexing custom PDF and plain-text files using recursive character text splitting and vector embeddings.
- **Persistent Session & Analytics Logging:** Stores conversation histories, user metadata, and feedback metrics in a MySQL relational database for structured SQL querying and performance tracking.
- **Interactive Web Interface:** Clean, user-friendly chat UI built with Streamlit for seamless document uploads and real-time Q&A.

## Tech Stack

- **Language:** Python
- **LLM & Orchestration:** LangChain, OpenAI API
- **Vector Database:** ChromaDB
- **Relational Database:** MySQL
- **Frontend UI:** Streamlit

## Architecture

1. **Document Ingestion Pipeline:** Uploaded documents (`.pdf`, `.txt`) are parsed, split into semantic chunks via recursive character text splitting, embedded, and stored in **ChromaDB**.
2. **Retrieval & Generation:** User queries trigger similarity searches in ChromaDB to retrieve relevant context chunks, which are passed alongside conversation history to the **OpenAI LLM** via **LangChain**.
3. **Database Logging:** Each interaction, session ID, timestamp, and feedback score is written to **MySQL** for session persistence and downstream analytics.

## Project Structure

```text
bilingual-rag-chatbot/
├── app.py              # Streamlit frontend UI and user session orchestration
├── rag_engine.py       # Document chunking, ChromaDB vector indexing, and LangChain RAG pipeline
├── db_manager.py       # MySQL connection handling, schema management, and interaction logging
├── schema.sql          # MySQL database schema definition
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation

## Getting Started

### Prerequisites

- Python 3.9+
- MySQL Server
- OpenAI API Key

### Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/dieudore/bilingual-rag-chatbot.git](https://github.com/dieudore/bilingual-rag-chatbot.git)
   cd bilingual-rag-chatbot
2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
4. **Configure environment variables:**
   ```bash
   OPENAI_API_KEY=your_openai_api_key
   MYSQL_HOST=localhost
   MYSQL_USER=your_mysql_user
   MYSQL_PASSWORD=your_mysql_password
   MYSQL_DATABASE=rag_chatbot_db
5. **Configure environment variables:**
   ```bash
   streamlit run app.py

Author
AKOA Dominique Dieudonné

Junior AI Engineer & Telecommunications Engineer (B.Sc.)
