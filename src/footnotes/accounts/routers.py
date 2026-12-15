import uuid

from fastapi import APIRouter, HTTPException, UploadFile

import footnotes.accounts.domain as domain
from footnotes.accounts.dependencies import AccountServiceDep
from footnotes.accounts.schemas import AccountRead, AccountUpdate
from footnotes.accounts.services import (
    AccountNotFound,
    AvatarTooLarge,
    EmailAlreadyTaken,
    UnsupportedAvatarType,
)
from footnotes.auth.dependencies import CurrentUserDep
from footnotes.dependencies import StorageDep
from footnotes.storage import ObjectStorage

router = APIRouter(prefix="/accounts", tags=["accounts"])


def to_read(account: domain.Account, storage: ObjectStorage) -> AccountRead:
    data = AccountRead.model_validate(account)
    if account.avatar_key is not None:
        data.avatar_url = storage.url(account.avatar_key)
    return data


@router.get("/me", response_model=AccountRead)
async def get_my_account(
    user: CurrentUserDep, service: AccountServiceDep, storage: StorageDep
) -> AccountRead:
    try:
        return to_read(await service.get_by_owner(user.id), storage)
    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e


@router.get("/{account_id}", response_model=AccountRead)
async def get_account(
    account_id: uuid.UUID,
    user: CurrentUserDep,
    service: AccountServiceDep,
    storage: StorageDep,
) -> AccountRead:
    try:
        return to_read(await service.get(account_id, user.id), storage)
    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e


@router.patch("/{account_id}", response_model=AccountRead)
async def update_account(
    account_id: uuid.UUID,
    user: CurrentUserDep,
    data: AccountUpdate,
    service: AccountServiceDep,
    storage: StorageDep,
) -> AccountRead:
    try:
        return to_read(
            await service.update(
                account_id,
                user.id,
                domain.AccountUpdate(**data.model_dump(exclude_unset=True)),
            ),
            storage,
        )
    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e
    except EmailAlreadyTaken as e:
        raise HTTPException(status_code=409, detail="Email already taken") from e


@router.delete("/{account_id}", status_code=204)
async def delete_account(
    account_id: uuid.UUID, user: CurrentUserDep, service: AccountServiceDep
) -> None:
    try:
        await service.delete(account_id, user.id)
    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e


@router.put("/{account_id}/avatar", response_model=AccountRead)
async def upload_avatar(
    account_id: uuid.UUID,
    user: CurrentUserDep,
    file: UploadFile,
    service: AccountServiceDep,
    storage: StorageDep,
) -> AccountRead:
    content = await file.read()
    try:
        account = await service.set_avatar(
            account_id, user.id, content, file.content_type or ""
        )
    except AccountNotFound as e:
        raise HTTPException(status_code=404, detail="Account not found") from e
    except UnsupportedAvatarType as e:
        raise HTTPException(status_code=415, detail="Unsupported image type") from e
    except AvatarTooLarge as e:
        raise HTTPException(status_code=413, detail="Image is too large") from e
    return to_read(account, storage)
