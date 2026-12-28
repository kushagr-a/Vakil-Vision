from fastapi import APIRouter, HTTPException, UploadFile, File
import os
from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB, UPLOAD_FOLDER
import uuid
from service.document_parser import extract_text
from models import Contract
from database import contracts_collection

contracts_router = APIRouter(
    prefix="/contracts",
    tags=["Contracts"],
)


@contracts_router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):
    try:
        """
        Endpoint to upload a contract (PDF or TXT) for analysis.
        """
        # Logic to handle contract upload goes here
        ext = os.path.splitext(file.filename)[1].lower() # Get the file extension and convert it to lowercase
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type. Only {ALLOWED_EXTENSIONS} are allowed."
            )

        content = await file.read()

        size = len(content) / (1024 * 1024)  # Size in MB
        if size > MAX_FILE_SIZE_MB:  # Limit file size to MAX_FILE_SIZE_MB MB
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds the maximum allowed size of {MAX_FILE_SIZE_MB} MB."
            )

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Ensure the directory exists

        unique_name = f"{uuid.uuid4().hex}{ext}"  # Generate a unique filename

        file_path = os.path.join(UPLOAD_FOLDER, unique_name)

        with open(file_path, "wb") as f:
            f.write(content)

        # Extract text from the uploaded file
        parsed_text = extract_text(file_path)

        # create a contract data
        contract_data = Contract(
            filename=file.filename,
            original_filename=file.filename,
            text_content=parsed_text,
            page_count=int(parsed_text["page_count"]) if isinstance(parsed_text, dict) else len(parsed_text.splitlines()),
            word_count=int(parsed_text["word_count"]) if isinstance(parsed_text, dict) else len(parsed_text.split()),
        )

        doc = contract_data.model_dump()  # Ensure the model is properly initialized

        result = await contracts_collection.insert_one(doc)  # Insert the contract data into the database
        contract_id = str(result.inserted_id)  # Get the inserted document's ID


        return {
            "message": "Contract uploaded successfully.",
            "contract": contract_data.model_dump(),
            "contract_id": contract_id,
        }

    except Exception as e:
        print(f"Error uploading contract: {e}")

        raise HTTPException(
            status_code=500, 
            detail="Error uploading contract."
            )