"""Queue stored as one name per line.

The HTTP server must call these functions. Tests call them directly,
with a temporary directory, and do not start Docker.
"""

from __future__ import annotations

import fcntl
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def queue_lock(path: str | Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    lock_path = path.with_suffix(path.suffix + ".lock")

    with open(lock_path, "a") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock_file, fcntl.LOCK_UN)


def join(path: str | Path, name: str) -> int:
    """Append one person and return the ticket number.

    The ticket number is how many names are in the file after this join.
    Strip spaces around the name before storing it.
    Raise ValueError, and do not create or change the file, when the
    stripped name is empty, longer than 40 characters, or the original
    name contains a newline.
    """
    with queue_lock(path):
        if not isinstance(name, str) or "\n" in name or "\r" in name:
            raise ValueError("invalid name")

        name = name.strip()
        if not name or len(name) > 40:
            raise ValueError("invalid name")

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as file:
            file.write(name + "\n")

        with path.open("r", encoding="utf-8") as file:
            return sum(1 for _ in file)



def take(path: str | Path) -> str:
    """Remove and return the first name.

    Raise LookupError when the file is missing or has no names.
    """
    with queue_lock(path):
        path = Path(path)
        try:
            with path.open("r", encoding="utf-8") as file:
                names = file.readlines()
        except FileNotFoundError as exc:
            raise LookupError("empty queue") from exc

        if not names:
            raise LookupError("empty queue")

        fd, temp_path = tempfile.mkstemp(dir=path.parent)

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as file:
                file.writelines(names[1:])

            os.replace(temp_path, path)
            return names[0].rstrip("\n")
        except:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            raise

#pull request test
