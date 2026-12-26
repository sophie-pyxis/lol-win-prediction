"""Keep every test on this computer.

What it does: refuses network connections while a test runs.
Who calls it: pytest, before each test.
What it returns: nothing; a test that tries to connect fails at once.

    test -> socket.connect() -> AssertionError
"""

# The lowest level of the network in Python; everything else is built on it.
import socket

# Types for the replaced method.
from typing import NoReturn

# pytest replaces the method and puts it back afterwards.
import pytest


# autouse means that no test can forget it.
@pytest.fixture(autouse=True)
def no_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make every connection fail, so the promise "runs offline" is checked."""

    # Stands in for the real method.
    def refuse(*_: object) -> NoReturn:
        """Stop the test that tried to connect."""
        # The words tell the author what to remove.
        raise AssertionError("this project never uses the network")

    # The replacement ends with the test.
    monkeypatch.setattr(socket.socket, "connect", refuse)
