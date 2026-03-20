# DMA Execution Service

A minimal direct market access execution service for order routing and execution with basic risk controls.

## Components

- **order.py**: Order model with types (Market, Limit) and states (New, Pending, Filled, Rejected, Cancelled)
- **market_gateway.py**: Abstract market interface with mock implementation
- **risk_control.py**: Pre-trade validation (quantity, price, position limits)
- **execution_service.py**: Core execution engine handling order routing and state management
- **example.py**: Usage demonstration

## Usage

```python
from decimal import Decimal
from order import Order, OrderType
from market_gateway import MockMarketGateway
from risk_control import RiskControl
from execution_service import ExecutionService

# Initialize
gateway = MockMarketGateway()
risk_control = RiskControl()
service = ExecutionService(gateway, risk_control)

# Submit order
order = Order(
    order_id="ORD001",
    symbol="AAPL",
    quantity=100,
    order_type=OrderType.MARKET
)
result = service.submit_order(order)

# Fill order
service.fill_order("ORD001", 100, Decimal("150.50"))

# Cancel order
service.cancel_order("ORD001")
```

## Run Example

```bash
cd /Users/hctang/Agent/cli-agent-orchestrator/dma_execution_service
python example.py
```
