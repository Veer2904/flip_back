from fastapi import APIRouter, HTTPException, Query, UploadFile, File, Form
from fastapi import status
from app.database import get_connection
from datetime import datetime
import os
import uuid
from app.products.schema import ProductCreate

router = APIRouter(
    prefix="/auth/products",
    tags=["Products"]
)


@router.get("")
def get_products(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None)
):
    """
    Get all active products
    Optional filters:
      - category (CategoryName)
      - search (Title or Brand)

    Examples:
      /auth/products
      /auth/products?category=Mobiles
      /auth/products?search=iphone
      /auth/products?category=Mobiles&search=samsung
    """

    try:
        conn = get_connection()
        cursor = conn.cursor()

        query = """
            SELECT
                p.ProductID,
                p.Title,
                p.Description,
                p.Price,
                p.DiscountPrice,
                p.Stock,
                p.Brand,
                p.ImageUrl,
                p.Rating,
                p.ReviewsCount,
                c.CategoryName
            FROM Products p
            INNER JOIN Categories c
                ON p.CategoryID = c.CategoryID
            WHERE p.IsActive = 1
        """

        params = []

        if category:
            query += " AND c.CategoryName = ?"
            params.append(category)

        if search:
            query += " AND (p.Title LIKE ? OR p.Brand LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%"])

        query += " ORDER BY p.CreatedAt DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()

        products = []
        for row in rows:
            products.append({
                "ProductID": row.ProductID,
                "Title": row.Title,
                "Description": row.Description,
                "Price": float(row.Price),
                "DiscountPrice": float(row.DiscountPrice) if row.DiscountPrice else None,
                "Stock": row.Stock,
                "Brand": row.Brand,
                "ImageUrl": row.ImageUrl,
                "Rating": float(row.Rating) if row.Rating else 0,
                "ReviewsCount": row.ReviewsCount or 0,
                "Category": row.CategoryName
            })

        conn.close()
        return products

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch products: {str(e)}"
        )

@router.post("/add", status_code=status.HTTP_201_CREATED)
def add_product(
    Title: str = Form(...),
    Description: str = Form(""),
    Price: float = Form(...),
    DiscountPrice: float | None = Form(None),
    Stock: int = Form(...),
    CategoryID: int = Form(...),
    Brand: str | None = Form(None),
    Rating: float | None = Form(None),
    ReviewsCount: int | None = Form(None),
    IsActive: bool = Form(True),
    image: UploadFile = File(...)
):
    try:
        # 1️⃣ Save image to disk
        os.makedirs("app/static/products", exist_ok=True)

        filename = f"{uuid.uuid4()}_{image.filename}"
        file_path = f"app/static/products/{filename}"

        with open(file_path, "wb") as f:
            f.write(image.file.read())

        # 2️⃣ Create Image URL
        image_url = f"http://127.0.0.1:8000/static/products/{filename}"

        # 3️⃣ Save product to DB
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO Products
            (Title, Description, Price, DiscountPrice, Stock, CategoryID,
             Brand, ImageUrl, Rating, ReviewsCount, IsActive, CreatedAt)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            Title,
            Description,
            Price,
            DiscountPrice,
            Stock,
            CategoryID,
            Brand,
            image_url,
            Rating,
            ReviewsCount,
            IsActive,
            datetime.utcnow()
        )

        conn.commit()
        conn.close()

        return {
            "message": "Product added successfully",
            "ImageUrl": image_url
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add product: {str(e)}"
        )