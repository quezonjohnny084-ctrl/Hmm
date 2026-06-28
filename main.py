import asyncio
import time
from aiogram import Bot, Dispatcher, types
from aiogram.types import Message

from config import BOT_TOKEN, REFERRALS_REQUIRED, KEY_VALIDITY_SECONDS
from database import add_user, get_user, save_key
from utils import generate_key

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# START with referral link support
@dp.message(commands=["start"])
async def start(msg: Message):
    args = msg.text.split()

    ref_by = None
    if len(args) > 1:
        try:
            ref_by = int(args[1])
        except:
            pass

    add_user(msg.from_user.id, ref_by)

    await msg.answer(
        "🎁 Welcome!\n\n"
        f"Invite 2 friends to get your 1-day key.\n"
        f"Your link:\n"
        f"https://t.me/YOUR_BOT_USERNAME?start={msg.from_user.id}"
    )


# CHECK STATUS + GIVE KEY
@dp.message(commands=["claim"])
async def claim(msg: Message):
    user = get_user(msg.from_user.id)

    if not user:
        return await msg.answer("Use /start first.")

    referrals = user[2]

    if referrals < REFERRALS_REQUIRED:
        return await msg.answer(
            f"❌ You need {REFERRALS_REQUIRED} referrals.\n"
            f"Current: {referrals}"
        )

    # generate key
    key = generate_key()
    expiry = int(time.time()) + KEY_VALIDITY_SECONDS

    save_key(msg.from_user.id, key, expiry)

    await msg.answer(
        f"🎉 Here is your key:\n\n🔑 {key}\n⏳ Valid for 24 hours"
    )


# CHECK KEY STATUS
@dp.message(commands=["mykey"])
async def mykey(msg: Message):
    user = get_user(msg.from_user.id)

    if not user or not user[3]:
        return await msg.answer("No key found.")

    key = user[3]
    expiry = user[4]

    if int(time.time()) > expiry:
        return await msg.answer("❌ Your key has expired.")

    await msg.answer(f"🔑 Your active key:\n{key}")


# ADMIN RESET
@dp.message(commands=["reset"])
async def reset(msg: Message):
    from config import ADMIN_ID
    from database import cursor, conn

    if msg.from_user.id != ADMIN_ID:
        return await msg.answer("Not allowed")

    cursor.execute("DELETE FROM users")
    conn.commit()

    await msg.answer("♻️ Reset done!")


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
    
    from database import verify_key
from aiogram.types import Message


@dp.message(commands=["verify"])
async def verify(msg: Message):
    args = msg.text.split()

    if len(args) < 2:
        return await msg.answer("❌ Usage: /verify <key>")

    key = args[1]

    result = verify_key(msg.from_user.id, key)

    if result == "VALID":
        await msg.answer("✅ Key is valid!")
    elif result == "EXPIRED":
        await msg.answer("⏳ Key expired!")
    elif result == "INVALID_KEY":
        await msg.answer("❌ Invalid key!")
    elif result == "NO_KEY":
        await msg.answer("❌ You don't have a key!")
    else:
        await msg.answer("❌ User not found!")
        
        from config import ADMIN_ID
from database import get_user_key_info
import time
