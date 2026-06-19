import os

POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = int(os.getenv("POSTGRES_PORT", "5436"))
POSTGRES_DB = os.getenv("POSTGRES_DB", "wishlist")
POSTGRES_USER = os.getenv("POSTGRES_USER", "wishlist")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "wishlist_secret")
CORS_ORIGIN = os.getenv("CORS_ORIGIN", "*")

DATABASE_URL = (
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)
