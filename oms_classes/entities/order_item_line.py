from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from oms_classes.entities.enums import OrderItemLineStatus


@dataclass
class OrderItemLine:
    order_id: str
    order_item_id: str
    sku: str
    barcode: str
    status: OrderItemLineStatus
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
