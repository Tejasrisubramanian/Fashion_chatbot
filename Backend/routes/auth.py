from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import timedelta, datetime
from uuid import uuid4

# ✅ Absolute imports from Backend package
from Backend import models, schemas, utils
from Backend.db import get_db

router = APIRouter(prefix="/auth", tags=["Auth"])

# -------- Signup --------
@router.post("/signup", response_model=schemas.Token)
def signup(user: schemas.UserCreate, request: Request, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    hashed_pw = utils.get_password_hash(user.password)
    new_user = models.User(
        name=user.name or user.email.split("@")[0],
        email=user.email,
        hashed_password=hashed_pw
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Create session
    jti = str(uuid4())
    sess = models.Session(
        user_id=new_user.id,
        jti=jti,
        expires_at=datetime.utcnow() + timedelta(minutes=utils.ACCESS_TOKEN_EXPIRE_MINUTES),
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)

    token = utils.create_access_token(
        data={"sub": new_user.email},
        expires_delta=timedelta(minutes=utils.ACCESS_TOKEN_EXPIRE_MINUTES),
        jti=jti,
        session_id=str(sess.id),
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "session_id": str(sess.id)   # ensure UUID is string
    }


# -------- Login --------
@router.post("/login", response_model=schemas.Token)
def login(user: schemas.UserLogin, request: Request, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if not db_user or not utils.verify_password(user.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    jti = str(uuid4())
    sess = models.Session(
        user_id=db_user.id,
        jti=jti,
        expires_at=datetime.utcnow() + timedelta(minutes=utils.ACCESS_TOKEN_EXPIRE_MINUTES),
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)

    token = utils.create_access_token(
        data={"sub": db_user.email},
        expires_delta=timedelta(minutes=utils.ACCESS_TOKEN_EXPIRE_MINUTES),
        jti=jti,
        session_id=str(sess.id),
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "session_id": str(sess.id)
    }


# -------- Logout (revoke current session) --------
@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db), user=Depends(utils.get_current_user)):
    auth = request.headers.get("authorization")
    if not auth or not auth.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing token")

    token = auth.split(" ", 1)[1]
    try:
        payload = utils.jwt.decode(token, utils.SECRET_KEY, algorithms=[utils.ALGORITHM])  # type: ignore
        sid = payload.get("sid")
        jti = payload.get("jti")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    sess = db.query(models.Session).filter(
        models.Session.id == sid,
        models.Session.jti == jti,
        models.Session.user_id == user.id
    ).first()

    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")

    sess.is_revoked = True
    db.commit()
    return {"detail": "Logged out"}


# -------- List sessions --------
@router.get("/sessions", response_model=list[schemas.SessionOut])
def list_sessions(user=Depends(utils.get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(models.Session)
        .filter(models.Session.user_id == user.id)
        .order_by(models.Session.created_at.desc())
        .all()
    )
    return sessions
