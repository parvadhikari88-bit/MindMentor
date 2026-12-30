
import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client, Client

# Load server/.env
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL or SUPABASE_KEY missing in server/.env")

# Create Supabase client
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    logger.info("Supabase client initialized successfully")
except Exception as e:
    logger.error("Supabase initialization failed: %s", e)
    raise


def get_supabase_with_token(access_token: str) -> Client:
    """Create a client authenticated with a user's access token."""
    authed_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    authed_client.postgrest.auth(access_token)
    return authed_client


def test_connection() -> bool:
    """Test database connectivity using the profiles table."""
    try:
        supabase.table("profiles").select("id").limit(1).execute()
        logger.info("Supabase connection test successful")
        return True
    except Exception as e:
        logger.error("Supabase connection test failed: %s", e)
        return False


if __name__ == "__main__":
    test_connection()
