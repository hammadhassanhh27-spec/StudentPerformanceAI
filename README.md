# Student Performance AI

An AI-powered academic performance management system
that analyzes student marks and attendance and generates
personalized academic recommendations using AI agents.

## Features

- Secure teacher login
- Section-wise student management
- Separate access for Sections A, B and C
- Excel and CSV data import
- Student performance dashboard
- Marks and attendance visualization
- AI-generated performance analysis
- Personalized study recommendations
- Downloadable student reports

## Technologies Used

- Python 3.11
- Streamlit
- SQLite
- CrewAI
- Model Context Protocol (MCP)
- Retrieval-Augmented Generation (RAG)
- ChromaDB
- Ollama (Qwen 2.5 3B)
- Pandas

## AI Agents

1. Performance Analysis Agent
2. Recommendation Agent
3. Report Generation Agent

## Installation

Create a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Initialize the database:

```powershell
python -m database.setup_db
```

Create teacher accounts and set passwords:

```powershell
python -m database.teacher_auth
```

Build the RAG knowledge base:

```powershell
python -m rag.build_index
```

Install Ollama and download the required AI model:

```powershell
ollama pull qwen2.5:3b
```

Make sure Ollama is running before generating AI reports.

## Run the Application

```powershell
python -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Teacher Accounts

| Username | Assigned Section |
|----------|------------------|
| teacher_a | Section A |
| teacher_b | Section B |
| teacher_c | Section C |

Passwords are configured during account creation.

## Excel File Format

The Excel file must contain the following columns:

- student_id
- name
- semester
- subject
- marks
- attendance

Each teacher can access and manage records belonging
to their assigned section only.

Student IDs must be unique across all sections.
Marks and attendance must be between 0 and 100.

The database is initialized without sample students.
Teachers can import students through the upload page.

## Purpose

This project demonstrates the integration of Multi-Agent
Systems, MCP, RAG and local Large Language Models for
academic performance management.