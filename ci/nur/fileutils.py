import json
import os
import shutil
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Generator, Union

PathType = Union[str, Path]


def to_path(path: PathType) -> Path:
    if isinstance(path, Path):
        return path
    else:
        return Path(path)


def write_json_file(data: Any, path: PathType) -> None:
    path = to_path(path)
    # Write to a temporary file in the same directory first, then atomically
    # rename it into place. This avoids leaving a partially-written or
    # corrupted JSON file if the process is interrupted mid-write.
    f = NamedTemporaryFile(
        mode="w+", prefix=path.name, dir=str(path.parent), delete=False
    )
    try:
        json.dump(data, f, indent=2, sort_keys=True)
        f.flush()
        # Ensure the data is physically written to disk before the rename.
        os.fsync(f.fileno())
        f.close()
        # os.replace is atomic on both POSIX and Windows and overwrites the
        # destination if it already exists.
        os.replace(f.name, str(path))
    except BaseException:
        # Clean up the temporary file on any failure so we don't leak it.
        f.close()
        if os.path.exists(f.name):
            os.unlink(f.name)
        raise


@contextmanager
def chdir(dest: PathType) -> Generator[None, None, None]:
    previous = os.getcwd()
    os.chdir(to_path(dest))
    try:
        yield
    finally:
        os.chdir(previous)
