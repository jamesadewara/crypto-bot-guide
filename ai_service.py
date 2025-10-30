import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from logger import setup_logger
from chart_helpers import generate_portfolio_chart

load_dotenv()
logger = setup_logger(__name__)

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

def get_model():
    logger.info("Initializing ChatGoogleGenerativeAI model for Gemini/Google GenAI")
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GOOGLE_API_KEY,
        temperature=0.7,
    )

async def analyze_wallet_with_ai(address: str, eth: float, eth_usd: float, tokens: list):
    model = get_model()

    top_tokens = tokens[:10]
    token_usd_map = {
        t['symbol']: t['usd_value']
        for t in top_tokens
        if t.get('symbol') and t['usd_value'] > 0.0
    }

    tokens_summary_str = "\n".join(
        f"{t['symbol']:<6} | {t['balance']:>10.4f} | ${t['usd_value']:>12,.2f}"
        for t in top_tokens
    )

    prompt_template = ChatPromptTemplate.from_messages([
        ("system", "You are a crypto-portfolio analyst giving concise, clear insights."),
        ("human", (
            f"Address: {address}\n"
            f"ETH: {eth:.6f} (~${eth_usd:,.2f})\n"
            f"Top Tokens:\n{tokens_summary_str}\n\n"
            "Provide:\n"
            "- A short summary (one paragraph)\n"
            "- 3 bullet-point insights (composition, risk, diversification)\n"
            "- 2 actionable suggestions for the user\n"
            "Use simple language."
        ))
    ])

    formatted = prompt_template.format()

    text_response = "⚠️ AI analysis unavailable."
    try:
        ai_msg = model.invoke(formatted)
        text_response = ai_msg.content if hasattr(ai_msg, "content") else str(ai_msg)
        logger.info("AI analysis completed successfully.")
    except Exception as e:
        logger.error(f"AI analysis failed: {e}")

    chart_img = generate_portfolio_chart(top_tokens)  # Note: pass tokens list

    return {
        "text": text_response.strip(),
        "table_str": tokens_summary_str,
        "chart_img": chart_img
    }
