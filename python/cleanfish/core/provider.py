"""Interface between the app and the cloud of a manufacturer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from collections.abc import Callable

    from .models import Command, Robot, RobotMap, RobotStatus


class RobotProvider(ABC):
    """Access to the robots of one account. All methods raise only RobotError.

    Attributes:
        id: Id used by QML to choose the provider.
        has_login: Whether there is a login that can be saved.
    """

    id: str
    has_login = True

    @abstractmethod
    def __init__(
        self,
        settings: dict[str, Any],
        on_login: Callable[[dict[str, Any]], None] = lambda saved: None,
    ) -> None:
        """Prepare the access without connecting.

        Args:
            settings: Values of the login form, depends on the provider,
                or a saved login from ``on_login``.
            on_login: Called with everything needed to continue later without
                password (JSON values) whenever that has changed. Older values
                may no longer work.
        """

    @abstractmethod
    async def robots(self) -> list[Robot]:
        """Log in if necessary and list the robots of the account."""

    @abstractmethod
    async def status(self, robot: Robot) -> RobotStatus:
        """Read the current status, as fast as possible without ``consumables``.

        Args:
            robot: Robot from :meth:`robots`.
        """

    async def consumables(self, robot: Robot) -> dict[str, dict[str, int | None]]:
        """Read RobotStatus.consumables; they change slowly and are read seldom.

        Args:
            robot: Robot from :meth:`robots`.

        Returns:
            Empty if the robot has none.
        """
        return {}

    @abstractmethod
    async def map(self, robot: Robot, wall: tuple[int, int, int]) -> RobotMap:
        """Read the map; may take long and run at the same time as other methods.

        Args:
            robot: Robot from :meth:`robots`.
            wall: Color (red, green, blue) of the walls, fits the background.

        Raises:
            NoMapError: The robot sent no usable map.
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
    async def change(self, robot: Robot, setting: str, value: str) -> None:
        """Change a setting of the robot, sent exactly once.

        Args:
            robot: Robot from :meth:`robots`.
            setting: Key of RobotStatus.choices.
            value: One of its values. The caller has checked that.

        Raises:
            NotConfirmedError: It is unknown whether the robot got it.
        """

    @abstractmethod
    async def close(self) -> None:
        """Close connections and forget the login."""
