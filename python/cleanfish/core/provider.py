"""Interface between the app and the cloud of a manufacturer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import Command, Robot, RobotStatus


class RobotProvider(ABC):
    """Access to the robots of one account. All methods raise only RobotError.

    Attributes:
        id: Id used by QML to choose the provider.
    """

    id: str

    @abstractmethod
    def __init__(self, settings: dict[str, str]) -> None:
        """Prepare the access without connecting.

        Args:
            settings: Values of the login form, depends on the provider.
        """

    @abstractmethod
    async def robots(self) -> list[Robot]:
        """Log in if necessary and list the robots of the account."""

    @abstractmethod
    async def status(self, robot: Robot) -> RobotStatus:
        """Read the current status.

        Args:
            robot: Robot from :meth:`robots`.
        """

    @abstractmethod
    async def run(self, robot: Robot, command: Command) -> None:
        """Send a command exactly once.

        Args:
            robot: Robot from :meth:`robots`.
            command: What to do. The caller has checked RobotStatus.actions.

        Raises:
            NotConfirmedError: It is unknown whether the robot got the command.
        """

    @abstractmethod
    async def close(self) -> None:
        """Close connections and forget the login."""
