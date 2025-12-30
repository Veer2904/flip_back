from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.database import get_connection
from app.auth.dependency import get_current_user

router = APIRouter(prefix="/cart", tags=["Cart"])


class AddToCartSchema(BaseModel):
    product_id: int
    quantity: int = 1


@router.post("/add")
def add_to_cart(
    data: AddToCartSchema,
    user=Depends(get_current_user)
):
    conn = get_connection()
    cursor = conn.cursor()

    # Check if product exists
    cursor.execute(
        "SELECT ProductID FROM Products WHERE ProductID = ?",
        data.product_id
    )
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found")

    # Check if product already in cart
    cursor.execute(
        "SELECT Quantity FROM Cart WHERE UserID = ? AND ProductID = ?",
        user,
        data.product_id
    )
    row = cursor.fetchone()

    if row:
        cursor.execute(
            """
            UPDATE Cart
            SET Quantity = Quantity + ?
            WHERE UserID = ? AND ProductID = ?
            """,
            data.quantity,
            user,
            data.product_id
        )
    else:
        cursor.execute(
            """
            INSERT INTO Cart (UserID, ProductID, Quantity)
            VALUES (?, ?, ?)
            """,
            user,
            data.product_id,
            data.quantity
        )

    conn.commit()
    conn.close()

    return {"message": "Product added to cart"}
class CartItem(BaseModel):
    product_id: int
    image:str
    title: str
    price: float
    quantity: int
    total: float

@router.get("/show", response_model=list[CartItem])
def show_cart(user = Depends(get_current_user)):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get cart items with product details
    cursor.execute("""
        SELECT 
            c.ProductID as product_id,
            p.ImageUrl as image,
            p.Title as title,
            p.Price as price,
            c.Quantity as quantity,
            (p.Price * c.Quantity) as total
        FROM Cart c
        JOIN Products p ON c.ProductID = p.ProductID
        WHERE c.UserID = ?
    """, user)
    
    # Convert SQL rows to dictionaries using column names
    columns = [column[0] for column in cursor.description]
    cart_items = [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    conn.close()
    return cart_items

@router.delete("/remove/{product_id}")
def remove_from_cart(
    product_id: int,
    user = Depends(get_current_user)
):
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check if product exists in cart
    cursor.execute(
        "SELECT Quantity FROM Cart WHERE UserID = ? AND ProductID = ?",
        (user, product_id)
    )
    row = cursor.fetchone()
    
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Product not found in cart")
    
    # Remove the product from cart
    cursor.execute(
        "DELETE FROM Cart WHERE UserID = ? AND ProductID = ?",
        (user, product_id)
    )
    
    conn.commit()
    conn.close()
    
    return {"message": "Product removed from cart"}
