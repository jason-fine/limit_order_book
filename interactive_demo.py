#!/usr/bin/env python3
"""
Interactive demo for the limit order book.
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


def print_help():
    """
    Prints the help menu.
    """
    print("\nCOMMANDS:")
    print("-"*50)
    print("buy <price> <quantity>  - Add a buy order")
    print("sell <price> <quantity> - Add a sell order")
    print("cancel <order_id>       - Cancel an order by ID")
    print("book                    - View the order book")
    print("trades                  - View recent trades")
    print("stats                   - View market statistics")
    print("random <count>          - Add random orders")
    print("help                    - Show this help menu")
    print("exit                    - Exit the demo")
    print("-"*50)


def print_market_stats(market_data):
    """
    Prints market statistics.
    """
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


def generate_random_orders(order_book, market_data, count=5):
    """
    Generates random orders.
    """
    # Set initial price based on current market or default
    best_bid, best_ask = market_data.get_best_bid_ask()
    if best_bid and best_ask:
        mid_price = (best_bid + best_ask) / 2
    else:
        mid_price = 10000.0  # Default price if no orders
    
    price_range = mid_price * 0.02  # 2% price range
    
    print(f"Generating {count} random orders around ${mid_price:.2f}...")
    
    for _ in range(count):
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
        order = Order.create(order_book.symbol, side, price, quantity)
        
        # Add to order book
        matches = order_book.add_order(order)
        
        print(f"Added {order.side.value} order: {order.quantity} @ ${order.price:.2f} (ID: {order.order_id})")
        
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


def interactive_demo():
    """
    Interactive demo for the limit order book.
    """
    print("\n*** INTERACTIVE LIMIT ORDER BOOK DEMO ***\n")
    
    # Create an order book for a symbol
    symbol = "BTC/USD"
    order_book = OrderBook(symbol)
    market_data = MarketData(order_book)
    
    # Track orders for easy reference
    orders = {}
    
    print(f"Order book created for {symbol}")
    print_help()
    
    while True:
        try:
            command = input("\nEnter command: ").strip().lower()
            
            if command == "exit":
                print("Exiting demo...")
                break
                
            elif command == "help":
                print_help()
                
            elif command == "book":
                print_order_book_snapshot(market_data)
                
            elif command == "trades":
                print_trade_history(market_data)
                
            elif command == "stats":
                print_market_stats(market_data)
                
            elif command.startswith("buy "):
                try:
                    _, price_str, quantity_str = command.split()
                    price = float(price_str)
                    quantity = float(quantity_str)
                    
                    order = Order.create(symbol, OrderSide.BUY, price, quantity)
                    matches = order_book.add_order(order)
                    orders[order.order_id] = order
                    
                    print(f"Added BUY order: {quantity} @ ${price:.2f} (ID: {order.order_id})")
                    
                    if matches:
                        print(f"Order matched with {len(matches)} orders")
                        for matched_order, fill_quantity in matches:
                            market_data.record_trade(
                                order.order_id, 
                                matched_order.order_id, 
                                matched_order.price, 
                                fill_quantity, 
                                order.side
                            )
                            print(f"  - Matched {fill_quantity} @ ${matched_order.price:.2f}")
                    
                    print_order_book_snapshot(market_data)
                    
                except ValueError:
                    print("Invalid command format. Use: buy <price> <quantity>")
                    
            elif command.startswith("sell "):
                try:
                    _, price_str, quantity_str = command.split()
                    price = float(price_str)
                    quantity = float(quantity_str)
                    
                    order = Order.create(symbol, OrderSide.SELL, price, quantity)
                    matches = order_book.add_order(order)
                    orders[order.order_id] = order
                    
                    print(f"Added SELL order: {quantity} @ ${price:.2f} (ID: {order.order_id})")
                    
                    if matches:
                        print(f"Order matched with {len(matches)} orders")
                        for matched_order, fill_quantity in matches:
                            market_data.record_trade(
                                order.order_id, 
                                matched_order.order_id, 
                                matched_order.price, 
                                fill_quantity, 
                                order.side
                            )
                            print(f"  - Matched {fill_quantity} @ ${matched_order.price:.2f}")
                    
                    print_order_book_snapshot(market_data)
                    
                except ValueError:
                    print("Invalid command format. Use: sell <price> <quantity>")
                    
            elif command.startswith("cancel "):
                try:
                    _, order_id = command.split()
                    
                    cancelled_order = order_book.cancel_order(order_id)
                    if cancelled_order:
                        print(f"Cancelled {cancelled_order.side.value} order: {cancelled_order.quantity} @ ${cancelled_order.price:.2f}")
                        print_order_book_snapshot(market_data)
                    else:
                        print(f"Order with ID {order_id} not found")
                        
                except ValueError:
                    print("Invalid command format. Use: cancel <order_id>")
                    
            elif command.startswith("random "):
                try:
                    _, count_str = command.split()
                    count = int(count_str)
                    
                    if count > 0:
                        generate_random_orders(order_book, market_data, count)
                        print_order_book_snapshot(market_data)
                    else:
                        print("Count must be positive")
                        
                except ValueError:
                    print("Invalid command format. Use: random <count>")
                    
            else:
                print("Unknown command. Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            print("\nExiting demo...")
            break
            
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    interactive_demo()
