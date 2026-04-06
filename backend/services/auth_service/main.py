from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, FastAPI, HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext
import redis.asyncio as redis
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.config.settings import settings
from shared.models.database import get_db
from shared.models.user import User, UserProfile

from shared.utils.cache import _make_key, cache_get, cache_set

from .deps import get_current_user
from .schemas import (
    DeleteAccountResponse,
    LoginRequest,
    LogoutResponse,
    PasswordResetConfirm,
    PasswordResetRequest,
    ProfileResponse,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UpdateProfileRequest,
    UserResponse,
)

app = FastAPI(title="Dresser Auth Service")
router = APIRouter(prefix="/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
_refresh_blacklist_fallback: dict[str, int] = {}
_refresh_revoke_before_fallback: dict[str, int] = {}


def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
    extra_claims: dict | None = None,
) -> str:
    now_dt = datetime.now(timezone.utc)
    expire = now_dt + expires_delta
    claims = {"sub": subject, "type": token_type, "exp": expire, "iat": now_dt}
    if extra_claims:
        claims.update(extra_claims)
    return jwt.encode(claims, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def _create_tokens(user_id: str) -> TokenResponse:
    access = _create_token(
        user_id, "access", timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    refresh_jti = str(uuid4())
    refresh = _create_token(
        user_id, "refresh", timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        extra_claims={"jti": refresh_jti},
    )
    return TokenResponse(access_token=access, refresh_token=refresh)


def _refresh_blacklist_key(jti: str) -> str:
    return f"{settings.REFRESH_TOKEN_BLACKLIST_PREFIX}:{jti}"


def _refresh_revoke_before_key(user_id: str) -> str:
    return f"{settings.REFRESH_TOKEN_REVOKE_BEFORE_PREFIX}:{user_id}"


async def _is_refresh_jti_blacklisted(jti: str) -> bool:
    now_ts = int(datetime.now(timezone.utc).timestamp())
    for key, expiry_ts in list(_refresh_blacklist_fallback.items()):
        if expiry_ts <= now_ts:
            _refresh_blacklist_fallback.pop(key, None)
    if jti in _refresh_blacklist_fallback:
        return True
    redis_client = redis.from_url(settings.REDIS_URL)
    try:
        value = await redis_client.get(_refresh_blacklist_key(jti))
        return bool(value)
    except Exception:
        return False
    finally:
        await redis_client.aclose()


async def _blacklist_refresh_jti(jti: str, exp_timestamp: int) -> None:
    now_ts = int(datetime.now(timezone.utc).timestamp())
    ttl_seconds = max(exp_timestamp - now_ts, 1)
    redis_client = redis.from_url(settings.REDIS_URL)
    try:
        await redis_client.setex(_refresh_blacklist_key(jti), ttl_seconds, "1")
    except Exception:
        _refresh_blacklist_fallback[jti] = exp_timestamp
    finally:
        await redis_client.aclose()


async def _set_refresh_revoke_before(user_id: str, revoke_before_ts: int) -> None:
    _refresh_revoke_before_fallback[user_id] = revoke_before_ts
    redis_client = redis.from_url(settings.REDIS_URL)
    try:
        await redis_client.set(_refresh_revoke_before_key(user_id), str(revoke_before_ts))
    except Exception:
        pass
    finally:
        await redis_client.aclose()


async def _get_refresh_revoke_before(user_id: str) -> int | None:
    if user_id in _refresh_revoke_before_fallback:
        return _refresh_revoke_before_fallback[user_id]
    redis_client = redis.from_url(settings.REDIS_URL)
    try:
        value = await redis_client.get(_refresh_revoke_before_key(user_id))
        if not value:
            return None
        try:
            ts = int(value)
        except (TypeError, ValueError):
            return None
        _refresh_revoke_before_fallback[user_id] = ts
        return ts
    except Exception:
        return None
    finally:
        await redis_client.aclose()


def _decode_refresh_token_or_401(refresh_token: str) -> tuple[str, str, int, int]:
    try:
        payload = jwt.decode(
            refresh_token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
        )
        user_id: str | None = payload.get("sub")
        token_type: str | None = payload.get("type")
        refresh_jti: str | None = payload.get("jti")
        exp: int | None = payload.get("exp")
        iat: int | None = payload.get("iat")
        if (
            user_id is None
            or token_type != "refresh"
            or refresh_jti is None
            or exp is None
            or iat is None
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
            )
        return user_id, refresh_jti, int(exp), int(iat)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(User).where(User.email == body.email))
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
        )
    user = User(email=body.email, password_hash=pwd_context.hash(body.password), name=body.name)
    db.add(user)
    await db.flush()
    await db.refresh(user, ["profile"])
    tokens = _create_tokens(str(user.id))
    tokens.user = UserResponse.model_validate(user)
    return tokens


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(User).options(selectinload(User.profile)).where(User.email == body.email)
    )
    user = result.scalar_one_or_none()
    if not user or not pwd_context.verify(body.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    tokens = _create_tokens(str(user.id))
    tokens.user = UserResponse.model_validate(user)
    return tokens


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest):
    user_id, refresh_jti, exp, iat = _decode_refresh_token_or_401(body.refresh_token)
    if settings.REFRESH_TOKEN_ROTATION_ENABLED:
        revoke_before = await _get_refresh_revoke_before(user_id)
        if revoke_before is not None and iat <= revoke_before:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has been revoked")
        if await _is_refresh_jti_blacklisted(refresh_jti):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token has been revoked")
        await _blacklist_refresh_jti(refresh_jti, exp)
    return _create_tokens(user_id)


