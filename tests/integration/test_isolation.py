import pytest
from sqlalchemy import select

from footnotes.accounts.models import Account

pytestmark = pytest.mark.anyio


async def test_first_creates_account(test_db):
    test_db.add(Account(name="Name", email="n@example.com"))
    await test_db.flush()

    result = await test_db.scalars(select(Account))

    assert len(result.all()) == 1


async def test_second_sees_empty_table(test_db):
    result = await test_db.scalars(select(Account))

    assert len(result.all()) == 0
