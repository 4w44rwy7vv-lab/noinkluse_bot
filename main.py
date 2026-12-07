import os
import asyncio
import aiohttp
from telegram import Bot

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL_ID"]

BUY_PERCENT = 0.10
SELL_PERCENT = 0.05

SERVICES = """
💎 NOINKLUSE | TON

💎 УСЛУГИ
▪️ Покупка и продажа TON
▪️ Покупка и продажа NFT-юзернеймов Telegram
▪️ Покупка и продажа обычных Telegram-юзернеймов
▪️ Активация вкладки «Деньги» в Telegram — 15 ⭐

📩 По всем вопросам: @tonkive

🔄 Обновление курса каждые 20 минут
"""


async def get_rates():
    url = (
        "https://api.coingecko.com/api/v3/simple/price"
        "?ids=the-open-network&vs_currencies=usd,rub"
    )

    async with aiohttp.ClientSession() as session:
        async with session.get(url, timeout=20) as response:
            response.raise_for_status()
            data = await response.json()

    rates = data["the-open-network"]
    return rates["usd"], rates["rub"]


def make_post(usd, rub):
    buy_usd = usd * (1 - BUY_PERCENT)
    sell_usd = usd * (1 + SELL_PERCENT)

    buy_rub = rub * (1 - BUY_PERCENT)
    sell_rub = rub * (1 + SELL_PERCENT)

    return f"""
💎 NOINKLUSE | TON

📊 АКТУАЛЬНЫЙ КУРС TON

🟢 Покупаю:
${buy_usd:.4f} | {buy_rub:.2f} ₽

🔴 Продаю:
${sell_usd:.4f} | {sell_rub:.2f} ₽

{SERVICES}
"""


async def main():
    usd, rub = await get_rates()
    post = make_post(usd, rub)

    async with Bot(token=TOKEN) as bot:
        chat = await bot.get_chat(CHANNEL)

        if chat.pinned_message:
            await bot.edit_message_text(
                chat_id=CHANNEL,
                message_id=chat.pinned_message.message_id,
                text=post
            )
            print("Существующая публикация обновлена")

        else:
            message = await bot.send_message(
                chat_id=CHANNEL,
                text=post
            )
            await bot.pin_chat_message(
                chat_id=CHANNEL,
                message_id=message.message_id
            )
            print("Публикация создана и закреплена")


if __name__ == "__main__":
    asyncio.run(main())
