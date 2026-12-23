"""Providers known to the app."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .demo import DemoProvider
from .dreame import DreameProvider

if TYPE_CHECKING:
    from cleanfish.core.provider import RobotProvider

PROVIDERS: dict[str, type[RobotProvider]] = {p.id: p for p in (DreameProvider, DemoProvider)}
