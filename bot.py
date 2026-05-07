import os
import re
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# المعلومات الأساسية
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', "8336879147:AAE-wHLGl3V6pQUt1cgpjl8v6_hTftd8P3s")
RENDER_API_KEY = os.environ.get('RENDER_API_KEY', "rnd_RHVZl1HccknTFLk1sM0TuG7e5p8s")
RENDER_OWNER_ID = os.environ.get('RENDER_OWNER_ID', "tea-d4tenmruibrs73ch4rcg")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """رسالة الترحيب"""
    welcome_text = (
        "🚀 **مرحباً بك في بوت مدير النشر الاحترافي!**\n\n"
        "أرسل لي رابط مستودع GitHub عام وسأقوم بنشره فوراً باستخدام تقنية Blueprints الموثوقة."
    )
    await update.message.reply_text(welcome_text, parse_mode='Markdown')

async def deploy_repo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """معالجة النشر باستخدام Blueprint"""
    github_url = update.message.text.strip()
    match = re.match(r'https://github.com/([a-zA-Z0-9_-]+)/([a-zA-Z0-9_-]+)', github_url)

    if not match:
        await update.message.reply_text("❌ يرجى إرسال رابط GitHub صالح.")
        return

    repo_name = match.group(2)
    await update.message.reply_text(f"⏳ جاري محاولة نشر `{repo_name}` عبر Render Blueprint...")

    headers = {
        "Authorization": f"Bearer {RENDER_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    # استخدام Blueprint هو الحل النهائي الذي يضمن قبول buildCommand
    payload = {
        "repo": github_url,
        "ownerId": RENDER_OWNER_ID,
        "name": f"deploy-{repo_name.lower()}-{os.urandom(2).hex()}"
    }

    try:
        # محاولة النشر عبر Blueprint (أكثر موثوقية)
        response = requests.post("https://api.render.com/v1/blueprints", headers=headers, json=payload)
        if response.status_code in [200, 201, 202]:
            await update.message.reply_text(
                f"✅ **تم بدء النشر بنجاح!**\n\n"
                f"لقد تم استخدام تقنية Blueprint لضمان قبول كافة الإعدادات.\n"
                f"🔗 [تابع التقدم في لوحة التحكم](https://dashboard.render.com/)",
                parse_mode='Markdown'
            )
        else:
            error_msg = response.json().get('message', 'خطأ غير معروف')
            await update.message.reply_text(f"⚠️ فشل النشر: `{error_msg}`")
    except Exception as e:
        await update.message.reply_text(f"❌ خطأ: `{str(e)}`")

def main() -> None:
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, deploy_repo))
    application.run_polling()

if __name__ == '__main__':
    main()
