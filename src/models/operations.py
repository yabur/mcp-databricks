
from pydantic import BaseModel, Field
from typing import Optional

class AlterColumnRequest(BaseModel):
    catalog: str = Field(..., description="Target Unity Catalog name")
    schema_name: str = Field(..., description="Target schema/database name")
    table_name: str = Field(..., description="Target table name")
    column_name: str = Field(..., description="The name of the column to modify")
    action: str = Field(..., description="Action to perform: 'ADD', 'DROP', or 'RENAME'")
    new_type: Optional[str] = Field(None, description="Required if adding or changing type")
    new_name: Optional[str] = Field(None, description="Required if renaming the column")