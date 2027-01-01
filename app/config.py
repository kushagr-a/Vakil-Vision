from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file


MONGODB_URI = os.getenv("MONGODB_URI")

ALLOWED_EXTENSIONS = [".pdf", ".txt"]  # Allowed file extensions for contract uploads

MAX_FILE_SIZE_MB = 10  # Maximum file size in MB for contract uploads

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploaded_contracts")

GEMINI_API_KEY = os.getenv("GOOGLE_AI_API_KEY")  # Load Gemini API key from environment variable