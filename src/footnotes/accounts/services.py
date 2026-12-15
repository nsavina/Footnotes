import logging
import uuid

from footnotes.accounts.domain import Account, AccountCreate, AccountUpdate
from footnotes.accounts.repositories import AccountRepository
from footnotes.storage import ObjectStorage

logger = logging.getLogger(__name__)

AVATAR_EXTENSIONS = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}
MAX_AVATAR_SIZE = 5 * 1024 * 1024


class UnsupportedAvatarType(Exception):
    pass


class AvatarTooLarge(Exception):
    pass


class AccountNotFound(Exception):
    pass


class EmailAlreadyTaken(Exception):
    pass


class AccountService:
    def __init__(self, accounts: AccountRepository, storage: ObjectStorage) -> None:
        self.accounts = accounts
        self.storage = storage

    async def create(self, data: AccountCreate) -> Account:
        if await self.accounts.get_by_email(data.email) is not None:
            raise EmailAlreadyTaken(data.email)
        account = await self.accounts.create(data)
        logger.info("account created", extra={"account_id": account.id})
        return account

    async def get(self, account_id: uuid.UUID, owner_id: uuid.UUID) -> Account:
        account = await self.accounts.get_by_id(account_id)
        if account is None or account.user_id != owner_id:
            raise AccountNotFound(account_id)
        return account

    async def get_by_owner(self, owner_id: uuid.UUID) -> Account:
        account = await self.accounts.get_by_user_id(owner_id)
        if account is None:
            raise AccountNotFound(owner_id)
        return account

    async def update(
        self, account_id: uuid.UUID, owner_id: uuid.UUID, data: AccountUpdate
    ) -> Account:
        account = await self.get(account_id, owner_id)
        changes = data.model_dump(exclude_unset=True)
        new_email = changes.get("email")
        if (
            new_email is not None
            and new_email != account.email
            and await self.accounts.get_by_email(new_email) is not None
        ):
            raise EmailAlreadyTaken(new_email)
        for field, value in changes.items():
            setattr(account, field, value)
        account = await self.accounts.save(account)
        logger.info(
            "account updated",
            extra={"account_id": account.id, "fields": sorted(changes)},
        )
        return account

    async def delete(self, account_id: uuid.UUID, owner_id: uuid.UUID) -> None:
        account = await self.get(account_id, owner_id)
        await self.accounts.delete(account)
        logger.info("account deleted", extra={"account_id": account_id})
        if account.avatar_key is not None:
            await self.storage.delete(account.avatar_key)

    async def set_avatar(
        self,
        account_id: uuid.UUID,
        owner_id: uuid.UUID,
        content: bytes,
        content_type: str,
    ) -> Account:
        account = await self.get(account_id, owner_id)

        extension = AVATAR_EXTENSIONS.get(content_type)
        if extension is None:
            raise UnsupportedAvatarType(content_type)
        if len(content) > MAX_AVATAR_SIZE:
            raise AvatarTooLarge(len(content))

        key = f"avatars/{uuid.uuid4()}.{extension}"
        await self.storage.save(key, content, content_type)

        old_key = account.avatar_key
        account.avatar_key = key
        account = await self.accounts.save(account)
        logger.info("account avatar set", extra={"account_id": account.id})

        if old_key is not None:
            await self.storage.delete(old_key)
        return account
