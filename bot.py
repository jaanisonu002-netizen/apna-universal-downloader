import os
import asyncio
import tempfile
import hashlib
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
BASE_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
SECRET = hashlib.sha256(TOKEN.encode()).hexdigest()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Welcome to Apna Universal Downloader!\n\n"
        "Supported video ka link bhejo.\n"
        "Sirf wahi content download karein jiske liye permission ho. ❤️"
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

    msg = await update.message.reply_text("⏳ Download ho raha hai...")

    try:
        with tempfile.TemporaryDirectory() as folder:
            file_path = await asyncio.to_thread(
                download_video, url, folder
            )

            if file_path.stat().st_size > 49 * 1024 * 1024:
                raise Exception("File too large")

            await msg.edit_text("📤 Telegram par bhej raha hoon...")

            with open(file_path, "rb") as video:
                await update.message.reply_video(
                    video=video,
                    caption="❤️ Apna Universal Downloader"
                )

            await msg.delete()

    except Exception:
        await msg.edit_text(
            "❌ Download nahi ho paya. Link unsupported, "
            "restricted ya file bahut badi ho sakti hai."
        )

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link)
    )

    port = int(os.environ.get("PORT", "10000"))

    print("Apna Downloader webhook is starting...")

    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path=SECRET,
        webhook_url=f"{BASE_URL}/{SECRET}",
        secret_token=SECRET,
        drop_pending_updates=True
    )

if __name__ == "__main__":
    main()
