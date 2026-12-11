import os

from dotenv import load_dotenv

load_dotenv()

# Database
DATABASE_URL = os.getenv("DATABASE_URL")

# Neon Authentication
NEON_AUTH_URL = os.getenv("NEON_AUTH_URL")
NEON_JWKS_URL = os.getenv("NEON_JWKS_URL")
NEON_JWT_ISSUER = os.getenv("NEON_JWT_ISSUER")
NEON_JWT_AUDIENCE = os.getenv("NEON_JWT_AUDIENCE")

# Neon Object Storage
NEON_STORAGE_ENDPOINT = os.getenv("NEON_STORAGE_ENDPOINT")
NEON_STORAGE_ACCESS_KEY_ID = os.getenv("NEON_STORAGE_ACCESS_KEY_ID")
NEON_STORAGE_SECRET_ACCESS_KEY = os.getenv("NEON_STORAGE_SECRET_ACCESS_KEY")
NEON_STORAGE_REGION = os.getenv("NEON_STORAGE_REGION")
NEON_STORAGE_BUCKET = os.getenv("NEON_STORAGE_BUCKET", "documents")

# Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# CORS
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

# Required environment variables
required_variables = {
    "DATABASE_URL": DATABASE_URL,
    "NEON_AUTH_URL": NEON_AUTH_URL,
    "NEON_JWKS_URL": NEON_JWKS_URL,
    "NEON_JWT_ISSUER": NEON_JWT_ISSUER,
    "NEON_JWT_AUDIENCE": NEON_JWT_AUDIENCE,
    "NEON_STORAGE_ENDPOINT": NEON_STORAGE_ENDPOINT,
    "NEON_STORAGE_ACCESS_KEY_ID": NEON_STORAGE_ACCESS_KEY_ID,
    "NEON_STORAGE_SECRET_ACCESS_KEY": NEON_STORAGE_SECRET_ACCESS_KEY,
    "NEON_STORAGE_REGION": NEON_STORAGE_REGION,
    "NEON_STORAGE_BUCKET": NEON_STORAGE_BUCKET,
    "GEMINI_API_KEY": GEMINI_API_KEY,
}

missing = [
    name
    for name, value in required_variables.items()
    if not value
]

if missing:
    raise RuntimeError(
        f"Missing environment variables: {', '.join(missing)}"
    )

# Validate HTTPS endpoints
https_endpoints = {
    "NEON_AUTH_URL": NEON_AUTH_URL,
    "NEON_JWKS_URL": NEON_JWKS_URL,
    "NEON_JWT_ISSUER": NEON_JWT_ISSUER,
    "NEON_STORAGE_ENDPOINT": NEON_STORAGE_ENDPOINT,
}

for name, url in https_endpoints.items():
    if not url.startswith("https://"):
        raise RuntimeError(f"{name} must use HTTPS.")