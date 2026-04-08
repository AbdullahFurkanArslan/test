from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional

from oms_classes.entities.enums import ReturnPackageStatus


@dataclass
class ReturnPackage:
    order_id: str
    status: ReturnPackageStatus
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    line_ids: List[str] = field(default_factory=list)
    reason: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
