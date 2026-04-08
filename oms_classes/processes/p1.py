from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from oms_classes.enums import OrderStatus
from oms_classes.processes.base import BaseEvent, BaseProcess, SimulationContext


@dataclass
class PaymentConfirmedEvent(BaseEvent):
    order_id: str = ""
    amount: float = 0.0
    payment_method: str = ""  # "credit_card" | "bank_transfer" | "wallet"


class OMSP1(BaseProcess):
    id = "OMS-P1"
    name = "Pending Payment → Created"
    source_status = OrderStatus.PENDING_PAYMENT
    target_status = OrderStatus.CREATED
    current_behavior = (
        "Sistemde Pending Payment statüsü yoktur. "
        "Order, ödeme doğrulaması beklenmeden doğrudan Created statüsüyle oluşur. "
        "Web: Müşteri siparişi tamamlar → MongoDB → RabbitMQ → OMS (Created). "
        "Marketplace: CommHub Job (1 dakikada bir çeker) → OMS (Created). "
        "HepsiExpress: Webhook (anlık) + Job (yedek) → OMS (Created)."
    )
    ideal_behavior = (
        "Order önce Pending Payment statüsüyle oluşur. "
        "Ödeme servisi onay döndüğünde Created'a geçer. "
        "Ödeme başarısız olursa Order Cancelled'a düşer. "
        "Bu sayede ödenmemiş siparişler sisteme karışmaz."
    )

    def execute(self, context: SimulationContext) -> SimulationContext:
        if context.order.status != OrderStatus.PENDING_PAYMENT:
            context.success = False
            context.error = (
                f"OMS-P1: Order {context.order.id} is in status "
                f"{context.order.status}, expected PENDING_PAYMENT."
            )
            self.log(context, context.error, level="error")
            return context

        if not isinstance(context.event, PaymentConfirmedEvent):
            context.success = False
            context.error = (
                f"OMS-P1: Expected PaymentConfirmedEvent, "
                f"got {type(context.event).__name__}."
            )
            self.log(context, context.error, level="error")
            return context

        if context.event.amount <= 0:
            context.success = False
            context.error = (
                f"OMS-P1: Payment amount must be greater than 0, "
                f"got {context.event.amount}."
            )
            self.log(context, context.error, level="error")
            return context

        context.order.status = OrderStatus.CREATED
        context.order.updated_at = datetime.utcnow()
        self.log(
            context,
            f"OMS-P1: Order {context.order.id} → CREATED (channel: {context.event.channel})",
        )
        return context
