from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import UserNotParticipant, ChatAdminRequired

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


async def send_start_message(client, chat_id: int, user_id: int, edit_msg=None):
    if await is_group_member(client, user_id):
        if edit_msg:
            await edit_msg.delete()
        await send_share_open_card(client, chat_id)
    else:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 جۆینی گرووپ بکە", url=GROUP_LINK)],
            [InlineKeyboardButton("🔄 پشکنینەوە (جۆینم کرد)", callback_data="check_join")]
        ])
        text = "<b>⚠️ بۆ کاراکردنی بۆتەکە، سەرەتا دەبێت جۆینی گرووپەکە بکەیت:</b>"
        if edit_msg:
            await edit_msg.edit_text(text, reply_markup=keyboard, protect_content=True)
        else:
            await client.send_message(chat_id=chat_id, text=text, reply_markup=keyboard, protect_content=True)


async def is_group_member(client: Client, user_id: int) -> bool:
    try:
        member = await client.get_chat_member(GROUP_ID, user_id)
        return member.status not in ("left", "banned")
    except UserNotParticipant:
        return False
    except ChatAdminRequired:
        return False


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
    user_id = callback_query.from_user.id
    chat_id = callback_query.message.chat.id
    await callback_query.answer("/start")
    await send_start_message(client, chat_id=chat_id, user_id=user_id, edit_msg=callback_query.message)


@app.on_callback_query(filters.regex("^open_gift$"))
async def open_gift_callback(client, callback_query):
    user_id = callback_query.from_user.id
    if await is_group_member(client, user_id):
        await callback_query.answer("🎁", show_alert=False)
        await client.send_message(
            chat_id=callback_query.message.chat.id,
            text="<b>✅ چالاک کرا!</b>",
            protect_content=True
        )
    else:
        await callback_query.answer("⚠️ سەرەتا جۆینی گرووپ بکە!", show_alert=True)


@app.on_message(filters.command("start") & filters.private)
async def start_cmd(client, message):
    await send_start_message(client, chat_id=message.chat.id, user_id=message.from_user.id)


@app.on_callback_query(filters.regex("^check_join$"))
async def check_join_callback(client, callback_query):
    user_id = callback_query.from_user.id

    if await is_group_member(client, user_id):
        await callback_query.message.delete()
        await send_share_open_card(client, callback_query.message.chat.id)
    else:
        await callback_query.answer("❌ هێشتا جۆینی گرووپەکەت نەکردووە!", show_alert=True)


@app.on_chat_member_updated(filters.chat(GROUP_ID))
async def on_new_group_member(client, chat_member_update):
    old_member = chat_member_update.old_chat_member
    new_member = chat_member_update.new_chat_member

    was_in = old_member is not None and old_member.status not in ("left", "banned")
    is_now_in = new_member is not None and new_member.status not in ("left", "banned")

    if not was_in and is_now_in and new_member.user:
        user_id = new_member.user.id
        try:
            await send_share_open_card(client, user_id)
        except Exception:
            pass


@app.on_message(filters.private & ~filters.command("start"))
async def handle_private_content(client, message):
    user_id = message.from_user.id

    if not await is_group_member(client, user_id):
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📢 جۆینی گرووپ بکە", url=GROUP_LINK)]
        ])
        await message.reply_text(
            "<b>⛔️ بۆ بەکارهێنانی بۆتەکە، سەرەتا جۆینی گرووپەکە بکە.</b>",
            reply_markup=keyboard,
            protect_content=True
        )
        return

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
