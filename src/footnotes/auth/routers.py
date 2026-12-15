from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from footnotes.accounts.dependencies import AccountServiceDep
from footnotes.accounts.domain import AccountCreate
from footnotes.accounts.services import EmailAlreadyTaken
from footnotes.auth.dependencies import AuthServiceDep, CurrentUserDep
from footnotes.auth.schemas import RegisterRequest, TokenResponse, UserRead
from footnotes.auth.services import EmailAlreadyRegistered, InvalidCredentials

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
async def register(
    data: RegisterRequest,
    auth: AuthServiceDep,
    accounts: AccountServiceDep,
) -> UserRead:
    try:
        user = await auth.register(data.email, data.password.get_secret_value())
        await accounts.create(
            AccountCreate(user_id=user.id, name=data.name, email=data.email)
        )
        return UserRead.model_validate(user)
    except EmailAlreadyRegistered as e:
        raise HTTPException(status_code=409, detail="Email already registered") from e
    except EmailAlreadyTaken as e:
        raise HTTPException(status_code=409, detail="Email already taken") from e


@router.post("/login", response_model=TokenResponse)
async def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth: AuthServiceDep,
) -> TokenResponse:
    try:
        token = await auth.login(form.username, form.password)
    except InvalidCredentials as e:
        raise HTTPException(
            status_code=401, detail="Incorrect email or password"
        ) from e
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserRead)
async def me(user: CurrentUserDep) -> UserRead:
    return UserRead.model_validate(user)
