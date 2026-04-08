from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List

from oms_classes.entities.enums import OrderCollectStatus


@dataclass
class OrderPackage:
    order_id: str
    order_collect_id: str
    status: OrderCollectStatus
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    line_ids: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
