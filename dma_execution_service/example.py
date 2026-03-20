from decimal import Decimal
from order import Order, OrderType, OrderState, OrderSide
from market_gateway import MockMarketGateway
from risk_control import RiskControl
from execution_service import ExecutionService


def main():
    # Initialize components
    gateway = MockMarketGateway()
    risk_control = RiskControl(
        max_order_quantity=10000,
        max_order_value=Decimal("1000000"),
        max_position=50000
    )
    execution_service = ExecutionService(gateway, risk_control)
    
    print("=== DMA Execution Service Demo ===\n")
    
    # Example 1: Submit market BUY order with reference price
    print("1. Submitting market BUY order...")
    order1 = Order(
        order_id="ORD001",
        symbol="AAPL",
        quantity=100,
        order_type=OrderType.MARKET,
        side=OrderSide.BUY,
        reference_price=Decimal("150.00")
    )
    result1 = execution_service.submit_order(order1)
    print(f"   Order {result1.order_id}: {result1.state.value}")
    
    # Simulate full fill
    execution_service.fill_order("ORD001", 100, Decimal("150.50"))
    print(f"   Filled: {result1.filled_quantity} @ {result1.filled_price}\n")
    
    # Example 2: Submit limit BUY order with partial fills
    print("2. Submitting limit BUY order with partial fills...")
    order2 = Order(
        order_id="ORD002",
        symbol="GOOGL",
        quantity=100,
        order_type=OrderType.LIMIT,
        side=OrderSide.BUY,
        price=Decimal("2800.00")
    )
    result2 = execution_service.submit_order(order2)
    print(f"   Order {result2.order_id}: {result2.state.value}")
    
    # Simulate partial fills
    execution_service.fill_order("ORD002", 30, Decimal("2800.00"))
    print(f"   Partial fill: {result2.filled_quantity}/{result2.quantity}")
    execution_service.fill_order("ORD002", 70, Decimal("2800.00"))
    print(f"   Final fill: {result2.filled_quantity}/{result2.quantity} - {result2.state.value}\n")
    
    # Example 3: Submit SELL order
    print("3. Submitting SELL order...")
    order3 = Order(
        order_id="ORD003",
        symbol="AAPL",
        quantity=50,
        order_type=OrderType.LIMIT,
        side=OrderSide.SELL,
        price=Decimal("151.00")
    )
    result3 = execution_service.submit_order(order3)
    print(f"   Order {result3.order_id}: {result3.state.value}")
    execution_service.fill_order("ORD003", 50, Decimal("151.00"))
    print(f"   Filled: {result3.filled_quantity} @ {result3.filled_price}\n")
    
    # Example 4: Risk rejection - quantity too large
    print("4. Submitting order exceeding quantity limit...")
    order4 = Order(
        order_id="ORD004",
        symbol="MSFT",
        quantity=15000,
        order_type=OrderType.MARKET,
        side=OrderSide.BUY,
        reference_price=Decimal("300.00")
    )
    result4 = execution_service.submit_order(order4)
    print(f"   Order {result4.order_id}: {result4.state.value}")
    print(f"   Reason: {result4.rejection_reason}\n")
    
    # Example 5: Risk rejection - market order without reference price
    print("5. Submitting market order without reference price...")
    order5 = Order(
        order_id="ORD005",
        symbol="TSLA",
        quantity=100,
        order_type=OrderType.MARKET,
        side=OrderSide.BUY
    )
    result5 = execution_service.submit_order(order5)
    print(f"   Order {result5.order_id}: {result5.state.value}")
    print(f"   Reason: {result5.rejection_reason}\n")
    
    # Example 6: Check positions
    print("6. Current positions:")
    print(f"   AAPL: {risk_control.get_position('AAPL')} (100 bought - 50 sold)")
    print(f"   GOOGL: {risk_control.get_position('GOOGL')}")


if __name__ == "__main__":
    main()
