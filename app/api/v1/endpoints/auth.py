from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.debug_log import debug_log
from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.models.booking import User
from app.schemas.auth import AuthUser, Token, UserRegister

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=AuthUser,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    user = User(
        First_Name=user_in.first_name,
        Last_Name=user_in.last_name,
        Email=user_in.email.lower(),
        Phone_Number=user_in.phone_number,
        Hashed_Password=hash_password(user_in.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        ) from exc
    db.refresh(user)
    return AuthUser(
        user_id=user.User_ID,
        first_name=user.First_Name,
        last_name=user.Last_Name,
        email=user.Email,
        phone_number=user.Phone_Number,
    )


@router.post("/login", response_model=Token, summary="Login and receive JWT access token")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    email = form_data.username.lower()
    user = db.query(User).filter(User.Email == email).first()

    # #region agent log
    debug_log(
        "A",
        "auth.py:login",
        "login lookup",
        {
            "email": email,
            "user_found": user is not None,
            "has_password": bool(user and user.Hashed_Password),
            "user_id": user.User_ID if user else None,
        },
    )
    # #endregion

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.Hashed_Password:
        # #region agent log
        debug_log(
            "A",
            "auth.py:login",
            "login rejected: seed user without password",
            {"user_id": user.User_ID, "email": email},
        )
        # #endregion
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=(
                "This account has no password (seed/import user). "
                "Register via POST /api/v1/auth/register or use test@example.com "
                "after GET /api/v1/setup-seed-data/."
            ),
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not verify_password(form_data.password, user.Hashed_Password):
        # #region agent log
        debug_log(
            "B",
            "auth.py:login",
            "login rejected: password mismatch",
            {"user_id": user.User_ID},
        )
        # #endregion
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user_id=user.User_ID, email=user.Email)
    # #region agent log
    debug_log(
        "C",
        "auth.py:login",
        "login success",
        {"user_id": user.User_ID},
    )
    # #endregion
    return Token(access_token=access_token)


@router.get("/me", response_model=AuthUser, summary="Current authenticated user")
def read_me(current_user: User = Depends(get_current_user)):
    return AuthUser(
        user_id=current_user.User_ID,
        first_name=current_user.First_Name,
        last_name=current_user.Last_Name,
        email=current_user.Email,
        phone_number=current_user.Phone_Number,
    )
