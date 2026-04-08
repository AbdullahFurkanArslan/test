from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class OrderItemInput:
    sku: str
    qty: int
    unit_price: float


@dataclass
class Payment:
    amount: float
    method: str       # "credit_card" | "bank_transfer" | "wallet"
    confirmed: bool   # dışarıdan gelen onay


@dataclass
class PaymentInput:
    amount: float
    method: str  # "credit_card" | "bank_transfer" | "wallet"


@dataclass
class SimulatorInput:
    channel: str                 # "web" | "marketplace" | "hepsiexpress"
    items: List[OrderItemInput]
    payment: Payment
