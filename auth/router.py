from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from app.database import get_connection
from app.auth.schema import Registerschema
from app.utils.security import hash_password, verify_password
from app.utils.jwt import create_access_token


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register(user: Registerschema):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT Userid FROM Users WHERE Email = ?",
        user.Email
    )

    if cursor.fetchone():
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    hashed = hash_password(user.Password)

    cursor.execute(
        """
        INSERT INTO Users (FullName, Email, MobileNumber, PasswordHash,roll)
        VALUES (?, ?, ?, ?,?)
        """,
        user.FullName,
        user.Email,
        user.MobileNumber,
        hashed,
        user.roll
    )

    conn.commit()
    conn.close()

    return {"message": "User registered successfully"}


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT Userid, FullName, PasswordHash, Email
        FROM Users
        WHERE Email = ?
        """,
        (form_data.username,)
    )

    user = cursor.fetchone()

    if not user or not verify_password(form_data.password, user[2]):
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    token = create_access_token({
        "user_id": user[0],
        "email": user[3]
    })

    conn.close()

    return {
        "access_token": token,
        "token_type": "bearer"
    }
