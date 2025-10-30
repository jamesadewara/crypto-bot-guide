import os
import re
import asyncio
from dotenv import load_dotenv
from telegram import Update, InputFile
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from telegram.helpers import escape_markdown
from logger import setup_logger

from etherscan_service import get_eth_balance_wei, wei_to_eth, fetch_eth_usd_price
from token_service import extract_token_portfolio
from ai_service import analyze_wallet_with_ai
from chart_helpers import generate_portfolio_chart
from db import save_query, get_recent_queries

load_dotenv()
logger = setup_logger(__name__)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

ETH_ADDR_RE = re.compile(r"^0x[a-fA-F0-9]{40}$")

def escape_md_v2(text: str) -> str:
    # Utility to escape for MarkdownV2
    special_chars = r'_*\[\]()~`>#+\-=|{}.!'
    return re.sub(f'([{re.escape(special_chars)}])', r'\\\1', text)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    logger.info(f"/start command by {user_id}")
    await update.message.reply_text(
        "👋 Welcome! Send an Ethereum address (0x...) to view your live portfolio stats.\nUse /analyze <address> for AI insights."
    )

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    logger.info(f"/help command by {user_id}")
    await update.message.reply_text(
        "/start – start\n/analyze <address> – AI insights\n/history – view your recent wallet queries"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    text = update.message.text.strip()

    if not ETH_ADDR_RE.match(text):
        logger.warning(f"Invalid address from {user_id}: {text}")
        await update.message.reply_text("❌ Please send a valid Ethereum address (0x…40 hex chars).")
        return

    address = text
    logger.info(f"Fetching portfolio for {user_id}: {address}")
    status_msg = await update.message.reply_text("🔄 Fetching your portfolio… please wait.")

    try:
        wei = await get_eth_balance_wei(address)
        eth = wei_to_eth(wei)
        eth_usd_price = await fetch_eth_usd_price()
        eth_usd = eth * eth_usd_price
        tokens = await extract_token_portfolio(address)

        md_text = await format_portfolio_md(address, eth, eth_usd, tokens)
        await save_query(user_id, address, md_text)

        await status_msg.edit_text(md_text, parse_mode=ParseMode.MARKDOWN_V2)
        logger.info(f"Portfolio sent for {address}")
    except Exception as e:
        logger.error(f"Error in handle_message: {e}")
        await status_msg.edit_text("⚠️ Something went wrong fetching data.")

async def format_portfolio_md(address: str, eth: float, eth_usd: float, tokens: list) -> str:
    safe_address = escape_md_v2(address)
    lines = [
        f"*Address:* `{safe_address}`",
        f"*ETH:* `{eth:.6f}` (~`${eth_usd:,.2f}`)",
        "",
        "*Top Tokens:*"
    ]
    for t in tokens[:8]:
        sym = escape_md_v2(str(t.get("symbol") or "UNK"))
        bal = t.get("balance", 0.0)
        usd = t.get("usd_value", 0.0)
        lines.append(f"`{sym}` — `{bal:.4f}` (~`${usd:,.2f}`)")
    total_usd = eth_usd + sum(t.get("usd_value", 0.0) for t in tokens)
    lines.append(f"\n*Total Portfolio Value:* `${total_usd:,.2f}`")
    return "\n".join(lines)

async def analyze_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    args = context.args
    if not args:
        await update.message.reply_text("Usage: /analyze <0x…address>")
        return
    address = args[0]
    if not ETH_ADDR_RE.match(address):
        await update.message.reply_text("Invalid address format.")
        return

    logger.info(f"Running AI analysis for {user_id} on {address}")
    status_msg = await update.message.reply_text("🔍 Analyzing your wallet… please wait.")

    try:
        wei = await get_eth_balance_wei(address)
        eth = wei_to_eth(wei)
        eth_usd_price = await fetch_eth_usd_price()
        eth_usd = eth * eth_usd_price
        tokens = await extract_token_portfolio(address)

        result = await analyze_wallet_with_ai(address, eth, eth_usd, tokens)
        text_resp = result["text"]
        table_str = result["table_str"]
        chart_img = result["chart_img"]

        # Send chart image if available
        if chart_img:
            from io import BytesIO
            buf = BytesIO(chart_img.read() if hasattr(chart_img, "read") else chart_img)
            buf.seek(0)
            await update.message.reply_photo(photo=buf, caption="📈 Portfolio breakdown")

        # Escape text response
        escaped_resp = escape_md_v2(text_resp)
        await update.message.reply_markdown_v2(f"*📊 Wallet AI Analysis*\n\n{escaped_resp}")

        # Send table block
        escaped_table = escape_md_v2(table_str)
        table_block = "```Symbol | Balance     | USD Value\n" + escaped_table + "```"
        await update.message.reply_markdown_v2(table_block)

        await save_query(user_id, address, text_resp)
        logger.info("AI analysis sent.")
        await status_msg.delete()
    except Exception as e:
        logger.error(f"Error running analysis: {e}")
        await status_msg.edit_text("⚠️ AI analysis failed, please retry later.")

async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    docs = await get_recent_queries(user_id)
    if not docs:
        await update.message.reply_text("No recent queries yet.")
        return
    logger.info(f"History requested by {user_id}")
    lines = []
    for d in docs:
        addr = escape_md_v2(d["address"])
        created = d["created_at"].strftime("%Y-%m-%d %H:%M")
        lines.append(f"`{addr}` — {created}")
    await update.message.reply_markdown_v2("\n".join(lines))

def build_app():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("analyze", analyze_command))
    app.add_handler(CommandHandler("history", history_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    return app
