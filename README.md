# Limit Order Book

A high-performance limit order book implementation for financial trading applications. This library provides a clean, efficient, and feature-rich implementation of a limit order book, which is a core component of electronic trading systems.

## Features

- **Fast Order Matching**: Efficient price-time priority matching algorithm
- **Full Order Lifecycle**: Create, execute, and cancel orders with ease
- **Market Data**: Access to best bid/ask, order book depth, and trade history
- **Analytics**: VWAP calculation and volume analysis
- **Clean API**: Simple and intuitive interface for order management

## Components

### Order

Represents a limit order with the following attributes:
- Order ID
- Symbol
- Side (BUY/SELL)
- Price
- Quantity
- Status (OPEN, FILLED, PARTIALLY_FILLED, CANCELLED)

### OrderBook

Manages the central limit order book with the following capabilities:
- Add orders
- Cancel orders
- Match orders based on price-time priority
- Track best bid and ask prices
- Provide order book snapshots

### PriceLevel

Manages all orders at a specific price point with FIFO (First In, First Out) execution.

### MarketData

Provides market data functionality including:
- Best bid/ask tracking
- Spread calculation
- Order book depth
- Trade history
- VWAP calculation

## Usage

```python
from order import Order, OrderSide
from order_book import OrderBook
from market_data import MarketData

# Create an order book for a symbol
symbol = "BTC/USD"
order_book = OrderBook(symbol)
market_data = MarketData(order_book)

# Create and add a buy order
buy_order = Order.create(symbol, OrderSide.BUY, 10000.0, 1.5)
order_book.add_order(buy_order)

# Create and add a sell order
sell_order = Order.create(symbol, OrderSide.SELL, 10050.0, 2.0)
order_book.add_order(sell_order)

# Get the current spread
spread = market_data.get_spread()
print(f"Current spread: ${spread}")

# Get order book snapshot
snapshot = market_data.get_order_book_depth(depth=5)
```

## Example

Run the included example script to see the order book in action:

```
python example.py
```

This will demonstrate:
1. A simple order book with manual order placement
2. A market simulation with random orders

## Installation

Clone the repository and use directly in your project:

```
git clone https://github.com/username/limit_order_book.git
cd limit_order_book
```

## Requirements

- Python 3.7+
- No external dependencies required

## License

MIT