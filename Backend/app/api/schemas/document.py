from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DocumentResponse(BaseModel):
    id: int
    filename: str
    uploaded_by: str | None
    department: str | None
    document_type: str
    created_at: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)