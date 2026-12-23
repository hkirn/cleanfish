"""Errors that every provider reports. QML translates their ``code``."""


class RobotError(Exception):
    """Base class.

    Attributes:
        code: Identifies the error for QML.
    """

    code = "server"


class LoginError(RobotError):
    """The login was refused or has expired."""

    code = "auth"


class NoConnectionError(RobotError):
    """The server could not be reached."""

    code = "no_connection"


class RateLimitedError(RobotError):
    """The server refuses requests for a while."""

    code = "rate_limited"


class UnavailableError(RobotError):
    """The robot does not answer."""

    code = "unavailable"


class NoRobotError(RobotError):
    """The account contains no robot vacuum."""

    code = "no_robot"


class NotAllowedError(RobotError):
    """The command makes no sense or is not safe in the current state; it was not sent."""

    code = "not_allowed"


class RefusedError(RobotError):
    """The robot refused the command."""

    code = "refused"


class NotConfirmedError(RobotError):
    """The command was sent without an answer. Never repeat it automatically."""

    code = "not_confirmed"
