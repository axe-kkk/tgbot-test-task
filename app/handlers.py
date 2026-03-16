from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from loguru import logger

from app.database import AsyncSessionFactory
from app.repositories import MessageRepository

router = Router(name="main")


@router.message(CommandStart())
async def handle_start(message: Message) -> None:
    user = message.from_user
    logger.info(
        f"Start command received | user_id={user.id} | username=@{user.username}"
    )
    await message.answer(
        f"Привіт, {user.first_name}! Надішліть мені будь-яке повідомлення, і я збережу його."
    )


@router.message()
async def handle_message(message: Message) -> None:
    user = message.from_user

    if user is None:
        logger.warning("Received message without from_user, skipping")
        return

    text = message.text or message.caption

    if not text:
        logger.warning(
            f"Non-text message received | user_id={user.id} | content_type={message.content_type}"
        )
        await message.answer("Підтримуються лише текстові повідомлення.")
        return

    logger.info(
        f"Incoming message | user_id={user.id} | username=@{user.username} "
        f"| first_name={user.first_name!r} | length={len(text)}"
    )

    try:
        async with AsyncSessionFactory() as session:
            repo = MessageRepository(session)
            record = await repo.save(
                user_id=user.id,
                text=text,
                username=user.username,
                first_name=user.first_name,
            )

        logger.success(
            f"Message persisted | record_id={record.id} | user_id={user.id} "
            f"| username=@{user.username}"
        )
        await message.answer("Повідомлення збережено")

    except Exception:
        logger.exception(
            f"Failed to persist message | user_id={user.id} | username=@{user.username}"
        )
        await message.answer("Виникла помилка при збереженні. Спробуйте пізніше.")
