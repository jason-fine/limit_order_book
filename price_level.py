from typing import Dict, List, Optional, Iterator
from collections import deque
from order import Order, OrderSide, OrderStatus


class PriceLevel:
    """
    Represents a price level in the order book, containing all orders at a specific price.
    Orders are stored in a FIFO queue.
    """
    def __init__(self, price: float, side: OrderSide):
        self.price = price
        self.side = side
        self.orders: deque[Order] = deque()
        self.total_volume = 0.0
        self.order_map: Dict[str, Order] = {}
    
    def add_order(self, order: Order) -> None:
        """
        Adds an order to this price level.
        """
        if order.price != self.price or order.side != self.side:
            raise ValueError(f"Order price {order.price} or side {order.side} does not match price level")
        
        self.orders.append(order)
        self.order_map[order.order_id] = order
        self.total_volume += order.remaining_quantity
    
    def remove_order(self, order_id: str) -> Optional[Order]:
        """
        Removes an order from this price level by its ID.
        Returns the removed order or None if not found.
        """
        if order_id not in self.order_map:
            return None
        
        order = self.order_map.pop(order_id)
        self.orders.remove(order)
        self.total_volume -= order.remaining_quantity
        return order
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """
        Gets an order by its ID.
        """
        return self.order_map.get(order_id)
    
    def match_order(self, quantity: float) -> List[tuple[Order, float]]:
        """
        Matches the given quantity against orders in this price level.
        Returns a list of (order, filled_quantity) tuples.
        """
        matches = []
        remaining_quantity = quantity
        
        # Create a copy of orders to iterate through
        orders_to_process = list(self.orders)
        
        for order in orders_to_process:
            if remaining_quantity <= 0:
                break
                
            fill_quantity = min(remaining_quantity, order.remaining_quantity)
            order.fill(fill_quantity)
            remaining_quantity -= fill_quantity
            self.total_volume -= fill_quantity
            
            matches.append((order, fill_quantity))
            
            # If order is fully filled, remove it from the price level
            if order.status == OrderStatus.FILLED:
                self.orders.remove(order)
                del self.order_map[order.order_id]
        
        return matches
    
    def is_empty(self) -> bool:
        """
        Returns True if this price level has no orders.
        """
        return len(self.orders) == 0
    
    def __len__(self) -> int:
        """
        Returns the number of orders at this price level.
        """
        return len(self.orders)
    
    def __iter__(self) -> Iterator[Order]:
        """
        Iterates through orders at this price level.
        """
        return iter(self.orders)
