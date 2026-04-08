from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, List, Optional

from oms_classes.entities.order import Order
from oms_classes.processes.kpis import KPI


@dataclass
class LogEntry:
    timestamp: datetime
    process_id: str
    message: str
    level: str  # "info" | "warning" | "error"


@dataclass
class BaseEvent:
    channel: str
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    occurred_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class SimulationContext:
    order: Order
    event: BaseEvent
    logs: List[LogEntry] = field(default_factory=list)
    success: bool = True
    error: Optional[str] = None


class BaseProcess(ABC):
    id: str
    name: str
    source_status: Any
    target_status: Any
    current_behavior: str
    ideal_behavior: str
    kpi_ids: List[str] = []

    @abstractmethod
    def execute(self, context: SimulationContext) -> SimulationContext:
        ...

    @abstractmethod
    def prompt_inputs(self) -> dict:
        """
        Kullanıcıdan gerekli inputları interaktif olarak toplar.
        Dönen dict, simulate.py tarafından run_process()'e geçilir.
        """
        ...

    @abstractmethod
    def generate_kpis(self, context: SimulationContext) -> List[KPI]:
        """Process tamamlandıktan sonra ilgili KPI'ları üretir ve liste olarak döner."""
        ...

    def log(self, context: SimulationContext, message: str, level: str = "info") -> None:
        context.logs.append(LogEntry(
            timestamp=datetime.utcnow(),
            process_id=self.id,
            message=message,
            level=level,
        ))
