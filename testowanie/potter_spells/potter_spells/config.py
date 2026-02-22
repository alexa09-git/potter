import os

POTTER_API_BASE_URL = os.getenv("POTTER_API_BASE_URL", "https://potterapi-fedeperin.vercel.app/en").rstrip("/")

DB_DSN = os.getenv(
    "DB_DSN",
    "host=localhost port=5432 dbname=harry_potter user=hp_user password=hp_password",
)
