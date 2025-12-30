from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ProductCreate(BaseModel):
    Title: str
    Description: Optional[str] = None
    Price: float
    DiscountPrice: Optional[float] = None
    Stock: int
    CategoryID: int
    Brand: Optional[str] = None
    ImageUrl: str
    Rating: Optional[float] = None
    ReviewsCount: Optional[int] = None
    IsActive: Optional[bool] = True
