from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class Contract(BaseModel):
    id: Optional[str] = None
    filename: str
    original_filename: str
    upload_date: str
    text_content: str
    page_count: int
    word_count: int
    status: str = "uploaded"  # uploaded, analyzing, analyzed, error


def model_post_init(self, __context):
    if not self.upload_date:
        self.upload_date = datetime.now().isoformat()