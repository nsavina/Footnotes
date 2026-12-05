import pytest


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


class FakeStorage:
    def __init__(self) -> None:
        self.files: dict[str, bytes] = {}

    async def save(self, key: str, content: bytes, content_type: str) -> None:
        self.files[key] = content

    async def delete(self, key: str) -> None:
        self.files.pop(key)

    def url(self, key: str) -> str:
        return f"http://storage.test/{key}"


@pytest.fixture
def storage() -> FakeStorage:
    return FakeStorage()
