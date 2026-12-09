import asyncio
import json
import os
from urllib.parse import quote
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, InputMediaVideo, InputMediaDocument

API_ID = 36234377
API_HASH = "5e199e2ae89cc1c42a6a4853951ff98f"
BOT_TOKEN = "9035107363:AAFvh1xTI7HtziNs6HR3XycoHUYwniX8QtE"

GROUP_ID = -1005657175548
GROUP_LINK = "https://t.me/+RR1IUYyJ7kMwMWZi"
ADMIN_ID = 8734106005
AUTO_DELETE_SECONDS = 18
DATA_FILE = "videos_data.json"
USERS_FILE = "users.txt"
LOG_CHANNEL = "kgdfkkk"
LOG_MESSAGE_ID = 5

app = Client(
    "group_protected_bot",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    in_memory=True
)


def load_videos():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def save_videos(videos):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(videos, f, ensure_ascii=False, indent=2)


def add_user_to_file(user_id: int) -> bool:
    existing = set()
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    uid = line.strip()
                    if uid:
                        existing.add(uid)
        except Exception:
            pass

    str_id = str(user_id)
    if str_id in existing:
        return False

    with open(USERS_FILE, "a", encoding="utf-8") as f:
        f.write(f"{str_id}\n")
    return True


async def sync_users_file_to_channel(client: Client):
    if not os.path.exists(USERS_FILE):
        return
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            count = sum(1 for line in f if line.strip())
        await client.edit_message_media(
            chat_id=LOG_CHANNEL,
            message_id=LOG_MESSAGE_ID,
            media=InputMediaDocument(
                media=USERS_FILE,
                caption=f"<b>👥 کۆی بەکارهێنەران: {count}</b>"
            )
        )
    except Exception:
        pass


stored_videos = load_videos()


def get_share_url():
    share_text = f"جۆینی ئەم گرووپە بکە:\n{GROUP_LINK}"
    return f"https://t.me/share/url?url={quote(GROUP_LINK, safe='')}&text={quote(share_text, safe='')}"


def get_start_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("/start", callback_data="trigger_start")]
    ])


def get_share_open_keyboard():
    share_url = get_share_url()
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("SHARE ON 3 GROUPS", url=share_url)],
        [InlineKeyboardButton("open 🎁", url=share_url)]
    ])


def get_video_nav_keyboard(index, total):
    prev_idx = (index - 1) % total
    next_idx = (index + 1) % total
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⬅️", callback_data=f"vid_{prev_idx}"),
            InlineKeyboardButton(f"{index + 1} / {total}", callback_data="vid_info"),
            InlineKeyboardButton("➡️", callback_data=f"vid_{next_idx}")
        ]
    ])


async def auto_delete_messages(client, chat_id, message_ids, delay=AUTO_DELETE_SECONDS):
    await asyncio.sleep(delay)
    try:
        await client.delete_messages(chat_id=chat_id, message_ids=message_ids)
    except Exception:
        pass


async def send_video_slide(client, chat_id, index=0):
    if not stored_videos:
        return

    total = len(stored_videos)
    safe_index = index % total
    target_video = stored_videos[safe_index]
    keyboard = get_video_nav_keyboard(safe_index, total)

    sent_video = await client.send_video(
        chat_id=chat_id,
        video=target_video["file_id"],
        caption=target_video["caption"] or f"<b>{safe_index + 1} / {total}</b>",
        reply_markup=keyboard,
        protect_content=True
    )
    asyncio.create_task(auto_delete_messages(client, chat_id, [sent_video.id], AUTO_DELETE_SECONDS))


async def send_share_open_card(client, chat_id):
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


async def process_user_start(client: Client, chat_id: int, user_id: int | None):
    if user_id is not None:
        added = add_user_to_file(user_id)
        if added:
            await sync_users_file_to_channel(client)

    if stored_videos:
        await send_video_slide(client, chat_id=chat_id, index=0)
    await send_share_open_card(client, chat_id)


@app.on_chat_join_request(filters.chat(GROUP_ID))
async def on_join_request(client, join_request):
    if not join_request.from_user:
        return
    try:
        await client.send_message(
            chat_id=join_request.from_user.id,
            text="<b>بۆ ڤیدیۆی بڵاش تکایە ئەمە داگرە</b>",
            reply_markup=get_start_keyboard(),
            protect_content=True
        )
    except Exception:
        pass


@app.on_callback_query(filters.regex("^trigger_start$"))
async def trigger_start_callback(client, callback_query):
    chat_id = callback_query.message.chat.id
    user_id = callback_query.from_user.id if callback_query.from_user else None
    await callback_query.answer("/start")
    await client.send_message(chat_id=chat_id, text="<b>/start</b>", protect_content=True)
    await process_user_start(client, chat_id=chat_id, user_id=user_id)


@app.on_callback_query(filters.regex("^vid_(\\d+)$"))
async def video_nav_callback(client, callback_query):
    if not stored_videos:
        await callback_query.answer()
        return

    index = int(callback_query.matches[0].group(1))
    total = len(stored_videos)
    safe_index = index % total
    target_video = stored_videos[safe_index]
    keyboard = get_video_nav_keyboard(safe_index, total)
    caption = target_video["caption"] or f"<b>{safe_index + 1} / {total}</b>"

    await callback_query.answer()
    try:
        await callback_query.message.edit_media(
            media=InputMediaVideo(media=target_video["file_id"], caption=caption),
            reply_markup=keyboard
        )
    except Exception:
        pass


@app.on_callback_query(filters.regex("^vid_info$"))
async def video_info_callback(client, callback_query):
    await callback_query.answer("بە ⬅️ و ➡️ ڤیدیۆکان بگۆڕە", show_alert=False)


@app.on_message(filters.command("del") & filters.private)
async def delete_video_cmd(client, message):
    if not message.from_user or message.from_user.id != ADMIN_ID:
        return
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.reply_text("<b>بەکارهێنان: /del ژمارە</b>", protect_content=True)
        return
    idx = int(parts[1]) - 1
    if idx < 0 or idx >= len(stored_videos):
        await message.reply_text("<b>❌ ئەم ژمارە ڤیدیۆیە بوونی نییە.</b>", protect_content=True)
        return
    stored_videos.pop(idx)
    save_videos(stored_videos)
    await message.reply_text(f"<b>🗑️ ڤیدیۆی ژمارە {idx + 1} سڕایەوە.</b>", protect_content=True)


@app.on_message(filters.command("clear_videos") & filters.private)
async def clear_videos_cmd(client, message):
    if not message.from_user or message.from_user.id != ADMIN_ID:
        return
    stored_videos.clear()
    save_videos(stored_videos)
    await message.reply_text("<b>🗑️ هەموو ڤیدیۆکان سڕدرانەوە.</b>", protect_content=True)


@app.on_message(filters.command("start") & filters.private)
async def start_cmd(client, message):
    user_id = message.from_user.id if message.from_user else None
    await process_user_start(client, chat_id=message.chat.id, user_id=user_id)


@app.on_message(filters.private & ~filters.command(["start", "del", "clear_videos"]))
async def handle_private_content(client, message):
    user_id = message.from_user.id if message.from_user else None
    if message.video and user_id == ADMIN_ID:
        stored_videos.append({
            "file_id": message.video.file_id,
            "caption": message.caption or f"<b>{len(stored_videos) + 1}</b>"
        })
        save_videos(stored_videos)
        await client.send_message(
            chat_id=message.chat.id,
            text=f"<b>✅ ڤیدیۆ زیاد کرا (کۆی گشتی: {len(stored_videos)}).</b>",
            protect_content=True
        )


app.run()
        
