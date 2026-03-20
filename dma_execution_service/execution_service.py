import logging
from threading import Lock
from decimal import Decimal
from order import Order, OrderState, OrderType
from market_gateway import MarketGateway
from risk_control import RiskControl


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ExecutionService:
    def __init__(self, market_gateway: MarketGateway, risk_control: RiskControl):
        self.market_gateway = market_gateway
        self.risk_control = risk_control
        self.orders = {}
        self._lock = Lock()  # Thread safety for order state

    def submit_order(self, order: Order) -> Order:
        """Submit order with risk checks and routing. Thread-safe."""
        logger.info(f"Submitting order {order.order_id}: {order.side.value} {order.symbol} {order.quantity} @ {order.order_type.value}")
        
        # Validate order (risk_control.validate_order is already thread-safe)
        is_valid, reason = self.risk_control.validate_order(order)
        if not is_valid:
            order.state = OrderState.REJECTED
            order.rejection_reason = reason
            logger.warning(f"Order {order.order_id} rejected: {reason}")
            with self._lock:
                self.orders[order.order_id] = order
            return order
        
        # Submit to market
        order.state = OrderState.PENDING
        try:
            accepted = self.market_gateway.submit_order(order)
            if accepted:
                logger.info(f"Order {order.order_id} accepted by market")
            else:
                order.state = OrderState.REJECTED
                order.rejection_reason = "Market rejected"
                logger.warning(f"Order {order.order_id} rejected by market")
        except ConnectionError as e:
            order.state = OrderState.REJECTED
            order.rejection_reason = f"Connection failed: {e}"
            logger.error(f"Order {order.order_id} connection error: {e}")
        except TimeoutError as e:
            order.state = OrderState.REJECTED
            order.rejection_reason = f"Timeout: {e}"
            logger.error(f"Order {order.order_id} timeout: {e}")
        except Exception as e:
            order.state = OrderState.REJECTED
            order.rejection_reason = f"Unexpected error: {e}"
            logger.exception(f"Order {order.order_id} unexpected error")
        
        with self._lock:
            self.orders[order.order_id] = order
        return order

    def fill_order(self, order_id: str, filled_quantity: int, filled_price: Decimal):
        """Process order fill confirmation. Supports partial fills. Thread-safe."""
        with self._lock:
            if order_id not in self.orders:
                logger.error(f"Unknown order {order_id}")
                return
            
            order = self.orders[order_id]
            
            # Validate order state
            if order.state not in [OrderState.PENDING, OrderState.PARTIALLY_FILLED]:
                logger.error(f"Cannot fill order {order_id} in state {order.state.value}")
                return
            
            # Validate fill quantity
            if filled_quantity <= 0 or order.filled_quantity + filled_quantity > order.quantity:
                logger.error(f"Invalid fill quantity {filled_quantity} for order {order_id}")
                return
            
            # Update fill information
            order.filled_quantity += filled_quantity
            order.filled_price = filled_price  # Simplified: last fill price
            
            # Update state
            if order.filled_quantity >= order.quantity:
                order.state = OrderState.FILLED
            else:
                order.state = OrderState.PARTIALLY_FILLED
            
            logger.info(f"Order {order_id} filled: {filled_quantity} @ {filled_price} (total: {order.filled_quantity}/{order.quantity})")
        
        # Update position (risk_control.update_position is already thread-safe)
        self.risk_control.update_position(order.symbol, filled_quantity, order.side)

    def cancel_order(self, order_id: str) -> bool:
        """Cancel pending order. Thread-safe."""
        with self._lock:
            if order_id not in self.orders:
                logger.error(f"Unknown order {order_id}")
                return False
            
            order = self.orders[order_id]
            if order.state != OrderState.PENDING:
                logger.warning(f"Cannot cancel order {order_id} in state {order.state.value}")
                return False
        
        success = self.market_gateway.cancel_order(order_id)
        if success:
            with self._lock:
                order.state = OrderState.CANCELLED
            logger.info(f"Order {order_id} cancelled")
        
        return success

    def get_order(self, order_id: str) -> Order:
        """Retrieve order by ID. Thread-safe."""
        with self._lock:
            return self.orders.get(order_id)
