import random
import logging
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Logging setup
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

TOKEN = "8713961102:AAEjjLuLvXbea4xN3e7cbbxLQY1Ixddx0a8"

# 1. DATABASE WITH KAZAKH TRANSLATIONS
WORDS_DB = [
    {"word": "Environment", "phon": "[ɪnˈvaɪrənmənt]", "trans": "Қоршаған орта", "def": "The surroundings in which a person lives.", "ex": "We must protect our environment."},
    {"word": "Sustainable", "phon": "[səˈsteɪnəbl]", "trans": "Тұрақты", "def": "Able to continue for a long time without harming the nature.", "ex": "Solar energy is sustainable."},
    {"word": "Independent", "phon": "[ˌɪndɪˈpendənt]", "trans": "Тәуелсіз", "def": "Not controlled by others.", "ex": "Kazakhstan is an independent country."},
    {"word": "Significant", "phon": "[sɪɡˈnɪfɪkənt]", "trans": "Маңызды", "def": "Having a great meaning or importance.", "ex": "A significant discovery in science."},
    {"word": "Opportunity", "phon": "[ˌɒpəˈtjuːnəti]", "trans": "Мүмкіндік", "def": "A set of circumstances that makes it possible to do something.", "ex": "A great opportunity to travel abroad."},
    {"word": "Artificial", "phon": "[ˌɑːtɪˈfɪʃl]", "trans": "Жасанды", "def": "Not natural, made by humans.", "ex": "Artificial intelligence is developing fast."},
    {"word": "Consequence", "phon": "[ˈkɒnsɪkwəns]", "trans": "Салдар", "def": "A result or effect of an action.", "ex": "Pollution has bad consequences for health."},
    {"word": "Knowledge", "phon": "[ˈnɒlɪdʒ]", "trans": "Білім", "def": "Information and facts gained through experience.", "ex": "Knowledge is power."},
    {"word": "Appropriate", "phon": "[əˈprəʊpriət]", "trans": "Сәйкес / Лайықты", "def": "Proper or suitable for the situation.", "ex": "Please wear appropriate clothes for school."},
    {"word": "Challenge", "phon": "[ˈtʃælɪndʒ]", "trans": "Сынақ / Қиындық", "def": "Something that tests your ability.", "ex": "Learning a new language is a challenge."}
]

QUIZ_DB = [
    {"q": "What is the synonym of 'Huge'?", "o": ["A) Tiny", "B) Enormous", "C) Small"], "a": "B", "exp": "Enormous and Huge both mean extremely large (өте үлкен)."},
    {"q": "Antonym of 'Success'?", "o": ["A) Failure", "B) Victory", "C) Win"], "a": "A", "exp": "Failure is the opposite of achieving success (сәтсіздік)."},
    {"q": "Which word means 'Very Old'?", "o": ["A) Modern", "B) Ancient", "C) New"], "a": "B", "exp": "Ancient refers to thousands of years ago (көне/ежелгі)."},
    {"q": "A person who studies at school is a...", "o": ["A) Teacher", "B) Doctor", "C) Student"], "a": "C", "exp": "A student is a person who attends school (оқушы)."},
    {"q": "What is the synonym of 'Begin'?", "o": ["A) Finish", "B) Start", "C) End"], "a": "B", "exp": "To start and to begin mean the same thing (бастау)."}
]

MENU = ReplyKeyboardMarkup([["Learn Words 📚", "Quiz 🧠"], ["Sentence ✍️", "Game 🎮"]], resize_keyboard=True)

def get_unique_item(context, db, key):
    used_key = f"used_{key}"
    if used_key not in context.user_data or len(context.user_data[used_key]) >= len(db):
        context.user_data[used_key] = []
    available = [i for i in range(len(db)) if i not in context.user_data[used_key]]
    idx = random.choice(available)
    context.user_data[used_key].append(idx)
    return db[idx]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "👋 Welcome to your English AI Tutor!\n\nI will help you learn vocabulary and grammar. "
        "Every task is unique.",
        reply_markup=MENU
    )

async def handle_logic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    state = context.user_data.get("state")

    if text == "Learn Words 📚":
        context.user_data["state"] = None
        w = get_unique_item(context, WORDS_DB, "words")
        msg = (f"📚 *Word:* {w['word']}\n"
               f"🔊 *{w['phon']}*\n"
               f"🇰🇿 *Аударма:* {w['trans']}\n"
               f"📖 *Def:* {w['def']}\n"
               f"📝 *Ex:* _{w['ex']}_")
        await update.message.reply_text(msg, parse_mode="Markdown")
        return

    elif text == "Quiz 🧠":
        q = get_unique_item(context, QUIZ_DB, "quiz")
        context.user_data.update({"state": "QUIZ", "ans": q["a"], "exp": q["exp"]})
        await update.message.reply_text(f"🧠 *Quiz Time!*\n\n{q['q']}\n\n" + "\n".join(q["o"]), parse_mode="Markdown")
        return

    elif text == "Game 🎮":
        word_obj = get_unique_item(context, WORDS_DB, "words")
        word = word_obj["word"].upper()
        shuffled = "".join(random.sample(word, len(word)))
        context.user_data.update({"state": "GAME", "ans": word})
        await update.message.reply_text(f"🎮 *Unscramble the word:* {shuffled}")
        return

    elif text == "Sentence ✍️":
        w = get_unique_item(context, WORDS_DB, "words")["word"]
        context.user_data.update({"state": "SENTENCE", "target": w})
        await update.message.reply_text(f"✍️ *Task:* Write a full sentence using the word: *{w}*", parse_mode="Markdown")
        return

    # Answer handling logic remains the same
    if state == "QUIZ":
        if text.upper().startswith(context.user_data.get("ans")):
            await update.message.reply_text("✅ *Correct!* You are a genius!", parse_mode="Markdown")
        else:
            await update.message.reply_text(f"❌ *Not quite.*\n\n*Correct answer:* {context.user_data.get('ans')}\n💡 *Explanation:* {context.user_data.get('exp')}", parse_mode="Markdown")
        context.user_data["state"] = None

    elif state == "GAME":
        if text.strip().upper() == context.user_data.get("ans"):
            await update.message.reply_text("🎯 *Perfect!* ✅", parse_mode="Markdown")
        else:
            await update.message.reply_text(f"❌ *Incorrect.* The word was: {context.user_data.get('ans')}", parse_mode="Markdown")
        context.user_data["state"] = None

    elif state == "SENTENCE":
        target = context.user_data.get("target").lower()
        if target in text.lower() and len(text.split()) >= 3:
            await update.message.reply_text("🌟 *Great sentence!* ✅", parse_mode="Markdown")
        else:
            await update.message.reply_text(f"⚠️ *Try again!* Use '{target}' in a sentence.", parse_mode="Markdown")
        context.user_data["state"] = None

if __name__ == '__main__':
    app = ApplicationBuilder().token("8713961102:AAEJjLuLvXbea4xN3e7cbbxLQYlIxddxOa8").build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_logic))
    app.run_polling()