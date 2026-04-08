from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import List

from oms_classes.order_item_line import OrderItemLine


@dataclass
class OrderItem:
    order_id: str
    sku: str
    barcode: str
    qty: int
    unit_price: float
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    lines: List[OrderItemLine] = field(default_factory=list)
