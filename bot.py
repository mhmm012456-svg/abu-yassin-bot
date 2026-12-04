import html
import os
import telebot
from telebot import types
from google import genai

TOKEN = os.environ.get("TOKEN", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

if not TOKEN or not GEMINI_API_KEY:
    raise ValueError("Missing TOKEN or GEMINI_API_KEY")

os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY

bot = telebot.TeleBot(TOKEN)
client = genai.Client(api_key=GEMINI_API_KEY)

ROLE = (
    "أنت مساعد بوت أبو ياسين للسيارات (استيراد، تصدير، بيع محلي، وعروض أسعار). "
    "رد بالعربية بوضوح واختصار بدون علامة (*). "
    "اسأل عن النواقص الخمسة: نوع المعاملة، نوع وموديل السيارة، المنشأ أو المدينة، بلد/ميناء الوصول، والكمية والميزانية والمدة."
)

B_IMP = "🚗 استيراد"
B_EXP = "🚢 تصدير"
B_DOM = "🏷️ بيع محلي"
B_QTE = "💰 عرض سعر"
B_HLP = "ℹ️ مساعدة"


def kb():
    m = types.ReplyKeyboardMarkup(resize_keyboard=True)
    m.row(B_IMP, B_EXP)
    m.row(B_DOM, B_QTE)
    m.row(B_HLP)
    return m


@bot.message_handler(commands=["start"])
def on_start(m):
    msg = (
        "🚘 <b>أهلاً بك في بوت أبو ياسين للسيارات</b>\n\n"
        "اختر من الأزرار بالأسفل أو اكتب طلبك مباشرة:"
    )
    bot.reply_to(m, msg, parse_mode="HTML", reply_markup=kb())


@bot.message_handler(func=lambda m: True)
def on_msg(m):
    t = (m.text or "").strip()
    if t == B_HLP:
        txt = (
            "📌 <b>طريقة الاستخدام:</b>\n"
            "• اختر <b>استيراد</b> أو <b>تصدير</b> أو <b>بيع محلي</b> أو <b>عرض سعر</b>.\n"
            "• أو اكتب تفاصيل السيارة والموديل والمنشأ/الوجهة أو المدينة والكمية والميزانية."
        )
        bot.reply_to(m, txt, parse_mode="HTML", reply_markup=kb())
        return

    prompt = f"طلب العميل ({t}): رحب به باختصار واطلب البيانات الخمسة (نوع المعاملة، النوع والموديل، المنشأ أو المدينة، الوجهة، الكمية والميزانية والمدة)."
    try:
        r = client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=prompt,
            config={"system_instruction": ROLE},
        )
        out = html.escape(r.text or "يرجى المحاولة مرة أخرى.")
        bot.reply_to(m, f"🔹 <b>أبو ياسين للسيارات</b>\n\n{out}", parse_mode="HTML", reply_markup=kb())
    except Exception as e:
        bot.reply_to(m, f"⚠️ خطأ: {html.escape(str(e))}", parse_mode="HTML", reply_markup=kb())


if __name__ == "__main__":
    print("Running...")
    bot.infinity_polling(none_stop=True, interval=1, timeout=30)
