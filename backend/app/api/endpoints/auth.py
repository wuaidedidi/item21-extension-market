from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.response import AppError, api_response
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    TokenOut,
    UserOut,
)
from app.services.market import serialize_user


router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register")
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.execute(select(User).where(User.username == payload.username)).scalar_one_or_none()
    if existing:
        raise AppError("用户名已存在")
    user = User(
        username=payload.username,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name,
        email=str(payload.email) if payload.email else None,
        phone=payload.phone,
        role="user",
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return api_response({"user": serialize_user(user)}, "注册成功")


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.execute(select(User).where(User.username == payload.username)).scalar_one_or_none()
    if not user or not verify_password(payload.password, user.password_hash):
        raise AppError("用户名或密码错误")
    if not user.is_active:
        raise AppError("账号已被禁用")
    token = create_access_token(str(user.id), {"role": user.role})
    return api_response(
        {
            "access_token": token,
            "token_type": "bearer",
            "user": serialize_user(user),
        },
        "登录成功",
    )


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return api_response(serialize_user(current_user))


@router.put("/me")
def update_me(payload: ProfileUpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    current_user.display_name = payload.display_name
    current_user.email = str(payload.email) if payload.email else None
    current_user.phone = payload.phone
    current_user.bio = payload.bio
    db.commit()
    db.refresh(current_user)
    return api_response(serialize_user(current_user), "个人资料已更新")


@router.put("/me/password")
def update_password(
    payload: PasswordChangeRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    if not verify_password(payload.old_password, current_user.password_hash):
        raise AppError("原密码不正确")
    current_user.password_hash = hash_password(payload.new_password)
    db.commit()
    return api_response(None, "密码已更新")
