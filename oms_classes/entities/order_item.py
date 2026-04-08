from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import List

from oms_classes.entities.order_item_line import OrderItemLine


@dataclass
class OrderItem:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    order_id: str = ""
    sku: str = ""
    qty: int = 0
    unit_price: float = 0.0
    barcode: str = ""
    lines: List[OrderItemLine] = field(default_factory=list)
