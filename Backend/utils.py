import os
from dotenv import load_dotenv
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from Backend.db import get_db
from Backend import models
from uuid import UUID

# Load env variables
load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET", "dev-secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security_scheme = HTTPBearer(auto_error=False)


# ---------- PASSWORD UTILS ----------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


# ---------- TOKEN UTILS ----------
def create_access_token(
    *,
    data: dict,
    expires_delta: timedelta | None = None,
    jti: str,
    session_id: UUID
) -> str:
    """Generate JWT access token with session details."""
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update(
        {
            "exp": expire,
            "iat": datetime.now(timezone.utc),
            "jti": jti,
            "sid": str(session_id),
        }
    )
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


# ---------- AUTH UTILS ----------
def get_current_user(
    request: Request,
    token: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    """Extract and validate current user from JWT + DB session."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if token is None:
        raise credentials_exception

    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str | None = payload.get("sub")
        jti: str | None = payload.get("jti")
        sid: str | None = payload.get("sid")
        if email is None or jti is None or sid is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    # Validate user
    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise credentials_exception

    # Validate session
    session = (
        db.query(models.Session)
        .filter(
            models.Session.id == UUID(sid),
            models.Session.jti == jti,
            models.Session.user_id == user.id,
        )
        .first()
    )
    if session is None or session.is_revoked == 1:
        raise HTTPException(status_code=401, detail="Session invalid or revoked")

    if session.expires_at and session.expires_at < datetime.utcnow():
        raise HTTPException(status_code=401, detail="Session expired")

    return user
