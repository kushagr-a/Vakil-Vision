from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file


MONGODB_URI = os.getenv("MONGODB_URI")

ALLOWED_EXTENSIONS = [".pdf", ".txt"]  # Allowed file extensions for contract uploads

MAX_FILE_SIZE_MB = 10  # Maximum file size in MB for contract uploads

UPLOAD_FOLDER = "uploaded_contracts"  # Folder to store uploaded contracts