from fastapi import APIRouter, HTTPException, UploadFile, File
import os
from config import ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB, UPLOAD_FOLDER
import uuid
from service.document_parser import extract_text
from models import Contract
from database import contracts_collection
import traceback

contracts_router = APIRouter(
    prefix="/contracts",
    tags=["Contracts"],
)



@contracts_router.post("/upload")
async def upload_contract(file: UploadFile = File(...)):
    try:
        ext = os.path.splitext(file.filename)[1].lower()

        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid file type. Only {ALLOWED_EXTENSIONS} are allowed."
            )

        content = await file.read()

        size = len(content) / (1024 * 1024)

        if size > MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds {MAX_FILE_SIZE_MB} MB."
            )

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        unique_name = f"{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(UPLOAD_FOLDER, unique_name)

        with open(file_path, "wb") as f:
            f.write(content)

        # Extract text
        parsed_text = extract_text(file_path)

        # Create contract object
        contract_data = Contract(
            filename=unique_name,
            original_filename=file.filename,
            text_content=parsed_text["text"],
            page_count=int(parsed_text["page_count"]),
            word_count=int(parsed_text["word_count"])
        )

        # Convert Pydantic model into dictionary
        doc = contract_data.model_dump(exclude={"id"})

        # IMPORTANT: No await because MongoClient is synchronous
        result = contracts_collection.insert_one(doc)

        print("Inserted ID:", result.inserted_id)

        check_inserted_data()

        contract_id = str(result.inserted_id)

        contract_data.id = contract_id

        return {
            "message": "Contract uploaded successfully.",
            "contract": contract_data.model_dump(),
            "contract_id": contract_id
        }

    except HTTPException:
        raise

    except Exception as e:
        

        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
