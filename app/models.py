from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

import uuid

class Contract(BaseModel):
    id: Optional[str] = None

    contract_id: str = Field(
        default_factory=lambda: str(uuid.uuid4())
    )

    filename: str
    original_filename: str
    upload_date: str = Field(
        default_factory=lambda: datetime.now().isoformat()
    )
    text_content: str
    page_count: int
    word_count: int
    status: str = "uploaded"

# class Contract(BaseModel):
#     id: Optional[str] = None
#     filename: str
#     original_filename: str
#     upload_date: str = Field(default_factory=lambda: datetime.now().isoformat())
#     text_content: str
#     page_count: int
#     word_count: int
#     status: str = "uploaded"  # uploaded, analyzing, analyzed, error



# def model_post_init(self, __context):
#     if not self.upload_date:
#         self.upload_date = datetime.now().isoformat()