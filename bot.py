from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

API_ID = 36234377
API_HASH = "5e199e2ae89cc1c42a6a4853951ff98f"
BOT_TOKEN = "9035107363:AAFvh1xTI7HtziNs6HR3XycoHUYwniX8QtE"

GROUP_ID = -1005657175548
GROUP_LINK = "https://t.me/+RR1IUYyJ7kMwMWZi"

app = Client("group_protected_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)


def get_start_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("start 👙🔞", callback_data="trigger_start")]
    ])


def get_share_open_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("SHARE ON 3 GROUPS", url=GROUP_LINK)],
        [InlineKeyboardButton("open 🎁", callback_data="open_gift")]
    ])


async def send_share_open_card(client, chat_id: int):
    text = (
        "<b>ئەمە تەنها بەشێکی کێمە زیاترت ئەوێت..؟؟</b>\n\n"
        "<blockquote><b>SHARE ON 3 GROUPS NOW 📎</b></blockquote>"
    )
    await client.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=get_share_open_keyboard(),
        protect_content=True
    )


@app.on_chat_join_request(filters.chat(GROUP_ID))
async def on_join_request(client, join_request):
    user = join_request.from_user
    if not user:
        return

    try:
        await client.send_message(
            chat_id=user.id,
            text="<b>👇👇</b>",
            reply_markup=get_start_keyboard(),
            protect_content=True
        )
    except Exception:
        pass


@app.on_callback_query(filters.regex("^trigger_start$"))
async def trigger_start_callback(client, callback_query):
    chat_id = callback_query.message.chat.id
    await callback_query.answer("/start")
    await client.send_message(
        chat_id=chat_id,
        text="<b>/start</b>",
        protect_content=True
    )
    await send_share_open_card(client, chat_id)


@app.on_callback_query(filters.regex("^open_gift$"))
async def open_gift_callback(client, callback_query):
    await callback_query.answer("🎁", show_alert=False)
    await client.send_message(
        chat_id=callback_query.message.chat.id,
        text="<b>✅ چالاک کرا!</b>",
        protect_content=True
    )


@app.on_message(filters.command("start") & filters.private)
async def start_cmd(client, message):
    await send_share_open_card(client, message.chat.id)


@app.on_message(filters.private & ~filters.command("start"))
async def handle_private_content(client, message):
    if message.video:
        await client.send_video(
            chat_id=message.chat.id,
            video=message.video.file_id,
            caption=message.caption or "",
            protect_content=True
        )
    else:
        await message.copy(
            chat_id=message.chat.id,
            protect_content=True
        )


app.run()
