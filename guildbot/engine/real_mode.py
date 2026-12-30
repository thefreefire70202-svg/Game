"""Safe boundary for future authorized game integrations."""
class RealModeUnavailable(RuntimeError):
    pass

class RealGameAdapter:
    """No unofficial endpoints or game automation are assumed.

    Implement this interface only when an official, documented API and permission
    to use it are available. It intentionally performs no network calls.
    """
    def connect(self) -> None:
        raise RealModeUnavailable(
            "Real mode is not connected: no authorized, documented game API is configured. "
            "Use simulation mode for local testing."
        )
