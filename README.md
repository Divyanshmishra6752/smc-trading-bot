# SMC Trading Bot

An algorithmic trading research project built around **Smart Money Concepts (SMC)**, market structure analysis and liquidity-based trading signals.

The project explores how concepts from institutional price action can be translated into structured trading logic using Python.

## Overview

This bot is designed to analyse market behaviour using Smart Money Concepts and generate trading signals based on market structure, liquidity and related price-action conditions.

It also includes position-sizing logic and Telegram alert functionality.

## Key Features

- **Market Structure Analysis:** Identifies market structure conditions and potential structural changes.
- **Liquidity Analysis:** Analyses liquidity-related price levels and market behaviour.
- **Order Block Detection:** Implements order-block identification logic.
- **Signal Engine:** Combines analytical components to generate trading signals.
- **Position Sizing:** Includes position-sizing calculations to support risk-aware trade planning.
- **Trading Sessions:** Includes session-related functionality.
- **Telegram Alerts:** Sends trading notifications through Telegram.
- **Delta Exchange Integration:** Includes a client module for exchange communication.

## Technology Stack

- Python
- REST API integration
- Telegram Bot API
- Trading and price-action analysis

## Project Structure

```text
smc-trading-bot/
│
├── config.py
├── main.py
├── delta_client.py
├── market_structure.py
├── liquidity.py
├── order_blocks.py
├── position_sizing.py
├── sessions.py
├── signal_engine.py
├── telegram_alerts.py
├── requirement.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Divyanshmishra6752/smc-trading-bot.git
cd smc-trading-bot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirement.txt
```

### 4. Configure API credentials

Configure the required exchange and Telegram credentials in the configuration module.

**Important:** Keep API keys and tokens private. Do not upload credentials to GitHub.

### 5. Run the bot

```bash
python main.py
```

## Risk Management

The project includes position-sizing functionality as part of its trading workflow.

Trading signals and automated analysis do not guarantee profitable outcomes. Proper risk controls and independent testing are essential before considering live deployment.

## Disclaimer

This project is developed for educational and research purposes. It is not financial advice and does not guarantee trading performance or returns.

Use appropriate risk management and test the system in a controlled environment before using it with real capital.
