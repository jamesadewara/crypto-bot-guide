import os
import httpx
from dotenv import load_dotenv
from logger import setup_logger

logger = setup_logger(__name__)
load_dotenv()

ETHERSCAN_API_KEY = os.getenv("ETHERSCAN_API_KEY")
ETHERSCAN_BASE = os.getenv("ETHERSCAN_BASE", "https://api.etherscan.io/v2/api")
COINGECKO_SIMPLE = os.getenv("COINGECKO_SIMPLE", "https://api.coingecko.com/api/v3/simple/price")

async def get_eth_balance_wei(address: str, chain_id: int = 1) -> int:
    params = {
        "chainid": chain_id,
        "module": "account",
        "action": "balance",
        "address": address,
        "tag": "latest",
        "apikey": ETHERSCAN_API_KEY,
    }
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.get(ETHERSCAN_BASE, params=params)
            r.raise_for_status()
            data = r.json()
        if data.get("status") != "1":
            raise ValueError(f"Etherscan error: {data.get('message')} - {data.get('result')}")
        wei = int(data.get("result", 0))
        logger.info(f"Fetched ETH balance for {address}")
        return wei
    except Exception as e:
        logger.error(f"Error fetching ETH balance: {e}")
        return 0

def wei_to_eth(wei: int) -> float:
    return wei / 10 ** 18

async def fetch_eth_usd_price() -> float:
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.get(COINGECKO_SIMPLE, params={"ids": "ethereum", "vs_currencies": "usd"})
            r.raise_for_status()
            j = r.json()
        price = float(j["ethereum"]["usd"])
        logger.info(f"Fetched ETH/USD price: ${price}")
        return price
    except Exception as e:
        logger.error(f"Error fetching ETH/USD price: {e}")
        return 0.0
