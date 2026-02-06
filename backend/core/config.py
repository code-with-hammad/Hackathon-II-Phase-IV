import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """
    Configuration class to manage environment variables
    """
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://neondb_owner:npg_gLmc08oIVnfb@ep-withered-rice-a76zh84t-pooler.ap-southeast-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    )

    BETTER_AUTH_SECRET = os.getenv(
        "BETTER_AUTH_SECRET",
        "Kf9TRhkuFA1rOsM67u5fH8Wuy0LypejY"
    )

    BETTER_AUTH_URL = os.getenv(
        "BETTER_AUTH_URL",
        "http://localhost:3000"
    )

    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Create an instance of the config
config = Config()