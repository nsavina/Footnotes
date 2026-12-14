from fastapi import APIRouter, HTTPException

from footnotes.accounts.domain import AccountCreate
from footnotes.accounts.services import EmailAlreadyTaken
from footnotes.auth.schemas import RegisterRequest, UserRead
from footnotes.auth.services import EmailAlreadyRegistered
from footnotes.dependencies import AccountServiceDep, AuthServiceDep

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
