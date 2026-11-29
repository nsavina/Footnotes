import uuid

from fastapi import APIRouter, HTTPException

from footnotes.dependencies import AccountServiceDep
from footnotes.schemas import AccountCreate, AccountRead, AccountUpdate
from footnotes.services import AccountNotFound, EmailAlreadyTaken

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("", response_model=AccountRead, status_code=201)
async def create_account(data: AccountCreate, service: AccountServiceDep):
    try:
        return await service.create(data)
    except EmailAlreadyTaken:
        raise HTTPException(status_code=409, detail="Email already taken")


@router.get("/{account_id}", response_model=AccountRead)
async def get_account(account_id: uuid.UUID, service: AccountServiceDep):
    try:
        return await service.get(account_id)
    except AccountNotFound:
        raise HTTPException(status_code=404, detail="Account not found")


@router.patch("/{account_id}", response_model=AccountRead)
async def update_account(
    account_id: uuid.UUID, data: AccountUpdate, service: AccountServiceDep
):
    try:
        return await service.update(account_id, data)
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
