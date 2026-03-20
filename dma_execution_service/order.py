from enum import Enum
from dataclasses import dataclass
from decimal import Decimal


class OrderType(Enum):
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderState(Enum):
    NEW = "NEW"
    PENDING = "PENDING"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


@dataclass
class Order:
    order_id: str
    symbol: str
    quantity: int
    order_type: OrderType
    side: OrderSide
    price: Decimal = None
    reference_price: Decimal = None  # For market order risk checks
    state: OrderState = OrderState.NEW
    filled_quantity: int = 0
    filled_price: Decimal = None
    rejection_reason: str = None
    
    def __post_init__(self):
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive")
        if self.order_type == OrderType.LIMIT and (not self.price or self.price <= 0):
            raise ValueError("Limit orders require positive price")
