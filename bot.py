import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message

from settings import load_settings
from robot_service import RobotService, RobotStatus

def format_status_text(status: RobotStatus) -> str:
    lines = []
    lines.append(f"🤖 Robot: {status.name}")
    if status.mode is not None:
        lines.append(f"Mode: {status.mode}")

    lines.append("\nSensors:")
    for k, v in status.sensors.items():
        lines.append(f"- {k}: {v}")

    lines.append("\nActuators:")
    for k, v in status.actuators.items():
        lines.append(f"- {k}: {v}")

    if status.last_error:
        lines.append(f"\nLast error: {status.last_error}")

    return "\n".join(lines)

async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    settings = load_settings()

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()

    service = RobotService()

    def is_allowed(user_id: int) -> bool:
        return (not settings.allowed_user_ids) or (user_id in settings.allowed_user_ids)

    @dp.message(Command("start"))
    async def start(m: Message):
        if m.from_user and not is_allowed(m.from_user.id):
            return await m.answer("Access denied")
        await m.answer(
            "Привет! Я бот управления роботом.\n"
            "Команды: /help /status /run_a /run_b /stop\n"
            "Дополнительно: /set <param> <value>, /get <param>"
        )

    @dp.message(Command("help"))
    async def help_cmd(m: Message):
        await m.answer(
            "/status — состояние робота\n"
            "/run_a — сценарий A\n"
            "/run_b — сценарий B\n"
            "/stop — стоп\n"
            "/set <param> <value> — изменить параметр\n"
            "/get <param> — прочитать параметр"
        )

    @dp.message(Command("status"))
    async def status_cmd(m: Message):
        try:
            status = service.get_status()
            await m.answer(format_status_text(status))
        except Exception as e:
            logging.exception("status failed")
            await m.answer(f"Ошибка получения статуса: {e}")

    @dp.message(Command("stop"))
    async def stop_cmd(m: Message):
        try:
            service.stop()
            await m.answer("Остановлено")
        except Exception as e:
            logging.exception("stop failed")
            await m.answer(f"Ошибка остановки: {e}")

    @dp.message(Command("run_a"))
    async def run_a_cmd(m: Message):
        try:
            result = await asyncio.to_thread(service.run_scenario_a)
            await m.answer(f"Сценарий A выполнен. Результат: {result}")
        except Exception as e:
            logging.exception("run_a failed")
            await m.answer(f"Ошибка сценария A: {e}")

    @dp.message(Command("run_b"))
    async def run_b_cmd(m: Message):
        try:
            result = await asyncio.to_thread(service.run_scenario_b)
            await m.answer(f"Сценарий B выполнен. Результат: {result}")
        except Exception as e:
            logging.exception("run_b failed")
            await m.answer(f"Ошибка сценария B: {e}")

    @dp.message(Command("set"))
    async def set_cmd(m: Message):
        if not m.text:
            return
        parts = m.text.split(maxsplit=2)
        if len(parts) < 3:
            return await m.answer("Формат: /set <param> <value>")
        _, param, value = parts
        try:
            msg = service.set_param(param, value)
            await m.answer(msg)
        except Exception as e:
            logging.exception("set failed")
            await m.answer(f"Ошибка set: {e}")

    @dp.message(Command("get"))
    async def get_cmd(m: Message):
        if not m.text:
            return
        parts = m.text.split(maxsplit=1)
        if len(parts) < 2:
            return await m.answer("Формат: /get <param>")
        _, param = parts
        try:
            msg = service.get_param(param)
            await m.answer(msg)
        except Exception as e:
            logging.exception("get failed")
            await m.answer(f"Ошибка get: {e}")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())