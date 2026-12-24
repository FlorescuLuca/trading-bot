import argparse
import hashlib
import json
import os
import sqlite3

from dotenv import load_dotenv

from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, OrderType, TimeInForce
from alpaca.trading.requests import MarketOrderRequest
from alpaca.data.requests import StockLatestTradeRequest
from alpaca.data.historical import StockHistoricalDataClient

load_dotenv()

from config import ARTICLES_DB

def get_current_price(ticker):
    api_key = os.getenv("ALPACA_API_KEY")
    secret_key = os.getenv("ALPACA_SECRET_KEY")
    if not api_key or not secret_key:
        raise ValueError("ALPACA API KEY AND SECRET KEY MUST BE SET IN .env FILE")

    data_client = StockHistoricalDataClient(
        api_key,
        secret_key
    )
    request = StockLatestTradeRequest(
        symbol_or_symbols = ticker
    )
    result = data_client.get_stock_latest_trade(request)

    return result[ticker].price

def get_trading_client():
    api_key = os.getenv("ALPACA_API_KEY")
    secret_key = os.getenv("ALPACA_SECRET_KEY")
    if not api_key or not secret_key:
        raise ValueError("ALPACA API KEY AND SECRET KEY MUST BE SET IN .env FILE")

    trading_client = TradingClient(
        api_key,
        secret_key,
        paper = True
    )

    return trading_client

def buy_stock(ticker: str, quantity: int, trading_client):
    order_request = MarketOrderRequest(
        symbol = ticker,
        qty = quantity,
        side = OrderSide.BUY,
        time_in_force=TimeInForce.DAY
    )

    order = trading_client.submit_order(
        order_data = order_request
    )

    return order

def sell_stock(ticker: str, quantity: int, trading_client):
    order_request = MarketOrderRequest(
        symbol=ticker,
        qty=quantity,
        side=OrderSide.SELL,
        time_in_force=TimeInForce.DAY
    )

    order = trading_client.submit_order(
        order_data=order_request
    )

    return order

def execute_order(order_request):
    api_key = os.getenv("ALPACA_API_KEY")
    secret_key = os.getenv("ALPACA_SECRET_KEY")
    if not api_key or not secret_key:
        raise ValueError("ALPACA API KEY AND SECRET KEY MUST BE SET IN .env FILE")

    trading_client = TradingClient(
        api_key,
        secret_key,
        paper = True
    )
    action = order_request["action"]
    ticker = order_request["ticker"]
    quantity = order_request["quantity"]

    if action not in ("BUY", "SELL"):
        raise ValueError("Can only execute buy or sell orders")

    if action == "BUY": 
        order = buy_stock(ticker, quantity, trading_client)
    if action == "SELL":
        order = sell_stock(ticker, quantity, trading_client)

    return order.id
