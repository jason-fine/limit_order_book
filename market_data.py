from typing import Dict, List, Optional, Tuple
import time
from order_book import OrderBook
from order import OrderSide


class MarketData:
    """
    Provides market data functionality for an order book.
    """
    def __init__(self, order_book: OrderBook):
        self.order_book = order_book
        self.last_trades: List[Dict] = []  # Store recent trades
        self.max_trade_history = 100  # Maximum number of trades to keep
    
    def get_best_bid_ask(self) -> Tuple[Optional[float], Optional[float]]:
        """
        Returns the best bid and ask prices.
        """
        return (self.order_book.get_best_bid(), self.order_book.get_best_ask())
    
    def get_spread(self) -> Optional[float]:
        """
        Returns the spread between best bid and ask.
        """
        return self.order_book.get_spread()
    
    def get_order_book_depth(self, depth: int = 10) -> Dict:
        """
        Returns the order book depth up to the specified level.
        """
        return self.order_book.get_order_book_snapshot(depth)
    
    def get_volume_at_price(self, price: float) -> Dict[str, float]:
        """
        Returns the total volume at a specific price level for both sides.
        """
        buy_volume = 0.0
        sell_volume = 0.0
        
        buy_level = self.order_book.get_price_level(price, OrderSide.BUY)
        if buy_level:
            buy_volume = buy_level.total_volume
            
        sell_level = self.order_book.get_price_level(price, OrderSide.SELL)
        if sell_level:
            sell_volume = sell_level.total_volume
            
        return {
            "buy_volume": buy_volume,
            "sell_volume": sell_volume,
            "total_volume": buy_volume + sell_volume
        }
    
    def get_cumulative_volume(self, side: OrderSide, price_limit: Optional[float] = None) -> float:
        """
        Returns the cumulative volume for a side up to a price limit.
        For buy orders, includes all orders with price >= price_limit.
        For sell orders, includes all orders with price <= price_limit.
        """
        total_volume = 0.0
        
        if side == OrderSide.BUY:
            levels = self.order_book.buy_levels
            prices = sorted(levels.keys(), reverse=True)  # Descending
            for price in prices:
                if price_limit is not None and price < price_limit:
                    break
                total_volume += levels[price].total_volume
        else:
            levels = self.order_book.sell_levels
            prices = sorted(levels.keys())  # Ascending
            for price in prices:
                if price_limit is not None and price > price_limit:
                    break
                total_volume += levels[price].total_volume
                
        return total_volume
    
    def record_trade(self, order_id: str, counterparty_id: str, price: float, 
                     quantity: float, side: OrderSide) -> Dict:
        """
        Records a trade in the trade history.
        """
        trade = {
            "order_id": order_id,
            "counterparty_id": counterparty_id,
            "price": price,
            "quantity": quantity,
            "side": side.value,
            "timestamp": time.time()
        }
        
        self.last_trades.append(trade)
        
        # Trim history if needed
        if len(self.last_trades) > self.max_trade_history:
            self.last_trades = self.last_trades[-self.max_trade_history:]
            
        return trade
    
    def get_trade_history(self, limit: int = 10) -> List[Dict]:
        """
        Returns the recent trade history, limited to the specified number.
        """
        return self.last_trades[-limit:]
    
    def get_vwap(self, window_seconds: int = 300) -> Optional[float]:
        """
        Calculate the Volume Weighted Average Price over the specified time window.
        """
        current_time = time.time()
        cutoff_time = current_time - window_seconds
        
        # Filter trades within the time window
        recent_trades = [t for t in self.last_trades if t["timestamp"] >= cutoff_time]
        
        if not recent_trades:
            return None
            
        total_volume = sum(t["quantity"] for t in recent_trades)
        weighted_sum = sum(t["price"] * t["quantity"] for t in recent_trades)
        
        return weighted_sum / total_volume if total_volume > 0 else None
