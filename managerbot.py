from telegram import Update, ChatPermissions
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

import json
import re
from difflib import SequenceMatcher

# ================= CONFIG =================
TOKEN = "8498247486:AAHcfiggrD1S38tm8LF7VvrxBE837tdKaiE"
OWNER_ID = 8786573058

bad_words_file = "bad_words.json"

bad_words = [
    "mc","bc","bkl","bsdk",
    "madarchod","maderchod","bhenchod","behenchod",
    "chutiya","chut","chutiye",
    "lund","loda","lauda","lawda",
    "gaand","gand","gandu",
    "randi","rand",
    "harami",
    "fuck","bitch","shit"
]

# ================= LOAD =================
def load_bad_words():
    global bad_words
    try:
        with open(bad_words_file, "r") as f:
            bad_words = json.load(f)
    except:
        pass

def save_bad_words():
    with open(bad_words_file, "w") as f:
        json.dump(bad_words, f)

load_bad_words()

# ================= CLEAN =================
def clean_text(text):
    text = text.lower()
    replacements = {
        "@": "a","4": "a",
        "0": "o",
        "1": "i","!": "i",
        "$": "s","5": "s",
        "3": "e","+": "t"
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    text = re.sub(r'[^a-z]', '', text)
    return text

def is_similar(a, b):
    return SequenceMatcher(None, a, b).ratio() > 0.75

# ================= ADMIN =================
async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    member = await context.bot.get_chat_member(update.effective_chat.id, update.effective_user.id)
    return member.status in ["administrator","creator"] or update.effective_user.id == OWNER_ID

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text("🔥 PRO Manager Bot Active")

    await context.bot.send_message(
        OWNER_ID,
        f"📥 New Start\n👤 {user.first_name}\n🔗 @{user.username}\n🆔 {user.id}"
    )

# ================ HELP =================
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("ANY PROBLEM CONTACT - HARSHA(@HARSHA_CODES)")

# ================= INFO =================
async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.reply_to_message:
        user = update.message.reply_to_message.from_user
        if user.id == OWNER_ID:
            return await update.message.reply_text("🔒 Owner Protection")
    else:
        user = update.effective_user

    username = f"@{user.username}" if user.username else "No Username"

    await update.message.reply_text(
        f"👤 {user.first_name}\n🔗 {username}\n🆔 {user.id}"
    )

# ================= UNMUTE =================
async def unmute_user(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    await context.bot.restrict_chat_member(
        job.chat_id,
        job.data,
        permissions=ChatPermissions(can_send_messages=True)
    )

# ================= MUTE =================
async def mute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not update.message.reply_to_message:
        return await update.message.reply_text("Reply to user")

    user = update.message.reply_to_message.from_user

    if user.id == OWNER_ID:
        return await update.message.reply_text("🔒 Owner Protection")

    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        user.id,
        permissions=ChatPermissions(can_send_messages=False)
    )

    await update.message.reply_text("🔇 Muted")

# ================= UNMUTE CMD =================
async def unmute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not update.message.reply_to_message:
        return await update.message.reply_text("Reply to user")

    user = update.message.reply_to_message.from_user.id

    await context.bot.restrict_chat_member(
        update.effective_chat.id,
        user,
        permissions=ChatPermissions(can_send_messages=True)
    )

    await update.message.reply_text("🔊 Unmuted")

# ================= BAN =================
async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not update.message.reply_to_message:
        return await update.message.reply_text("Reply to user")

    user = update.message.reply_to_message.from_user

    if user.id == OWNER_ID:
        return await update.message.reply_text("🔒 Owner Protection")

    await context.bot.ban_chat_member(update.effective_chat.id, user.id)
    await update.message.reply_text("🚫 Banned")

# ================= UNBAN =================
async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    if not update.message.reply_to_message:
        return await update.message.reply_text("Reply to user")

    user = update.message.reply_to_message.from_user.id
    await context.bot.unban_chat_member(update.effective_chat.id, user)
    await update.message.reply_text("🔓 Unbanned")

# ================= ADD BAD WORD =================
async def add_badword(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context): return
    try:
        word = context.args[0].lower()
        bad_words.append(word)
        save_bad_words()
        await update.message.reply_text("✅ Added")
    except:
        await update.message.reply_text("Usage: /addbadword word")

# ================= MESSAGE FILTER =================
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.text: return

    user = msg.from_user
    text = msg.text.lower()
    cleaned = clean_text(text)

    # help
    if text.strip() == "help":
        await msg.reply_text("ANY PROBLEM CONTACT - HARSHA(@HARSHA_CODES)")
        return

    member = await context.bot.get_chat_member(msg.chat_id, user.id)
    if member.status in ["administrator","creator"]:
        return

    for word in bad_words:
        if word in cleaned or any(
            is_similar(cleaned[i:i+len(word)], word)
            for i in range(len(cleaned)-len(word)+1)
        ):
            await msg.delete()

            await context.bot.restrict_chat_member(
                msg.chat_id,
                user.id,
                permissions=ChatPermissions(can_send_messages=False)
            )

            context.job_queue.run_once(
                unmute_user,
                600,
                chat_id=msg.chat_id,
                data=user.id
            )

            await context.bot.send_message(
                msg.chat_id,
                f"🚫 {user.first_name} muted (10 min)"
            )
            return

# ================= APP =================
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("info", info))
app.add_handler(CommandHandler("addbadword", add_badword))

app.add_handler(CommandHandler("mute", mute))
app.add_handler(CommandHandler("help", help_cmd))
app.add_handler(CommandHandler("unmute", unmute))
app.add_handler(CommandHandler("ban", ban))
app.add_handler(CommandHandler("unban", unban))

app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))

print("🔥 FINAL PRO BOT RUNNING...")
app.run_polling(timeout=30)
