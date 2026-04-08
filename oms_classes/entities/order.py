from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from oms_classes.entities.enums import OrderStatus
from oms_classes.entities.order_item import OrderItem
from oms_classes.entities.order_item_line import OrderItemLine
from oms_classes.entities.order_collect import OrderCollect
from oms_classes.entities.return_package import ReturnPackage


@dataclass
class OrderCustomer:
    order_id: str
    name: str
    email: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    phone: Optional[str] = None


@dataclass
class OrderAddress:
    order_id: str
    full_name: str
    address_line: str
    city: str
    district: str
    postal_code: str
    country: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class Order:
    status: OrderStatus
    channel: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    items: List[OrderItem] = field(default_factory=list)
    collect: Optional[OrderCollect] = None
    customer: Optional[OrderCustomer] = None
    address: Optional[OrderAddress] = None
    returns: List[ReturnPackage] = field(default_factory=list)
    line_index: Dict[str, OrderItemLine] = field(default_factory=dict)
