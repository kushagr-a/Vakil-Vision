from bson import ObjectId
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

        print(f"Error uploading contract: {e}")

        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@contracts_router.get("/listAllContracts")
async def list_all_contracts():
    """
    List all contracts in the database.
    """

    try:
        contracts = []
        for doc in contracts_collection.find({}, {"text_content": 0}):  # Exclude text_content for listing
            doc["text_content"] = ""
            contract = Contract(**doc)
            contract.id = str(doc["_id"])
            contracts.append(contract.model_dump(exclude={"text_content"}))

        return {"contracts": contracts}
    except Exception as e:

        print(f"Error listing contracts: {e}")

        traceback.print_exc() # Print the full traceback for debugging
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )



# Get a contract by its ID using query
@contracts_router.get("/GetContractById")
async def get_contract_by_id(contract_id: str):
    """
    Get a contract by its MongoDB ObjectId (e.g., 6b365f40e7227db8bc55e310).
    """
    try:
        # 1. Check if the string is a valid 24-character MongoDB ObjectId
        if not ObjectId.is_valid(contract_id):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid MongoDB ObjectId format: {contract_id}"
            )

        # 2. Pass contract_id directly to ObjectId() without keyword arguments
        doc = contracts_collection.find_one({"_id": ObjectId(contract_id)})

        if not doc:
            raise HTTPException(
                status_code=404,
                detail=f"Contract with ID {contract_id} not found."
            )

        # 3. Convert _id to a string so FastAPI can serialize the response to JSON
        doc["id"] = str(doc.pop("_id"))
        return doc
    except Exception as e:
        print(f"Error getting contract by ID: {e}")
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )