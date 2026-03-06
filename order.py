from enum import Enum
from dataclasses import dataclass
from typing import Optional, Dict, Any
import time
import uuid


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(Enum):
    OPEN = "OPEN"
    FILLED = "FILLED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    CANCELLED = "CANCELLED"


@dataclass
class Order:
    """
    Represents a limit order in the order book.
    """
    order_id: str
    symbol: str
    side: OrderSide
    price: float
    quantity: float
    timestamp: float
    status: OrderStatus = OrderStatus.OPEN
    filled_quantity: float = 0.0
    
    @classmethod
    def create(cls, symbol: str, side: OrderSide, price: float, quantity: float) -> 'Order':
        """
        Factory method to create a new order with a unique ID and current timestamp.
        """
        return cls(
            order_id=str(uuid.uuid4()),
            symbol=symbol,
            side=side,
            price=price,
            quantity=quantity,
            timestamp=time.time()
        )
    
    @property
    def remaining_quantity(self) -> float:
        """
        Returns the remaining quantity to be filled.
        """
        return self.quantity - self.filled_quantity
    
    def fill(self, fill_quantity: float) -> None:
        """
        Updates the order with a fill of the specified quantity.
        """
        if fill_quantity <= 0:
            raise ValueError("Fill quantity must be positive")
        
        if fill_quantity > self.remaining_quantity:
            raise ValueError(f"Fill quantity {fill_quantity} exceeds remaining quantity {self.remaining_quantity}")
        
        self.filled_quantity += fill_quantity
        
        if self.filled_quantity >= self.quantity:
            self.status = OrderStatus.FILLED
        else:
            self.status = OrderStatus.PARTIALLY_FILLED
    
    def cancel(self) -> None:
        """
        Cancels the order.
        """
        if self.status in (OrderStatus.FILLED, OrderStatus.CANCELLED):
            raise ValueError(f"Cannot cancel order with status {self.status}")
        
        self.status = OrderStatus.CANCELLED
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Converts the order to a dictionary representation.
        """
        return {
            "order_id": self.order_id,
            "symbol": self.symbol,
            "side": self.side.value,
            "price": self.price,
            "quantity": self.quantity,
            "filled_quantity": self.filled_quantity,
            "remaining_quantity": self.remaining_quantity,
            "status": self.status.value,
            "timestamp": self.timestamp
        }
