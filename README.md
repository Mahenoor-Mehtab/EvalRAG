<div align="center">
<br />

# 🤖 EvalRAG

### 🔍 AI-Powered Document Q&A — With Built-In Answer Evaluation

**Upload a PDF. Ask a question. Get an answer — with a trust score.**

<br />

[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react)](https://react.dev/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorDB-FF6B35?style=for-the-badge)](https://www.trychroma.com/)
[![Supabase](https://img.shields.io/badge/Supabase-Database-3ECF8E?style=for-the-badge&logo=supabase)](https://supabase.com/)
[![Groq](https://img.shields.io/badge/Groq-LLM-F55036?style=for-the-badge)](https://groq.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](./LICENSE)

<br />

[🚀 Live Demo](#) · [🐛 Report Bug](#) · [💡 Request Feature](#)

<br />
</div>

---

## 🤔 What is EvalRAG?

**EvalRAG** is a full-stack AI application that lets you upload PDF documents, ask questions about them, and get answers — but with a twist. Every answer is automatically **evaluated and scored** for faithfulness, relevance, and hallucination detection.

Most RAG systems just return answers without checking if they are correct. EvalRAG adds an **evaluation layer** on top of every response so you always know how much to trust the answer.

> *"Don't just get answers. Know if they're right."*

---

## ✨ Features

### 🔴 Core Features

| Feature | Description |
|---|---|
| **PDF Upload** | Upload any PDF — text is extracted, chunked, and stored in ChromaDB |
| **Document Q&A** | Ask questions about your PDF — Groq LLM generates the answer |
| **Faithfulness Score** | Is the answer actually grounded in the document? |
| **Relevancy Score** | Does the answer actually address the question? |
| **Hallucination Check** | Did the AI make something up? |
| **Overall Score (0–100)** | Single trust score for every answer |
| **PDF Isolation** | Each PDF has its own ChromaDB collection — answers never mix |

### 🟡 UI & UX Features

| Feature | Description |
|---|---|
| **Score Badge** | Green / Yellow / Red badge on every answer |
| **Eval Tags** | Faithful ✅ · Relevant ✅ · Hallucination ❌ tags below each answer |
| **Document Cards** | All uploaded PDFs shown as cards with avg score |
| **Results History** | Full Q&A history with filters — Good / Average / Poor |
| **CSV Export** | Export all Q&A results for any document |
| **Score Charts** | Bar chart showing score per question per document |
| **Auth via Clerk** | Google / GitHub / Email login — no custom auth needed |
| **Responsive Design** | Works on mobile and desktop |

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|---|---|
| **Python + FastAPI** | REST API framework |
| **LangChain** | RAG pipeline orchestration |
| **ChromaDB** | Local vector database — stores embeddings |
| **Groq API** | Free LLM — Llama 3.1 for answer generation |
| **HuggingFace Embeddings** | Free embeddings — no OpenAI needed |
| **Custom Evaluator** | Faithfulness, relevancy, hallucination scoring |
| **Supabase** | Hosted Postgres — users, documents, Q&A history |
| **PyPDF2** | PDF text extraction |

### Frontend
| Technology | Purpose |
|---|---|
| **React** | UI framework |
| **Tailwind CSS** | Styling |
| **Recharts** | Score charts and visualizations |
| **Clerk** | Authentication — Google, GitHub, Email |
| **Axios** | API calls to FastAPI backend |
| **React Router** | Page navigation |

---

## 📁 Project Structure

```
EvalRAG/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── documents.py      → Upload, list, delete PDF routes
│   │   │   │   ├── questions.py      → Ask question, export routes
│   │   │   │   └── results.py        → Q&A history routes
│   │   │   └── dependencies.py       → Shared dependencies
│   │   ├── config/
│   │   │   ├── settings.py           → Env variables
│   │   │   └── database.py           → Supabase connection
│   │   ├── models/
│   │   │   ├── request.py            → Request schemas
│   │   │   └── response.py           → Response schemas
│   │   ├── services/
│   │   │   ├── rag_service.py        → RAG pipeline logic
│   │   │   ├── eval_service.py       → Evaluation + scoring
│   │   │   └── doc_service.py        → Document operations
│   │   ├── utils/
│   │   │   ├── pdf_parser.py         → PDF text extraction
│   │   │   ├── chunker.py            → Text chunking
│   │   │   └── scorer.py             → Score calculation
│   │   └── main.py                   → FastAPI entry point
│   ├── chromadb/                     → Local vector DB data
│   ├── .env
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Login.jsx             → Clerk auth page
│   │   │   ├── Dashboard.jsx         → Stats + document cards
│   │   │   ├── Upload.jsx            → PDF upload + chat
│   │   │   ├── Results.jsx           → Full Q&A history
│   │   │   └── DocDetail.jsx         → Single document detail
│   │   ├── components/
│   │   │   ├── Navbar.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   ├── ScoreCard.jsx
│   │   │   ├── FileUpload.jsx
│   │   │   ├── ChatBox.jsx
│   │   │   ├── ResultTable.jsx
│   │   │   └── Charts.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── tailwind.config.js
│
└── README.md
```

---

## 🗄️ Database Schema

```sql
-- Users
id              UUID primary key
clerk_user_id   TEXT
email           TEXT
created_at      TIMESTAMP

-- Documents
id              UUID primary key
user_id         UUID → users
filename        TEXT
pages           INTEGER
upload_date     TIMESTAMP
status          TEXT  -- processing | ready | failed

-- Questions
id                  UUID primary key
user_id             UUID → users
document_id         UUID → documents
question            TEXT
answer              TEXT
faithfulness_score  FLOAT
relevancy_score     FLOAT
hallucination       BOOLEAN
overall_score       FLOAT
created_at          TIMESTAMP
```

---

## 🔄 User Flow

```
1. Login via Clerk (Google / GitHub / Email)
        ↓
2. Dashboard → See all uploaded PDFs as cards
        ↓
3. Upload Page → Drag & drop PDF → Upload
        ↓
4. Chat becomes active → Ask a question
        ↓
5. Groq LLM generates answer
        ↓
6. Evaluator scores the answer (Faithfulness, Relevancy, Hallucination)
        ↓
7. Answer shown with Score Badge + Eval Tags
        ↓
8. Results Page → Full history with Good / Average / Poor filter
        ↓
9. Doc Detail Page → Per document scores + bar chart + export CSV
```

---

## 📊 Score System

| Score | Label | Color | Meaning |
|---|---|---|---|
| 80–100% | Good | 🟢 Green | Faithful and relevant answer |
| 60–79% | Average | 🟡 Yellow | Partially faithful or relevant |
| 0–59% | Poor | 🔴 Red | Hallucination detected or irrelevant |

---

## 📡 API Routes

| Method | Route | Description |
|---|---|---|
| `POST` | `/documents/upload` | Upload PDF, process and store |
| `GET` | `/documents` | Get all documents for user |
| `GET` | `/documents/{id}` | Single document + Q&A history |
| `DELETE` | `/documents/{id}` | Delete document |
| `POST` | `/questions/ask` | Ask question, get answer + scores |
| `GET` | `/results` | Full Q&A history for user |
| `GET` | `/results/export/{id}` | Export Q&A as CSV |

---

## 🚀 Getting Started

### Prerequisites

- [Python 3.10+](https://www.python.org/)
- [Node.js 18+](https://nodejs.org/)
- [Groq Account](https://groq.com/) — free API key
- [Supabase Account](https://supabase.com/) — free hosted Postgres
- [Clerk Account](https://clerk.com/) — free auth

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/evalrag.git
cd evalrag
```

### 2. Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

Create `.env`:

```env
GROQ_API_KEY=your_groq_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
CLERK_SECRET_KEY=your_clerk_secret_key
CHROMA_DB_PATH=./chromadb
```

```bash
uvicorn app.main:app --reload
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

Create `.env`:

```env
VITE_CLERK_PUBLISHABLE_KEY=your_clerk_publishable_key
VITE_API_URL=http://localhost:8000
```

```bash
npm run dev
```

---

## 🌐 Deployment

| Service | Platform | Cost |
|---|---|---|
| Frontend | Vercel | Free |
| Backend | Railway / Render | Free |
| Database | Supabase | Free |
| Auth | Clerk | Free |
| LLM | Groq | Free |

---

## 🤖 AI Usage

This project was built with assistance from Claude (Anthropic) for planning architecture, discussing component structure, and generating boilerplate. All logic, evaluation pipeline, API routes, and final implementation were reviewed, understood, and written by the developer. Every line of code can be explained and modified independently.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">

**Built with ❤️**

*If this project helped you, drop a ⭐ on GitHub!*

</div>