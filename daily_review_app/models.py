from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WindowEvent:
    app: str
    title: str
    start: datetime
    end: datetime
    duration_seconds: float

    def to_dict(self) -> dict:
        return {
            "app": self.app,
            "title": self.title,
            "start": self.start.isoformat(),
            "end": self.end.isoformat(),
            "duration_seconds": round(self.duration_seconds, 2),
        }


@dataclass(frozen=True)
class TimeSegment:
    name: str
    start: datetime
    end: datetime


@dataclass
class AggregatedActivity:
    app: str
    title: str
    count: int
    duration_seconds: float
    first_start: datetime
    last_end: datetime

    def to_dict(self) -> dict:
        return {
            "app": self.app,
            "title": self.title,
            "count": self.count,
            "duration_seconds": round(self.duration_seconds, 2),
            "first_start": self.first_start.isoformat(),
            "last_end": self.last_end.isoformat(),
        }
