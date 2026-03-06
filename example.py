#!/usr/bin/env python3
"""
Example usage of the limit order book implementation.
"""
import time
import random
from order import Order, OrderSide, OrderStatus
from order_book import OrderBook
from market_data import MarketData


def print_order_book_snapshot(market_data, depth=5):
    """
    Prints a formatted snapshot of the order book.
    """
    snapshot = market_data.get_order_book_depth(depth)
    
    print("\n" + "="*50)
    print(f"ORDER BOOK: {snapshot['symbol']}")
    print("="*50)
    
    # Print asks (highest to lowest)
    asks = sorted(snapshot['asks'], key=lambda x: x['price'])
    if asks:
        print("\nASKS:")
        print("-"*50)
        print(f"{'PRICE':<10} | {'VOLUME':<10}")
        print("-"*50)
        for level in reversed(asks):
            print(f"{level['price']:<10.2f} | {level['volume']:<10.2f}")
    else:
        print("\nNo asks in the book")
    
    # Print spread
    spread = market_data.get_spread()
    if spread is not None:
        print("\n" + "-"*50)
        print(f"SPREAD: {spread:.2f}")
        print("-"*50)
    else:
        print("\n" + "-"*50)
        print("No spread available")
        print("-"*50)
    
    # Print bids (highest to lowest)
    bids = sorted(snapshot['bids'], key=lambda x: x['price'], reverse=True)
    if bids:
        print("\nBIDS:")
        print("-"*50)
        print(f"{'PRICE':<10} | {'VOLUME':<10}")
        print("-"*50)
        for level in bids:
            print(f"{level['price']:<10.2f} | {level['volume']:<10.2f}")
    else:
        print("\nNo bids in the book")
    
    print("="*50 + "\n")


def print_trade_history(market_data, limit=5):
    """
    Prints the recent trade history.
    """
    trades = market_data.get_trade_history(limit)
    
    if not trades:
        print("No recent trades")
        return
    
    print("\n" + "="*50)
    print("RECENT TRADES")
    print("="*50)
    print(f"{'PRICE':<10} | {'QUANTITY':<10} | {'SIDE':<6} | {'TIME':<10}")
    print("-"*50)
    
    for trade in reversed(trades):
        # Format timestamp as HH:MM:SS
        time_str = time.strftime("%H:%M:%S", time.localtime(trade['timestamp']))
        print(f"{trade['price']:<10.2f} | {trade['quantity']:<10.2f} | {trade['side']:<6} | {time_str}")
    
    print("="*50 + "\n")


def demo_simple_order_book():
    """
    Demonstrates a simple order book with a few orders.
    """
    print("\n*** SIMPLE ORDER BOOK DEMO ***\n")
    
    # Create an order book for a symbol
    symbol = "BTC/USD"
    order_book = OrderBook(symbol)
    market_data = MarketData(order_book)
    
    # Add some buy orders
    buy_orders = [
        Order.create(symbol, OrderSide.BUY, 9900.0, 1.5),
        Order.create(symbol, OrderSide.BUY, 9950.0, 2.0),
        Order.create(symbol, OrderSide.BUY, 9980.0, 1.0),
        Order.create(symbol, OrderSide.BUY, 9970.0, 3.0),
        Order.create(symbol, OrderSide.BUY, 9950.0, 1.5),
    ]
    
    print("Adding buy orders...")
    for order in buy_orders:
        order_book.add_order(order)
        print(f"Added {order.side.value} order: {order.quantity} @ ${order.price:.2f}")
    
    # Print the order book
    print_order_book_snapshot(market_data)
    
    # Add some sell orders
    sell_orders = [
        Order.create(symbol, OrderSide.SELL, 10050.0, 1.0),
        Order.create(symbol, OrderSide.SELL, 10020.0, 2.5),
        Order.create(symbol, OrderSide.SELL, 10100.0, 3.0),
        Order.create(symbol, OrderSide.SELL, 10020.0, 1.5),
        Order.create(symbol, OrderSide.SELL, 10000.0, 1.0),
    ]
    
    print("Adding sell orders...")
    for order in sell_orders:
        order_book.add_order(order)
        print(f"Added {order.side.value} order: {order.quantity} @ ${order.price:.2f}")
    
    # Print the order book
    print_order_book_snapshot(market_data)
    
    # Add a matching order that crosses the spread
    print("Adding a buy order that crosses the spread...")
    crossing_buy = Order.create(symbol, OrderSide.BUY, 10030.0, 2.0)
    matches = order_book.add_order(crossing_buy)
    
    print(f"Added {crossing_buy.side.value} order: {crossing_buy.quantity} @ ${crossing_buy.price:.2f}")
    print(f"Order matched with {len(matches)} orders")
    
    for matched_order, fill_quantity in matches:
        # Record the trade
        market_data.record_trade(
            crossing_buy.order_id, 
            matched_order.order_id, 
            matched_order.price, 
            fill_quantity, 
            crossing_buy.side
        )
        print(f"  - Matched {fill_quantity} @ ${matched_order.price:.2f}")
    
    # Print the order book and trade history
    print_order_book_snapshot(market_data)
    print_trade_history(market_data)
    
    # Cancel an order
    if buy_orders:
        order_to_cancel = buy_orders[0]
        print(f"Cancelling buy order: {order_to_cancel.quantity} @ ${order_to_cancel.price:.2f}")
        order_book.cancel_order(order_to_cancel.order_id)
    
    # Print the final order book
    print_order_book_snapshot(market_data)


