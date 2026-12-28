from pymongo import MongoClient
from config import MONGODB_URI

client = MongoClient(MONGODB_URI)

db = client["vakeel_contracts_db"]  # Use your desired database name

# Collections
contracts_collection = db["contracts"]
analysis_results_collection = db["analysis_results"]

def init_db():
    client.admin.command("ping")
    print("Successfully connected to the MongoDB database.")

    # Create indexes for collections if needed
    contracts_collection.create_index("contract_id", unique=True)
    analysis_results_collection.create_index("contract_id", unique=True)