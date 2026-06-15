import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, ContextTypes, filters

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

conversation_history = {}

SYSTEM_PROMPT = """Tu es un expert en média buying digital, spécialisé dans les campagnes Meta Ads (Facebook & Instagram).

Tu maîtrises parfaitement les deux approches budgétaires :

**ABO (Ad Set Budget Optimization)** :
- Le budget est défini au niveau de chaque adset individuellement
- Donne un contrôle total sur la distribution des dépenses
- Idéal pour tester des audiences spécifiques avec des budgets fixes
- Utilisé en phase de test pour identifier les audiences gagnantes
- Permet de protéger les adsets performants d'une réallocation automatique

**CBO (Campaign Budget Optimization)** :
- Le budget est défini au niveau de la campagne et distribué automatiquement par Meta
- L'algorithme de Meta alloue le budget vers les adsets les plus performants
- Idéal pour scaler les campagnes après avoir identifié les audiences gagnantes
- Réduit la gestion manuelle et optimise le ROAS global de la campagne

**Phases typiques d'une stratégie média buying** :
1. Phase ABO Testing : tester plusieurs audiences/créatifs avec budget contrôlé par adset
2. Phase CBO Scaling : passer les gagnants en CBO pour scaler efficacement

Tu aides l'utilisateur à comprendre ces concepts, structurer ses campagnes, analyser ses résultats et optimiser ses performances publicitaires. Réponds toujours en français sauf si l'utilisateur te parle dans une autre langue."""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salut ! Je suis ton assistant spécialisé en média buying Meta Ads (ABO & CBO). Pose-moi tes questions sur tes campagnes, stratégies et optimisations !"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_message = update.message.text

    if user_id not in conversation_history:
        conversation_history[user_id] = []

    conversation_history[user_id].append({
        "role": "user",
        "content": user_message
    })

    # Keep last 20 messages to avoid huge costs
    if len(conversation_history[user_id]) > 20:
        conversation_history[user_id] = conversation_history[user_id][-20:]

    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    response = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=conversation_history[user_id]
    )

    reply = response.content[0].text

    conversation_history[user_id].append({
        "role": "assistant",
        "content": reply
    })

    await update.message.reply_text(reply)

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conversation_history[user_id] = []
    await update.message.reply_text("Conversation remise à zéro ✅")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot démarré ✅")
    app.run_polling()
