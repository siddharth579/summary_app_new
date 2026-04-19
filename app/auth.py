import os
from dotenv import load_dotenv
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer

# Load .env
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

# Password Hashing
pwd = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# Login endpoint
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login"
)

# ---------------- HASH PASSWORD ----------------
def hash_password(password: str):
    return pwd.hash(password)

# ---------------- VERIFY PASSWORD ----------------
def verify_password(password: str, hashed_password: str):
    return pwd.verify(password, hashed_password)

# ---------------- CREATE JWT TOKEN ----------------
def create_token(username: str):
    token = jwt.encode(
        {"sub": username},
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    return token

# ---------------- GET CURRENT USER ----------------
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Token"
            )

        return username

    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token Expired or Invalid"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )