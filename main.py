import os
import sys

# Ensure vendor directory is on sys.path so makefun_bot can be imported
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot

# Module-level deterministic tracking dictionaries and sets
FIRST_PRICE = {}      # mint -> float (first observed price: virtual quote / virtual token)
FIRST_SLOT = {}       # mint -> int (slot first seen)
BOUGHT_MINTS = set()  # mints we have ever bought (never rebuy)
HELD_SINCE_SLOT = {}  # mint -> int (slot position was first observed in account)


def on_batch(state, batch):
    """Deterministic momentum trading strategy per batch with robust pending-order safeguards."""
    orders = []

    # 1. Update first observed prices and slots for any curves seen in state.curves
    for mint, curve in state.curves.items():
        if mint not in FIRST_SLOT:
            FIRST_SLOT[mint] = curve.reserves_slot if curve.reserves_slot is not None else state.slot
        if mint not in FIRST_PRICE:
            if curve.virtual_token_reserves > 0:
                FIRST_PRICE[mint] = curve.virtual_quote_reserves / curve.virtual_token_reserves

    # 2. Track held positions timing
    current_positions = set(state.positions.keys())
    for mint in current_positions:
        if mint not in HELD_SINCE_SLOT:
            HELD_SINCE_SLOT[mint] = state.slot
    # Clean up positions no longer held
    for mint in list(HELD_SINCE_SLOT.keys()):
        if mint not in current_positions:
            HELD_SINCE_SLOT.pop(mint, None)

    # Collect all mints with pending orders in flight to prevent duplicate orders
    pending_mints = {p.order["mint"] for p in state.pending.values()}

    # 3. SELL LOGIC: evaluate held positions
    max_batch_orders = state.hello["caps"]["max_orders_per_batch"]
    for mint, pos in state.positions.items():
        if len(orders) >= max_batch_orders:
            break
        # Safeguard: never send a second sell order for a mint with a pending order
        if mint in pending_mints:
            continue

        curve = state.curves.get(mint)
        current_val = pos.cost_lamports  # fallback
        if curve and curve.virtual_token_reserves > 0:
            current_val = pos.token_amount * curve.virtual_quote_reserves // curve.virtual_token_reserves

        cost = pos.cost_lamports
        held_slots = state.slot - HELD_SINCE_SLOT.get(mint, state.slot)

        should_sell = False
        if current_val >= int(1.25 * cost):
            should_sell = True  # Take profit (+25%)
        elif current_val <= int(0.82 * cost):
            should_sell = True  # Stop loss (-18%)
        elif held_slots > 1500:
            should_sell = True  # Timeout (>1500 slots)

        if should_sell:
            orders.append({
                "side": "sell",
                "mint": mint,
                "token_amount": pos.token_amount,
                "max_slippage_bps": 3000,
            })
            pending_mints.add(mint)

    # 4. BUY LOGIC: consider curves in insertion order
    committed_count = state.committed_position_count()
    free_cash = state.free_cash_lamports()
    tx_fee = state.tx_fee_lamports()
    max_positions = state.hello["caps"]["max_open_positions"]

    for mint, curve in state.curves.items():
        if len(orders) >= max_batch_orders:
            break
        if committed_count >= max_positions:
            break
        if curve.complete:
            continue
        if mint in BOUGHT_MINTS:
            continue
        if mint in state.positions:
            continue
        # Safeguard: never buy a mint with any pending order in flight
        if mint in pending_mints:
            continue

        # Criteria checks
        if curve.trades < 3:
            continue
        if curve.real_quote_reserves < 1_200_000_000:  # 1.2 SOL
            continue

        # Price momentum check
        first_p = FIRST_PRICE.get(mint)
        if not first_p or first_p <= 0:
            continue
        if curve.virtual_token_reserves <= 0:
            continue
        curr_p = curve.virtual_quote_reserves / curve.virtual_token_reserves
        if curr_p < 1.05 * first_p:
            continue  # Must be at least 5% above first observed price

        # Coin age check
        if curve.created_slot is not None:
            age = state.slot - curve.created_slot
            if age > 9000:
                continue

        # Buy size calculation
        max_buy = state.max_buy_lamports(mint)
        amt = min(max_buy, 50_000_000)  # capped at 0.05 SOL
        if amt < 12_000_000:  # at least 0.012 SOL
            continue

        # Cash & fee check
        total_cost = amt + tx_fee
        if free_cash < total_cost:
            continue

        # Place buy order
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": amt,
            "max_slippage_bps": 1500,
        })
        BOUGHT_MINTS.add(mint)
        pending_mints.add(mint)
        committed_count += 1
        free_cash -= total_cost

    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
