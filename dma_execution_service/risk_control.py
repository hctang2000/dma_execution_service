import logging
from threading import Lock
from decimal import Decimal
from order import Order, OrderType, OrderSide


logger = logging.getLogger(__name__)


class RiskControl:
    def __init__(self, max_order_quantity: int = 10000, 
                 max_order_value: Decimal = Decimal("1000000"),
                 max_position: int = 50000):
        self.max_order_quantity = max_order_quantity
        self.max_order_value = max_order_value
        self.max_position = max_position
        self.positions = {}  # symbol -> quantity
        self._lock = Lock()  # Thread safety for shared state

    def validate_order(self, order: Order) -> tuple[bool, str]:
        """Validate order against risk limits. Returns (is_valid, reason). Thread-safe."""
        with self._lock:
            # Quantity check
            if order.quantity <= 0:
                return False, "Invalid quantity"
            
            if order.quantity > self.max_order_quantity:
                return False, f"Quantity exceeds limit of {self.max_order_quantity}"
            
            # Value check for all orders
            if order.order_type == OrderType.LIMIT:
                if not order.price or order.price <= 0:
                    return False, "Invalid limit price"
                order_value = order.price * order.quantity
            else:  # MARKET order
                if not order.reference_price or order.reference_price <= 0:
                    return False, "Market orders require reference price for risk check"
                order_value = order.reference_price * order.quantity
            
            if order_value > self.max_order_value:
                return False, f"Order value exceeds limit of {self.max_order_value}"
            
            # Position check with side support
            current_position = self.positions.get(order.symbol, 0)
            quantity_delta = order.quantity if order.side == OrderSide.BUY else -order.quantity
            new_position = current_position + quantity_delta
            
            if abs(new_position) > self.max_position:
                return False, f"Position would exceed limit of {self.max_position}"
            
            return True, ""

    def update_position(self, symbol: str, quantity: int, side: OrderSide):
        """Update position after fill. Thread-safe."""
        with self._lock:
            old_position = self.positions.get(symbol, 0)
            quantity_delta = quantity if side == OrderSide.BUY else -quantity
            self.positions[symbol] = old_position + quantity_delta
            logger.info(f"Position updated: {symbol} {old_position} → {self.positions[symbol]}")

    def get_position(self, symbol: str) -> int:
        """Get current position for symbol. Thread-safe."""
        with self._lock:
            return self.positions.get(symbol, 0)
