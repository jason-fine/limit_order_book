from typing import Dict, List, Optional, Tuple
import heapq
import time
from collections import defaultdict
from order import Order, OrderSide, OrderStatus
from price_level import PriceLevel


class OrderBook:
    """
    A limit order book implementation that maintains buy and sell orders
    organized by price levels.
    """
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.buy_levels: Dict[float, PriceLevel] = {}  # Price -> PriceLevel
        self.sell_levels: Dict[float, PriceLevel] = {}  # Price -> PriceLevel
        self.orders: Dict[str, Order] = {}  # OrderID -> Order
        
        # Keep track of best prices for quick access
        self.best_buy_price: Optional[float] = None
        self.best_sell_price: Optional[float] = None
    
    def add_order(self, order: Order) -> List[Tuple[Order, float]]:
        """
        Adds an order to the book. If it crosses with existing orders,
        matches are executed and returned as a list of (order, filled_quantity) tuples.
        """
        if order.order_id in self.orders:
            raise ValueError(f"Order with ID {order.order_id} already exists")
        
        if order.symbol != self.symbol:
            raise ValueError(f"Order symbol {order.symbol} does not match book symbol {self.symbol}")
        
        # Check if the order crosses the spread (can be executed immediately)
        matches = []
        if order.side == OrderSide.BUY and self.best_sell_price is not None and order.price >= self.best_sell_price:
            matches = self._match_buy_order(order)
        elif order.side == OrderSide.SELL and self.best_buy_price is not None and order.price <= self.best_buy_price:
            matches = self._match_sell_order(order)
        
        # If the order is not fully filled, add it to the book
        if order.status != OrderStatus.FILLED:
            self._add_order_to_book(order)
            
        return matches
    
    def cancel_order(self, order_id: str) -> Optional[Order]:
        """
        Cancels an order in the book by its ID.
        Returns the cancelled order or None if not found.
        """
        if order_id not in self.orders:
            return None
        
        order = self.orders[order_id]
        order.cancel()
        
        # Remove from price level
        levels = self.buy_levels if order.side == OrderSide.BUY else self.sell_levels
        if order.price in levels:
            level = levels[order.price]
            level.remove_order(order_id)
            
            # If price level is empty, remove it and update best price
            if level.is_empty():
                del levels[order.price]
                self._update_best_prices()
        
        # Remove from orders map
        del self.orders[order_id]
        
        return order
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """
        Gets an order by its ID.
        """
        return self.orders.get(order_id)
    
    def get_price_level(self, price: float, side: OrderSide) -> Optional[PriceLevel]:
        """
        Gets a price level by price and side.
        """
        levels = self.buy_levels if side == OrderSide.BUY else self.sell_levels
        return levels.get(price)
    
    def get_best_bid(self) -> Optional[float]:
        """
        Returns the best bid price.
        """
        return self.best_buy_price
    
    def get_best_ask(self) -> Optional[float]:
        """
        Returns the best ask price.
        """
        return self.best_sell_price
    
    def get_spread(self) -> Optional[float]:
        """
        Returns the spread between best bid and ask.
        """
        if self.best_buy_price is None or self.best_sell_price is None:
            return None
        return self.best_sell_price - self.best_buy_price
    
    def get_order_book_snapshot(self, depth: int = 10) -> Dict:
        """
        Returns a snapshot of the order book up to the specified depth.
        """
        bids = sorted(self.buy_levels.keys(), reverse=True)[:depth]
        asks = sorted(self.sell_levels.keys())[:depth]
        
        return {
            "symbol": self.symbol,
            "bids": [{"price": price, "volume": self.buy_levels[price].total_volume} for price in bids],
            "asks": [{"price": price, "volume": self.sell_levels[price].total_volume} for price in asks],
            "timestamp": time.time()
        }
    
    def _add_order_to_book(self, order: Order) -> None:
        """
        Adds an order to the appropriate price level.
        """
        levels = self.buy_levels if order.side == OrderSide.BUY else self.sell_levels
        
        # Create price level if it doesn't exist
        if order.price not in levels:
            levels[order.price] = PriceLevel(order.price, order.side)
        
        # Add order to price level
        levels[order.price].add_order(order)
        
        # Add to orders map
        self.orders[order.order_id] = order
        
        # Update best prices
        self._update_best_prices()
    
    def _match_buy_order(self, buy_order: Order) -> List[Tuple[Order, float]]:
        """
        Matches a buy order against sell orders in the book.
        """
        matches = []
        
        # Get sorted sell prices (ascending)
        sell_prices = sorted(self.sell_levels.keys())
        
        for price in sell_prices:
            if price > buy_order.price or buy_order.status == OrderStatus.FILLED:
                break
                
            level = self.sell_levels[price]
            level_matches = level.match_order(buy_order.remaining_quantity)
            
            for sell_order, fill_quantity in level_matches:
                buy_order.fill(fill_quantity)
                matches.append((sell_order, fill_quantity))
            
            # If level is empty, remove it
            if level.is_empty():
                del self.sell_levels[price]
        
        # Update best prices
        self._update_best_prices()
        
        return matches
    
    def _match_sell_order(self, sell_order: Order) -> List[Tuple[Order, float]]:
        """
        Matches a sell order against buy orders in the book.
        """
        matches = []
        
        # Get sorted buy prices (descending)
        buy_prices = sorted(self.buy_levels.keys(), reverse=True)
        
        for price in buy_prices:
            if price < sell_order.price or sell_order.status == OrderStatus.FILLED:
                break
                
            level = self.buy_levels[price]
            level_matches = level.match_order(sell_order.remaining_quantity)
            
            for buy_order, fill_quantity in level_matches:
                sell_order.fill(fill_quantity)
                matches.append((buy_order, fill_quantity))
            
            # If level is empty, remove it
            if level.is_empty():
                del self.buy_levels[price]
        
        # Update best prices
        self._update_best_prices()
        
        return matches
    
    def _update_best_prices(self) -> None:
        """
        Updates the best bid and ask prices.
        """
        self.best_buy_price = max(self.buy_levels.keys()) if self.buy_levels else None
        self.best_sell_price = min(self.sell_levels.keys()) if self.sell_levels else None
