from datetime import datetime, timezone

import risk_config

def reject(reason):
    return {
        "status": "REJECTED",
        "reason": reason,
        "quantity": 0
    }

def evaluate_trade(prediction, created_at, trading_client, current_price):
    account = trading_client.get_account()
    action = prediction["signal"]["action"]
    confidence = prediction["signal"]["confidence"]

    if action in ("HOLD", "NO_TRADE"):
        return reject("No order required")

    if action not in ("BUY", "SELL"):
        return reject("Invalid action")

    if confidence < risk_config.MIN_CONFIDENCE:
        return reject("Confidence too low")

    equity = float(account.equity)
    buying_power = float(account.buying_power)

    age_hours = (
        datetime.now(timezone.utc) -
        created_at.astimezone(timezone.utc)
    ).total_seconds() / 3600

    if age_hours < 0 or age_hours > risk_config.MAX_SIGNAL_AGE_HOURS:
        return reject("Signal expired")

    daily_start_equity = float(account.last_equity)

    daily_loss = (
        daily_start_equity - equity
    ) / daily_start_equity

    if action == "BUY":

        if daily_loss >= risk_config.MAX_DAILY_LOSS_PCT:
            return reject("Daily loss limit reached")

        positions = trading_client.get_all_positions()

        current_position = next(
            (p for p in positions if p.symbol == prediction["ticker"]),
            None
        )

        current_qty = (
            float(current_position.qty)
            if current_position else 0
        )

        if current_qty < 0:
            return reject("Existing short position detected")

        if current_qty == 0 and len(positions) >= risk_config.MAX_OPEN_POSITIONS:
            return reject("Maximum open positions reached")

        invested_value = sum(
            float(p.market_value) for p in positions
        )

        max_position_value = equity * risk_config.MAX_POSITION_PCT
        max_portfolio_value = equity * risk_config.MAX_PORTFOLIO_EXPOSURE_PCT

        available_position = (
            max_position_value - current_qty * current_price
        )

        available_portfolio = max_portfolio_value - invested_value

        allowed_value = min(
            available_position,
            available_portfolio,
            buying_power
        )

        quantity = int(allowed_value / current_price)

        if quantity <= 0:
            return reject("Position or portfolio limit reached")

        return {
            "status": "APPROVED",
            "action": "BUY",
            "ticker": prediction["ticker"],
            "quantity": quantity,
            "reason": "BUY approved"
        }

    if action == "SELL":

        positions = trading_client.get_all_positions()

        current_position = next(
            (p for p in positions if p.symbol == prediction["ticker"]),
            None
        )

        if current_position is None:
            return reject("No existing position to sell")

        current_qty = float(current_position.qty)

        if current_qty <= 0:
            return reject("No long position to close")

        return {
            "status": "APPROVED",
            "action": "SELL",
            "ticker": prediction["ticker"],
            "quantity": current_qty,
            "reason": "SELL approved"
        }
