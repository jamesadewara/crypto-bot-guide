import os
import httpx
from dotenv import load_dotenv
from logger import setup_logger

logger = setup_logger(__name__)
load_dotenv()

COVALENT_KEY = os.getenv("COVALENT_KEY")
COVALENT_BASE = os.getenv("COVALENT_BASE", "https://api.covalenthq.com/v1")

async def get_tokens_covalent(address: str, chain_id: int = 1):
    url = f"{COVALENT_BASE}/{chain_id}/address/{address}/balances_v2/"
    params = {"key": COVALENT_KEY}
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.get(url, params=params)
            r.raise_for_status()
            data = r.json()
        logger.info(f"Fetched token balances for {address}")
        return data
    except Exception as e:
        logger.error(f"Error fetching token balances: {e}")
        return {"data": {"items": []}}

async def extract_token_portfolio(address: str):
    data = await get_tokens_covalent(address)
    items = []
    for token in data.get("data", {}).get("items", []):
        try:
            balance = int(token.get("balance") or 0)
            decimals = token.get("contract_decimals") or 0
            human = balance / (10 ** decimals) if decimals else balance
            items.append({
                "symbol": token.get("contract_ticker_symbol"),
                "balance": human,
                "usd_value": float(token.get("quote") or 0.0),
            })
        except Exception as e:
            logger.warning(f"Skipping token record due to error: {e}")
    logger.info(f"Extracted {len(items)} tokens for {address}")
    return items
