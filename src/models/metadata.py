from pydantic import BaseModel, Field
from typing import List, Optional

class ColumnMetadata(BaseModel):
    name: str = Field(..., description="Name of the column")
    type: str = Field(..., description="Data type (e.g., STRING, INT, TIMESTAMP)")
    comment: Optional[str] = Field(None, description="Column description in Unity Catalog")

class TableMetadataResponse(BaseModel):
    catalog: str
    schema_name: str
    table_name: str
    columns: List[ColumnMetadata]
    comment: Optional[str] = None