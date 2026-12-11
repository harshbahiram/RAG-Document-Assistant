<div align="center">

# Knowvia

**RAG Document Assistant — chat with your PDFs and follow answers back to their source pages.**

[![License: MIT](https://img.shields.io/badge/license-MIT-4f46e5.svg)](./LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg?logo=python&logoColor=white)
![React 19](https://img.shields.io/badge/React-19-149ECA.svg?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688.svg?logo=fastapi&logoColor=white)

[Features](#features) · [How it works](#how-it-works) · [Quick start](#quick-start) · [API](#api-reference) · [License](#license)

</div>

---

Knowvia is a full-stack application for uploading PDF documents and asking questions about their contents. It retrieves relevant passages from your documents and returns answers with page citations.

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Technology](#technology)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Database prerequisites](#database-prerequisites)
- [API reference](#api-reference)
- [Project structure](#project-structure)
- [Limitations](#limitations)
- [License](#license)

## Features

- **Authentication:** sign up and sign in through Neon Auth.
- **PDF library:** upload PDFs up to 20 MB, filter the library by filename, and delete documents.
- **Document processing:** extract text, split it into overlapping chunks, and generate 384-dimensional embeddings.
- **Grounded chat:** ask questions across all processed PDFs or select one document.
- **Page citations:** answers include references to the source pages used.
- **Health checks:** inspect API and database connectivity.

## How it works

```mermaid
flowchart LR
    U[User] -->|Sign in| AUTH[Neon Auth]
    AUTH -->|Session| A[React app]
    A -->|PDF + access token| API[FastAPI]
    API -->|Store PDF| S[Neon Object Storage]
    API -->|Save document metadata| DB[(PostgreSQL + pgvector)]
    API -->|Extract, chunk, embed| P[Document processing in FastAPI]
    P -->|Save vectors| DB
    A -->|Question + access token| API
    API -->|Embed question and find passages| DB
    API -->|Context-grounded prompt| G[Google Gemini]
    G -->|Answer with citations| A
```

## Technology

| Layer | Technologies |
| --- | --- |
| Frontend | React, Vite, Tailwind CSS, Neon Auth |
| API | Python, FastAPI, SQLAlchemy |
| Authentication and file storage | Neon Auth and S3-compatible Neon Object Storage |
| Data and retrieval | PostgreSQL, pgvector |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Answer generation | Google Gemini |

## Quick start

### Prerequisites

- Python 3.10 or later (the source uses Python 3.10 type syntax)
- Node.js 20.19+ or 22.12+ and npm (Vite 8 requirement)
- A Neon project with PostgreSQL, Neon Auth, and Object Storage enabled
- A Google Gemini API key

### 1. Configure services

Create the required database tables, vector search function, and storage bucket as described in [Database prerequisites](#database-prerequisites). Configure Neon Auth and Neon Object Storage, then create the backend and frontend environment files shown under [Configuration](#configuration).

### 2. Start the backend

In PowerShell:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

On macOS or Linux, activate the virtual environment with `source venv/bin/activate`.

### 3. Start the frontend

In a second terminal, from the repository root, install the root-level Tailwind build tooling and the frontend dependencies:

```powershell
npm install
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal, normally [http://localhost:5173](http://localhost:5173). The first document-processing run downloads the embedding model and may take longer.

<details>
<summary><strong>Run checks</strong></summary>

From `frontend/`, run the available lint and production-build checks:

```powershell
npm run lint
npm run build
```

</details>

## Configuration

<details>
<summary><strong>Backend: create <code>backend/.env</code></strong></summary>

```env
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST/DATABASE?sslmode=require
NEON_AUTH_URL=https://your-neon-auth-endpoint
NEON_JWKS_URL=https://your-jwks-endpoint
NEON_JWT_ISSUER=https://your-jwt-issuer
NEON_JWT_AUDIENCE=your-jwt-audience
NEON_STORAGE_ENDPOINT=https://your-object-storage-endpoint
NEON_STORAGE_ACCESS_KEY_ID=your-access-key-id
NEON_STORAGE_SECRET_ACCESS_KEY=your-secret-access-key
NEON_STORAGE_REGION=your-storage-region
GEMINI_API_KEY=your-gemini-api-key

# Optional (these are the defaults)
GEMINI_MODEL=gemini-2.5-flash
NEON_STORAGE_BUCKET=documents
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

Set the Neon Auth URL, JWKS URL, JWT issuer, and audience to the values for your Neon Auth project. Use the S3-compatible endpoint, access-key pair, and region provided by Neon Object Storage. `DATABASE_URL`, all `NEON_AUTH_*`/`NEON_JWT_*` values, the storage endpoint and credentials, and `GEMINI_API_KEY` must be set for the API to start. `NEON_STORAGE_BUCKET`, `GEMINI_MODEL`, and `CORS_ORIGINS` are optional; the bucket and CORS values shown above are the defaults. Keep the database URL, object-storage credentials, and Gemini key on the backend.

</details>

<details>
<summary><strong>Frontend: create <code>frontend/.env.local</code></strong></summary>

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_NEON_AUTH_URL=https://your-neon-auth-endpoint
```

Use the same Neon Auth URL as `NEON_AUTH_URL` in the backend configuration. The API's default local CORS allowlist includes `http://localhost:5173` and `http://127.0.0.1:5173`; set `CORS_ORIGINS` on the backend when serving the frontend from a different origin.

</details>

## Database prerequisites

The repository does not include database migrations or SQL setup scripts. Provision the database before starting the API. It expects:

- The `documents` and `document_chunks` tables defined by the backend models. The application does not create these tables automatically.
- The pgvector extension enabled, with the `vector(384)` type available in the `public` schema.
- A `public.match_document_chunks` function accepting, in order, a `vector(384)` query embedding, a UUID user ID, an integer match count, and an optional UUID document ID. It must return at least `id`, `document_id`, `chunk_index`, and `similarity`; retrieval also uses the matching chunks' content and page numbers.
- A Neon Object Storage bucket named `documents`, or a custom bucket set through `NEON_STORAGE_BUCKET`.

## API reference

Open the interactive FastAPI documentation at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) after starting the backend.

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | API health check |
| `GET` | `/health/db` | Database connectivity check |
| `GET` | `/api/documents/` | List the signed-in user's documents |
| `POST` | `/api/documents/upload` | Upload a PDF |
| `POST` | `/api/documents/{document_id}/extract` | Extract text from a PDF |
| `POST` | `/api/documents/{document_id}/process` | Extract, chunk, and embed a PDF |
| `DELETE` | `/api/documents/{document_id}` | Delete a PDF and its document record |
| `POST` | `/api/chat/ask` | Ask a question about uploaded documents |

Document and chat endpoints require a Neon Auth access token in the `Authorization: Bearer <token>` header. The API validates the token using the configured JWKS URL, issuer, and audience.

## Project structure

```text
backend/
  app/
    api/          # Document and chat routes
    core/         # Configuration, Neon storage client, and JWT authentication
    db/           # SQLAlchemy database and models
    schemas/      # API request and response schemas
    services/     # PDF, storage, embedding, retrieval, and RAG logic
  requirements.txt
frontend/
  src/
    components/   # Layout and route guards
    context/      # Authentication state
    pages/        # Login, registration, dashboard, and chat
    services/     # Authentication and API requests
    lib/          # Neon Auth client
```

## Limitations

- Scanned or image-only PDFs are not OCR-processed and may have no extractable text.
- Password-protected PDFs are not supported.
- PDF uploads are limited to 20 MB.

## License

This project is distributed under the [MIT License](./LICENSE).
