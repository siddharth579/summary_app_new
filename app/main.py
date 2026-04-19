from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from app.db import SessionLocal, User
from app.auth import hash_password, verify_password, create_token, get_current_user
from app.summary import pdf_text, map_reduce, refine
import os

app=FastAPI()

@app.post("/signup")
def signup(username: str = Form(...), password: str = Form(...)):
    db = SessionLocal()

    try:
        existing_user = db.query(User).filter(User.username == username).first()

        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")

        hashed_pass = hash_password(password)

        new_user = User(
            username=username,
            password=hashed_pass
        )

        db.add(new_user)
        db.commit()

        return {"msg": "Signup success"}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()

@app.post('/login')
def login(form: OAuth2PasswordRequestForm = Depends()):
    db=SessionLocal()
    user=db.query(User).filter(User.username==form.username).first()
    if not user or not verify_password(form.password,user.password):
        raise HTTPException(401,'Wrong credentials')
    return {'access_token':create_token(user.username),'token_type':'bearer'}

@app.post("/summarize")
def summarize(
    method: str = Form(...),
    max_tokens: int = Form(...),
    file: UploadFile = File(...),
    user=Depends(get_current_user)
):
    try:
        os.makedirs("uploads", exist_ok=True)

        path = "uploads/" + file.filename

        with open(path, "wb") as f:
            f.write(file.file.read())

        text = pdf_text(path)

        if method == "map_reduce":
            result = map_reduce(text, max_tokens)
        else:
            result = refine(text, max_tokens)

        return {
            "user": user,
            "summary": result
        }

    except Exception as e:
        return {"error": str(e)}