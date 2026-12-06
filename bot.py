import os
import asyncio
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.environ["BOT_TOKEN"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to Apna Universal Downloader!\n\n"
        "Video link bhejo, main download karne ki koshish karunga.\n\n"
        "Supported websites only. ❤️"
    )

def download_video(url, folder):
    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": str(Path(folder) / "video.%(ext)s"),
        "noplaylist": True,
        "max_filesize": 49 * 1024 * 1024,
        "merge_output_format": "mp4",
        "quiet": True
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])

    files = list(Path(folder).glob("video.*"))
    if not files:
        raise Exception("Video file nahi mila")

    return files[0]

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        await update.message.reply_text("Sahi video link bhejo.")
        return

    msg = await update.message.reply_text("⏳ Video download ho raha hai...")

    try:
        with tempfile.TemporaryDirectory() as folder:
            file_path = await asyncio.to_thread(
                download_video, url, folder
            )

            await msg.edit_text("📤 Telegram par bhej raha hoon...")

            with open(file_path, "rb") as video:
                await update.message.reply_video(
                    video=video,
                    caption="❤️ Downloaded by Apna Downloader"
                )

            await msg.delete()

    except Exception:
        await msg.edit_text(
            "❌ Download nahi ho paya.\n"
            "Website unsupported, restricted ya video bahut bada ho sakta hai."
        )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link)
    )
    print("Apna Downloader is running!")
    app.run_polling()

if __name__ == "__main__":
    main()
