from datetime import datetime, timedelta
from typing import Optional
import jwt
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import BaseModel
from app.core.database import get_session
from sqlmodel import Session
from app.models.user import User
import os
from app.repositories.revoked_token_repository import RevokedTokenRepository
from app.core.config import get_settings

settings = get_settings()
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_exp_min # Tiempo de expiración del token, en minutos

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

class TokenData(BaseModel):
    sub: Optional[str] = None
    role: Optional[str] = "user"

# Verifica que la contraseña en texto plano coincide con el hash
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# Hashea la contraseña usando Argon2, cada hash tiene un hash único y parametros de tiempo/memoria
def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy() # Copia los datos a codificar en el token, para no modificar el original
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES) # Calcula la fecha de expiración en UTC, sumando el tiempo de expiración al tiempo actual
    to_encode.update({"exp": expire}) # Añade la fecha de expiración al diccionario
    token = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM) # Codifica el token JWT con la clave secreta y el algoritmo especificado
    return token # Devuelve el token JWT

def get_token_expiration(token: str) -> datetime:
    """Obtiene la fecha de expiración de un token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        exp_timestamp = payload.get("exp")
        if exp_timestamp:
            return datetime.fromtimestamp(exp_timestamp)
    except InvalidTokenError:
        pass
    
    # Si no se puede decodificar, usar tiempo de expiración por defecto
    return datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)


def get_current_user(token: str = Depends(oauth2_scheme), session: Session = Depends(get_session)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(401, detail="Invalid token")
        
        token_repo = RevokedTokenRepository(session)
        if token_repo.is_revoked(token):
            raise HTTPException(
                status_code=401,
                detail="Token revocado. Por favor, inicie sesión nuevamente",
            )
        
    except InvalidTokenError:
        raise HTTPException(401, detail="Could not validate credentials")
    
    user = session.get(User, int(user_id))
    if not user:
        raise HTTPException(401, detail="User not found")
    
    return user
    
def require_role(role: str):
    def checker(user = Depends(get_current_user)):
        if user.role != role:
            raise HTTPException(status_code=403, detail="Insufficient privileges")
        return user
    return checker
