from abc import ABC, abstractmethod
from order import Order


class MarketGateway(ABC):
    @abstractmethod
    def submit_order(self, order: Order) -> bool:
        """Submit order to market. Returns True if accepted."""
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel order. Returns True if successful."""
        pass


class MockMarketGateway(MarketGateway):
    def __init__(self):
        self.submitted_orders = {}

    def submit_order(self, order: Order) -> bool:
        # Simulate market acceptance
        self.submitted_orders[order.order_id] = order
        return True

    def cancel_order(self, order_id: str) -> bool:
        if order_id in self.submitted_orders:
            return True
        return False
