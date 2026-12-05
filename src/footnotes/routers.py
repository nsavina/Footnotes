import uuid

from fastapi import APIRouter, HTTPException, UploadFile

from footnotes.dependencies import AccountServiceDep, StorageDep
from footnotes.models import Account
from footnotes.schemas import AccountCreate, AccountRead, AccountUpdate
from footnotes.services import (
    AccountNotFound,
    AvatarTooLarge,
    EmailAlreadyTaken,
    UnsupportedAvatarType,
)
from footnotes.storage import ObjectStorage

router = APIRouter(prefix="/accounts", tags=["accounts"])


def to_read(account: Account, storage: ObjectStorage) -> AccountRead:
    data = AccountRead.model_validate(account)
    if account.avatar_key is not None:
        data.avatar_url = storage.url(account.avatar_key)
    return data


@router.post("", response_model=AccountRead, status_code=201)
async def create_account(data: AccountCreate, service: AccountServiceDep):
    try:
        return await service.create(data)
    except EmailAlreadyTaken:
        raise HTTPException(status_code=409, detail="Email already taken")


@router.get("/{account_id}", response_model=AccountRead)
async def get_account(
    account_id: uuid.UUID, service: AccountServiceDep, storage: StorageDep
):
    try:
        return to_read(await service.get(account_id), storage)
    except AccountNotFound:
        raise HTTPException(status_code=404, detail="Account not found")


@router.patch("/{account_id}", response_model=AccountRead)
async def update_account(
    account_id: uuid.UUID,
    data: AccountUpdate,
    service: AccountServiceDep,
    storage: StorageDep,
):
    try:
        return to_read(await service.update(account_id, data), storage)
    except AccountNotFound:
        raise HTTPException(status_code=404, detail="Account not found")
    except EmailAlreadyTaken:
        raise HTTPException(status_code=409, detail="Email already taken")


@router.delete("/{account_id}", status_code=204)
async def delete_account(account_id: uuid.UUID, service: AccountServiceDep):
    try:
        await service.delete(account_id)
    except AccountNotFound:
        raise HTTPException(status_code=404, detail="Account not found")


@router.put("/{account_id}/avatar", response_model=AccountRead)
async def upload_avatar(
    account_id: uuid.UUID,
    file: UploadFile,
    service: AccountServiceDep,
    storage: StorageDep,
):
    content = await file.read()
    try:
        account = await service.set_avatar(account_id, content, file.content_type or "")
    except AccountNotFound:
        raise HTTPException(status_code=404, detail="Account not found")
    except UnsupportedAvatarType:
        raise HTTPException(status_code=415, detail="Unsupported image type")
    except AvatarTooLarge:
        raise HTTPException(status_code=413, detail="Image is too large")
    return to_read(account, storage)
