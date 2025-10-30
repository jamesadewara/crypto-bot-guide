# 💰 crypto-bot-guide

> A Telegram bot that shows your **crypto holdings** with **AI-powered insights** using LangChain + Gemini.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Telegram Bot](https://img.shields.io/badge/Telegram-Bot-blue?logo=telegram)
![License](https://img.shields.io/badge/License-MIT-green)
![Database](https://img.shields.io/badge/Database-MongoDB-success?logo=mongodb)

---

## 🚀 Overview

**crypto-bot-guide** is a smart Telegram bot that lets users:
- 🔍 Check their **ETH balance** and **token holdings** via wallet address.  
- 💸 Estimate **profit/loss** using Etherscan data.  
- 🤖 Get **AI-powered portfolio insights** using **Gemini + LangChain** (e.g., “Your portfolio is 70% DeFi tokens”).  
- 💬 Chat with AI about token behaviors and wallet composition.

Built with an **async-first** architecture using:
- `python-telegram-bot`  
- `httpx`  
- `langchain` + `google-generativeai`  
- `mongodb`  
- `python-dotenv`  
- MarkdownV2 for rich Telegram UI  

---

## 🧠 Features

✅ View live **ETH balances**  
✅ Display **token holdings** with USD values  
✅ AI **insight analysis** for wallet composition  
✅ `/analyze` command to chat with AI about your portfolio  
✅ Modular structure for scalability  
✅ Logging for debugging and performance tracking  
✅ MongoDB storage for user and query history  

---

## 🏗️ Tech Stack

| Component | Technology |
|------------|-------------|
| **Bot Framework** | [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) |
| **API Calls** | [httpx](https://www.python-httpx.org/) |
| **AI Engine** | [LangChain](https://www.langchain.com/) + [Gemini](https://ai.google.dev/) |
| **Database** | MongoDB |
| **Environment Management** | python-dotenv |
| **Logging** | Python logging module |
| **Formatting** | Telegram MarkdownV2 |

---

## 🧩 Project Structure

```

crypto-bot-guide/
├── bot.py                # Telegram bot logic
├── etherscan_service.py  # Etherscan + token data fetch
├── ai_service.py         # Gemini AI (LangChain) logic
├── db_service.py         # MongoDB connection & helpers
├── main.py               # Entry point
├── .env.example          # Sample environment variables
├── requirements.txt      # Dependencies
└── README.md             # Project documentation

````

---

## ⚙️ Setup Guide

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/jamesadewara/crypto-bot-guide.git
cd crypto-bot-guide
````

### 2️⃣ Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate     # Linux/Mac
venv\Scripts\activate        # Windows
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Set Up Environment Variables

Create a `.env` file and add:

```
GOOGLE_API_KEY=
TELEGRAM_TOKEN=7693515289:AAERemvo5sOJ7EGq5FhydeaQbzfAVP8JpFA
TELEGRAM_BOT_URL=https://t.me/crypto_bot_guide_bot
MONGO_URI=mongodb://localhost:27017
MONGO_DBNAME=crypto_bot_guide
ETHERSCAN_API_KEY=
ETHERSCAN_BASE=https://api.etherscan.io/v2/api
COINGECKO_SIMPLE=https://api.coingecko.com/api/v3/simple/price
COVALENT_KEY=
COVALENT_BASE=https://api.covalenthq.com/v1
```

---

## 🧠 Usage

Run the bot locally:

```bash
python main.py
```

Open Telegram → search your bot → type:

```
/start
```

Try sending:

```
0xABC123...your_wallet_address
```

…and see your live ETH and token holdings.

You can also type:

```
/analyze
```

…to chat with Gemini about your wallet insights.

---

## 🧾 Example Output (MarkdownV2 UI)

```
💼 *Wallet Summary*
━━━━━━━━━━━━━━━
💰 *ETH Balance:* 3.42 ETH ($6,512)
📊 *Top Tokens:*
1️⃣ USDC — $2,010
2️⃣ UNI — $1,320
3️⃣ DAI — $740

🧠 *AI Insight:*
Your portfolio is 65% stablecoins and 35% DeFi tokens — low volatility, medium growth potential.
```

---

## 🧰 Logging

Logs are saved automatically in `logs/bot.log`
You can adjust levels (`INFO`, `DEBUG`, `ERROR`) in `main.py`.

Example log entry:

```
[2025-10-30 13:10:42] INFO - User 123456 requested wallet analysis: 0xabc123...
```

## 🧑‍💻 Author

**James Adewara**
Backend | AI | Web3 & Web | Mobile Developer | Aspiring Cloud Engr.
💬 [LinkedIn](https://www.linkedin.com/in/james-adewara-b0b955290) · [Telegram](https://t.me/@jamesaiceo) · [GitHub](https://github.com/jamesadewara)

---

## 🪪 License

This project is licensed under the **MIT License** — feel free to fork and improve it.