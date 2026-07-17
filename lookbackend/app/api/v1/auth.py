from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from redis.asyncio import Redis
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent
from app.core.config import settings
from app.core.rate_limit import enforce_rate_limit
from app.core.redis import get_redis
from app.core.security import (
    create_access_token,
    generate_opaque_token,
    hash_opaque_token,
    hash_password,
    refresh_token_expiry,
    verify_password,
)
from app.db.session import get_db
from app.models.parent import Parent
from app.models.refresh_token import RefreshToken
from app.models.role import Role
from app.models.verification_token import EmailVerificationToken, PasswordResetToken
from app.schemas.auth import (
    AccessTokenResponse,
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
)
from app.schemas.parent import ParentRead
from app.services.email import send_password_reset_email, send_verification_email

router = APIRouter(prefix="/auth", tags=["auth"])

REFRESH_COOKIE_NAME = "refresh_token"
REFRESH_COOKIE_PATH = "/api/v1/auth"


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        path=REFRESH_COOKIE_PATH,
        max_age=settings.JWT_REFRESH_EXPIRE_DAYS * 24 * 3600,
    )


def _clear_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=REFRESH_COOKIE_NAME, path=REFRESH_COOKIE_PATH)


def _issue_tokens(db: Session, response: Response, parent: Parent) -> AccessTokenResponse:
    raw_refresh = generate_opaque_token()
    db.add(
        RefreshToken(
            parent_id=parent.id,
            token_hash=hash_opaque_token(raw_refresh),
            expires_at=refresh_token_expiry(),
            created_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
    _set_refresh_cookie(response, raw_refresh)
    access_token = create_access_token(str(parent.id), parent.role.name)
    return AccessTokenResponse(access_token=access_token)


@router.post("/register", response_model=ParentRead, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.scalar(select(Parent).where(Parent.email == payload.email))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    parent_role = db.scalar(select(Role).where(Role.name == "parent"))
    if parent_role is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Default 'parent' role is not seeded. Run scripts/seed_roles.py.",
        )

    parent = Parent(
        email=payload.email,
        hashed_password=hash_password(payload.password),
        full_name=payload.full_name,
        role_id=parent_role.id,
    )
    db.add(parent)
    db.commit()
    db.refresh(parent)

    raw_token = generate_opaque_token()
    db.add(
        EmailVerificationToken(
            parent_id=parent.id,
            token_hash=hash_opaque_token(raw_token),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            created_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
    send_verification_email(parent.email, settings.FRONTEND_URL, raw_token)

    return ParentRead(
        id=parent.id,
        email=parent.email,
        full_name=parent.full_name,
        is_active=parent.is_active,
        is_verified=parent.is_verified,
        role=parent_role.name,
        created_at=parent.created_at,
    )


@router.post("/login", response_model=AccessTokenResponse)
async def login(
    payload: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    await enforce_rate_limit(redis, key=f"rl:login:{payload.email}", limit=10, window_seconds=300)

    parent = db.scalar(select(Parent).where(Parent.email == payload.email))
    if parent is None or not verify_password(payload.password, parent.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not parent.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled")

    return _issue_tokens(db, response, parent)


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if not raw_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing refresh token")

    token_hash = hash_opaque_token(raw_token)
    stored = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
    if (
        stored is None
        or stored.revoked
        or stored.expires_at < datetime.now(timezone.utc)
    ):
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired refresh token")

    stored.revoked = True
    parent = db.get(Parent, stored.parent_id)
    if parent is None or not parent.is_active:
        db.commit()
        _clear_refresh_cookie(response)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account no longer available")

    db.commit()
    return _issue_tokens(db, response, parent)


@router.post("/logout", response_model=MessageResponse)
async def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    raw_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if raw_token:
        token_hash = hash_opaque_token(raw_token)
        stored = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == token_hash))
        if stored is not None:
            stored.revoked = True
            db.commit()
    _clear_refresh_cookie(response)
    return MessageResponse(message="Logged out")


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    payload: ForgotPasswordRequest,
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    await enforce_rate_limit(redis, key=f"rl:forgot:{payload.email}", limit=5, window_seconds=900)

    generic_message = MessageResponse(
        message="If that email is registered, a password reset link has been sent."
    )
    parent = db.scalar(select(Parent).where(Parent.email == payload.email))
    if parent is None:
        return generic_message

    raw_token = generate_opaque_token()
    db.add(
        PasswordResetToken(
            parent_id=parent.id,
            token_hash=hash_opaque_token(raw_token),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
            created_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
    send_password_reset_email(parent.email, settings.FRONTEND_URL, raw_token)
    return generic_message


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    token_hash = hash_opaque_token(payload.token)
    stored = db.scalar(select(PasswordResetToken).where(PasswordResetToken.token_hash == token_hash))
    if (
        stored is None
        or stored.used_at is not None
        or stored.expires_at < datetime.now(timezone.utc)
    ):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    parent = db.get(Parent, stored.parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    parent.hashed_password = hash_password(payload.new_password)
    stored.used_at = datetime.now(timezone.utc)

    # Revoke every existing refresh token so other sessions are logged out.
    db.query(RefreshToken).filter(
        RefreshToken.parent_id == parent.id, RefreshToken.revoked.is_(False)
    ).update({"revoked": True})
    db.commit()
    return MessageResponse(message="Password has been reset. Please log in again.")


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(payload: VerifyEmailRequest, db: Session = Depends(get_db)):
    token_hash = hash_opaque_token(payload.token)
    stored = db.scalar(select(EmailVerificationToken).where(EmailVerificationToken.token_hash == token_hash))
    if (
        stored is None
        or stored.used_at is not None
        or stored.expires_at < datetime.now(timezone.utc)
    ):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    parent = db.get(Parent, stored.parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token")

    parent.is_verified = True
    stored.used_at = datetime.now(timezone.utc)
    db.commit()
    return MessageResponse(message="Email verified")


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
    redis: Redis = Depends(get_redis),
):
    await enforce_rate_limit(redis, key=f"rl:resend-verif:{parent.id}", limit=1, window_seconds=60)

    if parent.is_verified:
        return MessageResponse(message="Email already verified")

    raw_token = generate_opaque_token()
    db.add(
        EmailVerificationToken(
            parent_id=parent.id,
            token_hash=hash_opaque_token(raw_token),
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
            created_at=datetime.now(timezone.utc),
        )
    )
    db.commit()
    send_verification_email(parent.email, settings.FRONTEND_URL, raw_token)
    return MessageResponse(message="Verification email sent")
