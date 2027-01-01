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


class LoginLockedError(RobotError):
    """The saved login has to be released with the device lock first."""

    code = "locked"


class NotReleasedError(RobotError):
    """The saved login could not be read, e.g. because the user refused it."""

    code = "not_released"


class NotSavedError(RobotError):
    """The login could not be stored or deleted; it only counts until the app is closed."""

    code = "not_saved"


class NoConnectionError(RobotError):
    """The server could not be reached."""

    code = "no_connection"


class NoAnswerError(RobotError):
    """The server was reached but does not answer, e.g. during an outage."""

    code = "no_answer"


class RateLimitedError(RobotError):
    """The server refuses requests for a while."""

    code = "rate_limited"


class UnavailableError(RobotError):
    """The robot does not answer."""

    code = "unavailable"


class NoMapError(RobotError):
    """The robot sent no usable map."""

    code = "no_map"


class NoRobotError(RobotError):
    """The account contains no robot vacuum."""

    code = "no_robot"


class NotAllowedError(RobotError):
    """The command makes no sense or is not safe in the current state; it was not sent."""

    code = "not_allowed"


class WashIntervalError(RobotError):
    """The mops are washed too seldom for the humidity "wet"; nothing was sent."""

    code = "wash_interval"


class RefusedError(RobotError):
    """The robot refused the command."""

    code = "refused"


class NotConfirmedError(RobotError):
    """The command was sent without an answer. Never repeat it automatically."""

    code = "not_confirmed"


class NotStartedError(RobotError):
    """A task of the station was sent, but the robot does not report that it has begun."""

    code = "not_started"


class NotArrivedError(RobotError):
    """Like NotConfirmedError, but the status read afterwards shows no effect."""

    code = "not_arrived"
