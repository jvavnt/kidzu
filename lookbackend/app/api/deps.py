import uuid
from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.parent import Parent

bearer_scheme = HTTPBearer(auto_error=False)

CREDENTIALS_EXCEPTION = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_current_parent(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Parent:
    if credentials is None:
        raise CREDENTIALS_EXCEPTION
    try:
        payload = decode_access_token(credentials.credentials)
        parent_id = uuid.UUID(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise CREDENTIALS_EXCEPTION from exc

    parent = db.get(Parent, parent_id)
    if parent is None or not parent.is_active:
        raise CREDENTIALS_EXCEPTION
    return parent


def require_role(*allowed_roles: str) -> Callable[[Parent], Parent]:
    def dependency(parent: Parent = Depends(get_current_parent)) -> Parent:
        if parent.role.name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return parent

    return dependency
