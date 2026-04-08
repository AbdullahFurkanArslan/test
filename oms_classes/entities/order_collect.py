from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from oms_classes.entities.enums import OrderCollectStatus
from oms_classes.entities.order_package import OrderPackage


@dataclass
class OrderCollect:
    order_id: str
    status: OrderCollectStatus
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    packages: List[OrderPackage] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
