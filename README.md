# Security Basics API

A FastAPI application demonstrating API security hardening with explicit **CORS middleware**, per-IP **rate limiting (`429 Too Many Requests`)**, **input sanitization** (`@field_validator` stripping HTML tags and whitespace), and documented **SQL injection prevention**.

## Project Structure

```text
Security_Basics_API/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app, rate-limit middleware, CORS config, router mount
│   └── routers/
│       ├── __init__.py
│       └── items.py     # Sanitized schemas, SQLi prevention notes, and /items endpoints
├── .gitignore           # Ignores __pycache__, .pyc files, virtual environments, and .env
└── README.md            # Project documentation

Setup and Installation
Clone the repository:
git clone [https://github.com/mmsidi-us/Security_Basics_API.git](https://github.com/mmsidi-us/Security_Basics_API.git)
cd Security_Basics_API

Create and activate a virtual environment:
python -m venv .venv
# Windows (Command Prompt)
.venv\Scripts\activate.bat
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS / WSL
source .venv/bin/activate

Install dependencies:
pip install fastapi uvicorn pydantic

Running the Application
Start the development server with Uvicorn from the repository root:
uvicorn app.main:app --reload
