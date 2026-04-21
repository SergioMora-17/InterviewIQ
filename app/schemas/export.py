from pydantic import BaseModel


class ExportSummary(BaseModel):
    filename: str
    rows: int
