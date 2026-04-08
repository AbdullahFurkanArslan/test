from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from oms_classes.entities.enums import OrderStatus
from oms_classes.processes.base import BaseEvent, BaseProcess, SimulationContext
from oms_classes.processes.kpis import KPI
from oms_classes.processes.p1.kpi_p1 import KPI_REGISTRY


@dataclass
class PaymentConfirmedEvent(BaseEvent):
    order_id: str = ""
    amount: float = 0.0
    payment_method: str = ""  # "credit_card" | "bank_transfer" | "wallet"
    confirmed: bool = True


class OMSP1(BaseProcess):
    id = "OMS-P1"
    name = "Pending Payment → Created"
    source_status = OrderStatus.PENDING_PAYMENT
    target_status = OrderStatus.CREATED
    kpi_ids = ["OMS-P1-KPI"]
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

        total = sum(item.qty * item.unit_price for item in context.order.items)
        if context.event.amount != total:
            context.success = False
            context.error = (
                f"Ödeme tutarı sipariş toplamıyla eşleşmiyor. "
                f"Beklenen: {total}, Girilen: {context.event.amount}"
            )
            self.log(context, context.error, level="error")
            return context

        if not context.event.confirmed:
            context.order.status = OrderStatus.CANCELLED
            context.order.updated_at = datetime.utcnow()
            context.success = False
            context.error = "Ödeme onaylanmadı"
            self.log(
                context,
                f"OMS-P1: Ödeme reddedildi, Order {context.order.id} → CANCELLED",
                level="error",
            )
            return context

        context.order.status = OrderStatus.CREATED
        context.order.updated_at = datetime.utcnow()
        self.log(
            context,
            f"OMS-P1: Order {context.order.id} → CREATED (channel: {context.event.channel})",
        )
        return context

    def prompt_inputs(self) -> dict:
        valid_channels = {"web", "marketplace", "hepsiexpress"}
        valid_methods = {"credit_card", "bank_transfer", "wallet"}

        try:
            while True:
                channel = input("Kanal? (web / marketplace / hepsiexpress): ").strip()
                if channel in valid_channels:
                    break
                print(f"Geçersiz kanal: '{channel}'. Lütfen web, marketplace veya hepsiexpress girin.")

            items = []
            while True:
                sku = input("Ürün ekle (SKU): ").strip()

                while True:
                    raw_qty = input("Adet: ").strip()
                    try:
                        qty = int(raw_qty)
                        if qty <= 0:
                            raise ValueError
                        break
                    except ValueError:
                        print("Geçersiz adet. Sıfırdan büyük tam sayı girin.")

                while True:
                    raw_price = input("Birim fiyat: ").strip()
                    try:
                        unit_price = float(raw_price)
                        if unit_price <= 0:
                            raise ValueError
                        break
                    except ValueError:
                        print("Geçersiz fiyat. Sıfırdan büyük bir sayı girin.")

                items.append({"sku": sku, "qty": qty, "unit_price": unit_price})

                more = input("Başka ürün eklemek ister misiniz? (e/h): ").strip().lower()
                if more != "e":
                    break

            total = sum(i["qty"] * i["unit_price"] for i in items)
            print(f"─────────────────────────")
            print(f"Sipariş toplamı: {total} TL")
            print(f"─────────────────────────")

            while True:
                method = input("Ödeme yöntemi? (credit_card / bank_transfer / wallet): ").strip()
                if method in valid_methods:
                    break
                print(f"Geçersiz yöntem: '{method}'. Lütfen credit_card, bank_transfer veya wallet girin.")

            while True:
                raw = input("Ödeme tutarı: ").strip()
                try:
                    amount = float(raw)
                    if amount <= 0:
                        raise ValueError
                    break
                except ValueError:
                    print("Geçersiz tutar. Sıfırdan büyük bir sayı girin.")

            confirmed_raw = input("Ödeme onaylandı mı? (evet / hayır): ").strip().lower()
            confirmed = confirmed_raw == "evet"

        except KeyboardInterrupt:
            print("\nİptal edildi.")
            raise

        return {
            "channel": channel,
            "items": items,
            "amount": amount,
            "method": method,
            "confirmed": confirmed,
        }

    def generate_kpis(self, context: SimulationContext) -> List[KPI]:
        return [
            KPI(
                id=kid,
                process_id=self.id,
                name=KPI_REGISTRY.get(kid, {}).get("name", kid),
                value=1.0 if context.success else 0.0,
                unit="binary",
            )
            for kid in self.kpi_ids
        ]
