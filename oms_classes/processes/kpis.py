from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class KPI:
    id: str
    process_id: str
    name: str
    value: Optional[float] = None
    unit: Optional[str] = None
    computed_at: datetime = field(default_factory=datetime.utcnow)