@router.post("/logout", response_model=LogoutResponse)
async def logout(body: RefreshRequest):
    _user_id, refresh_jti, exp, _iat = _decode_refresh_token_or_401(body.refresh_token)
    await _blacklist_refresh_jti(refresh_jti, exp)
    return LogoutResponse()


@router.post("/logout-all", response_model=LogoutResponse)
async def logout_all(current_user: User = Depends(get_current_user)):
    revoke_before_ts = int(datetime.now(timezone.utc).timestamp())
    await _set_refresh_revoke_before(str(current_user.id), revoke_before_ts)
    return LogoutResponse()


@router.post("/password-reset/request")
async def request_password_reset(body: PasswordResetRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()
    if not user:
        return {"status": "ok", "message": "If the email exists, a reset link has been sent."}
    reset_token = _create_token(str(user.id), "password_reset", timedelta(hours=1))
    import logging
    logging.getLogger(__name__).info("Password reset token for %s: %s", user.email, reset_token[:20] + "...")
    return {"status": "ok", "message": "If the email exists, a reset link has been sent."}


@router.post("/password-reset/confirm")
async def confirm_password_reset(body: PasswordResetConfirm, db: AsyncSession = Depends(get_db)):
    try:
        payload = jwt.decode(body.token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        if payload.get("type") != "password_reset":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token")
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired reset token")
    if len(body.new_password) < 6:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must be at least 6 characters")
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.password_hash = pwd_context.hash(body.new_password)
    await db.flush()
    revoke_before_ts = int(datetime.now(timezone.utc).timestamp())
    await _set_refresh_revoke_before(str(user.id), revoke_before_ts)
    return {"status": "ok", "message": "Password has been reset. Please login again."}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me/profile", response_model=ProfileResponse)
async def update_profile(
    body: UpdateProfileRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    profile = current_user.profile
    if not profile:
        profile = UserProfile(user_id=current_user.id)
        db.add(profile)

    if body.gender is not None:
        profile.gender = body.gender
    if body.age is not None:
        profile.age = body.age
    if body.height is not None:
        profile.height = body.height
    if body.weight is not None:
        profile.weight = body.weight
    if body.body_type is not None:
        profile.body_type = body.body_type
    if body.style_preferences is not None:
        profile.style_preferences = body.style_preferences
    if body.budget_level is not None:
        profile.budget_level = body.budget_level
    if body.city is not None:
        profile.city = body.city
    if body.marketplaces is not None:
        profile.marketplaces = body.marketplaces

    await db.flush()
    return profile


@router.delete("/me", response_model=DeleteAccountResponse)
async def delete_me(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    user_id = str(current_user.id)
    revoke_before_ts = int(datetime.now(timezone.utc).timestamp())
    await _set_refresh_revoke_before(user_id, revoke_before_ts)
    await db.execute(delete(UserProfile).where(UserProfile.user_id == current_user.id))
    await db.execute(delete(User).where(User.id == current_user.id))
    return DeleteAccountResponse(deleted_user_id=user_id)


app.include_router(router)
