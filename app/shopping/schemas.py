from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ShoppingItem(BaseModel):
    key: str
    item: str
    unit: Optional[str] = None
    amount: Optional[str] = None
    checked: bool = False


class ShoppingList(BaseModel):
    year: int
    week: int
    items: List[ShoppingItem] = Field(default_factory=list)
    purchased: bool = False
    generated_at: datetime

    model_config = ConfigDict(extra="ignore")
