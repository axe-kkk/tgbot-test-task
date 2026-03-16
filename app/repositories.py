from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Message


class MessageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(
        self,
        user_id: int,
        text: str,
        username: str | None = None,
        first_name: str | None = None,
    ) -> Message:
        record = Message(
            user_id=user_id,
            username=username,
            first_name=first_name,
            text=text,
        )
        self._session.add(record)
        await self._session.commit()
        await self._session.refresh(record)
        return record
