import pytest
from sqlalchemy import select

from footnotes.accounts.models import Account
from footnotes.auth.models import User

pytestmark = pytest.mark.anyio


async def test_first_creates_account(test_db):
    user = User(email="n@example.com", password_hash="hash")
    test_db.add(user)
    await test_db.flush()
    test_db.add(Account(name="Name", email="n@example.com", user_id=user.id))
    await test_db.flush()

    result = await test_db.scalars(select(Account))

    assert len(result.all()) == 1


async def test_second_sees_empty_table(test_db):
    result = await test_db.scalars(select(Account))

    assert len(result.all()) == 0
