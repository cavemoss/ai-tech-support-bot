from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from src.agent.orchestrator import analyze_issue

router = Router()


@router.message(CommandStart())
async def on_start(message: Message) -> None:
    await message.answer(
        "Hello! I am your AI tech support assistant.\n"
        "Send me a problem description and I will investigate it."
    )


@router.message(F.text)
async def on_issue(message: Message) -> None:
    waiting_message = await message.answer("Analyzing your issue. Please wait...")

    try:
        response = await analyze_issue(message.text or "")
        await waiting_message.delete()

        for i in range(0, len(response), 4096):
            await message.answer(response[i : i + 4096])
    except Exception as e:  # noqa: BLE001
        await waiting_message.delete()
        await message.answer(f"I hit an error while analyzing this issue:\n{e}")
