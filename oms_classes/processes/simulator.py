from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from oms_classes.entities.enums import OrderStatus
from oms_classes.entities.order import Order
from oms_classes.entities.order_item import OrderItem
from oms_classes.processes.base import LogEntry, SimulationContext
from oms_classes.processes.p1.inputs_p1 import SimulatorInput
from oms_classes.processes.p1 import OMSP1, PaymentConfirmedEvent


@dataclass
class SimulationResult:
    success: bool
    final_status: OrderStatus
    order: Order
    logs: List[LogEntry]
    error: Optional[str] = None


class OMSSimulator:

    def __init__(self) -> None:
        self._registry = {
            "OMS-P1": OMSP1(),
        }

    def run_process(self, process_id: str, inputs: dict) -> SimulationResult:
        process = self._registry.get(process_id)
        if process is None:
            from oms_classes.entities.enums import OrderStatus as _OS
            from oms_classes.entities.order import Order as _Order
            dummy = _Order(channel="", status=_OS.PENDING_PAYMENT)
            return SimulationResult(
                success=False,
                final_status=dummy.status,
                order=dummy,
                logs=[],
                error=f"Process bulunamadı: {process_id}",
            )

        order = Order(
            channel=inputs["channel"],
            status=OrderStatus.PENDING_PAYMENT,
            created_at=datetime.utcnow(),
        )
        order.items = [
            OrderItem(
                order_id=order.id,
                sku=item["sku"],
                qty=item["qty"],
                unit_price=item["unit_price"],
            )
            for item in inputs.get("items", [])
        ]
        event = PaymentConfirmedEvent(
            order_id=order.id,
            amount=inputs["amount"],
            payment_method=inputs["method"],
            channel=inputs["channel"],
            confirmed=inputs.get("confirmed", True),
        )
        context = SimulationContext(order=order, event=event, logs=[])
        context = process.execute(context)
        return SimulationResult(
            success=context.success,
            final_status=context.order.status,
            order=context.order,
            logs=context.logs,
            error=context.error,
        )

    def run(self, input: SimulatorInput) -> SimulationResult:
        order = Order(
            channel=input.channel,
            status=OrderStatus.PENDING_PAYMENT,
            created_at=datetime.utcnow(),
        )

        event = PaymentConfirmedEvent(
            order_id=order.id,
            amount=input.payment.amount,
            payment_method=input.payment.method,
            channel=input.channel,
        )

        context = SimulationContext(order=order, event=event, logs=[])

        context = OMSP1().execute(context)

        return SimulationResult(
            success=context.success,
            final_status=context.order.status,
            order=context.order,
            logs=context.logs,
            error=context.error,
        )
