from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime, timezone

from sqlalchemy import DateTime

class Expense(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    supplier_name: str
    category: str
    amount: float
    tax_id: str
    created_by: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )

class ExpenseCreate(SQLModel):
    supplier_name: str
    category: str
    amount: float
    tax_id: str