def demo_market_simulation():
    """
    Demonstrates a more complex market simulation with random orders.
    """
    print("\n*** MARKET SIMULATION DEMO ***\n")
    
    # Create an order book for a symbol
    symbol = "ETH/USD"
    order_book = OrderBook(symbol)
    market_data = MarketData(order_book)
    
    # Set initial price and range
    mid_price = 1800.0
    price_range = 50.0
    
    # Generate random orders
    num_orders = 20
    orders = []
    
    print(f"Generating {num_orders} random orders around ${mid_price:.2f}...")
    
    for _ in range(num_orders):
        # Randomly choose buy or sell
        side = random.choice([OrderSide.BUY, OrderSide.SELL])
        
        # Generate price with some randomness
        # Buys tend to be below mid price, sells tend to be above
        if side == OrderSide.BUY:
            price = mid_price - random.uniform(0, price_range)
        else:
            price = mid_price + random.uniform(0, price_range)
        
        # Generate quantity with some randomness
        quantity = round(random.uniform(0.1, 5.0), 2)
        
        # Create the order
        order = Order.create(symbol, side, price, quantity)
        orders.append(order)
        
        # Add to order book
        matches = order_book.add_order(order)
        
        print(f"Added {order.side.value} order: {order.quantity} @ ${order.price:.2f}")
        
        if matches:
            print(f"  - Matched with {len(matches)} orders")
            for matched_order, fill_quantity in matches:
                # Record the trade
                market_data.record_trade(
                    order.order_id, 
                    matched_order.order_id, 
                    matched_order.price, 
                    fill_quantity, 
                    order.side
                )
    
    # Print the order book and trade history
    print_order_book_snapshot(market_data, depth=10)
    print_trade_history(market_data, limit=10)
    
    # Print some market statistics
    best_bid, best_ask = market_data.get_best_bid_ask()
    spread = market_data.get_spread()
    
    print("\n" + "="*50)
    print("MARKET STATISTICS")
    print("="*50)
    print(f"Best Bid: ${best_bid:.2f}" if best_bid else "No bids")
    print(f"Best Ask: ${best_ask:.2f}" if best_ask else "No asks")
    print(f"Spread: ${spread:.2f}" if spread else "No spread")
    
    # Calculate VWAP
    vwap = market_data.get_vwap()
    print(f"VWAP (5 min): ${vwap:.2f}" if vwap else "VWAP not available")
    
    # Get cumulative volumes
    if best_bid:
        buy_volume = market_data.get_cumulative_volume(OrderSide.BUY, best_bid)
        print(f"Cumulative Buy Volume at best bid: {buy_volume:.2f}")
    
    if best_ask:
        sell_volume = market_data.get_cumulative_volume(OrderSide.SELL, best_ask)
        print(f"Cumulative Sell Volume at best ask: {sell_volume:.2f}")
    
    print("="*50 + "\n")


if __name__ == "__main__":
    demo_simple_order_book()
    demo_market_simulation()
