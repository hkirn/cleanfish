"""Interface between the app and the cloud of a manufacturer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any

from .errors import NoMapError, NotAllowedError

if TYPE_CHECKING:
    from collections.abc import Callable

    from .models import Cleaning, Command, Robot, RobotMap, RobotStatus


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

    async def station_tasks(self, robot: Robot) -> tuple[str, ...]:
        """Read what the station can do now.

        Args:
            robot: Robot from :meth:`robots`.

        Returns:
            Names from models.STATION_TASKS; empty while the robot is not resting in its
            station.
        """
        return ()

    async def start_station_task(self, robot: Robot, task: str) -> None:
        """Let the station do something, sent exactly once.

        Args:
            robot: Robot from :meth:`robots`.
            task: Name that :meth:`station_tasks` has just returned.

        Raises:
            NotConfirmedError: It is unknown whether the robot got it.
        """
        raise NotAllowedError

    async def wait_for_station_task(self, robot: Robot, task: str) -> bool:
        """Wait some seconds until the robot reports that a task has begun; only reads.

        Args:
            robot: Robot from :meth:`robots`.
            task: The task that was sent.

        Returns:
            False if it was not reported in time.
        """
        return False

    async def reset_consumable(self, robot: Robot, name: str) -> None:
        """Set the counter of a part back to 100 %, sent exactly once. Cannot be undone.

        Args:
            robot: Robot from :meth:`robots`.
            name: Key of RobotStatus.consumables.

        Raises:
            NotConfirmedError: It is unknown whether the robot got it.
        """
        raise NotAllowedError

    @abstractmethod
    async def map(self, robot: Robot, wall: tuple[int, int, int]) -> RobotMap:
        """Read the map; may take long and run at the same time as other methods.

        Args:
            robot: Robot from :meth:`robots`.
            wall: Color (red, green, blue) of the walls, fits the background.

        Raises:
            NoMapError: The robot sent no usable map.
        """

    async def history(self, robot: Robot) -> list[Cleaning]:
        """List the last cleanings, the newest first; may run at the same time as others.

        Args:
            robot: Robot from :meth:`robots`.
        """
        return []

    async def cleaning_map(
        self, robot: Robot, cleaning_id: str, wall: tuple[int, int, int]
    ) -> RobotMap:
        """Read the map of a finished cleaning; may run at the same time as others.

        Args:
            robot: Robot from :meth:`robots`.
            cleaning_id: Cleaning.id from the last :meth:`history`.
            wall: Color of the walls, see :meth:`map`.

        Raises:
            NoMapError: There is no usable map of it.
        """
        raise NoMapError

    @abstractmethod
    async def run(self, robot: Robot, command: Command) -> None:
        """Send a command exactly once.

        Args:
            robot: Robot from :meth:`robots`.
            command: What to do. The caller has checked RobotStatus.actions.

        Raises:
            NotConfirmedError: It is unknown whether the robot got the command.
        """

    async def clean_rooms(self, robot: Robot, rooms: list[int]) -> None:
        """Clean single rooms with the current settings, sent exactly once.

        Args:
            robot: Robot from :meth:`robots`.
            rooms: Ids of rooms from the last :meth:`map`. The caller has checked
                RobotStatus.can_clean_rooms.

        Raises:
            NotAllowedError: The last map does not have these rooms or cannot be used for
                this; nothing was sent.
            NotConfirmedError: It is unknown whether the robot got it.
        """
        raise NotAllowedError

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
