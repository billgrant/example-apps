"""Report what a running container actually contains.

Useful for comparing the same app built on different base images: which OS,
which user it runs as, whether a shell or package managers are present, and
which versions of key Python packages were installed.
"""

from __future__ import annotations

import os
import platform
import shutil
from importlib import metadata
from typing import Iterable

__all__ = ["collect", "render"]

# Package managers worth noticing in a runtime image. Their presence widens what
# an attacker can do after getting code execution.
PACKAGE_MANAGERS = ("apt", "apk", "dnf", "yum", "pip", "uv")


def _os_name(path: str = "/etc/os-release") -> str:
    try:
        with open(path, encoding="utf-8") as f:
            fields = dict(
                line.rstrip("\n").split("=", 1) for line in f if "=" in line
            )
    except OSError:
        return platform.system()
    return fields.get("PRETTY_NAME", fields.get("NAME", platform.system())).strip('"')


def _user() -> str:
    uid = os.getuid()
    try:
        import pwd

        name = pwd.getpwuid(uid).pw_name
    except (ImportError, KeyError):
        name = "unknown"
    return f"{name} (uid {uid})"


def _shell() -> str:
    return "/bin/sh present" if os.path.exists("/bin/sh") else "none"


def _package_managers() -> str:
    found = [pm for pm in PACKAGE_MANAGERS if shutil.which(pm)]
    return ", ".join(found) + " present" if found else "none"


def _version(dist: str) -> str:
    try:
        return metadata.version(dist)
    except metadata.PackageNotFoundError:
        return "not installed"


def collect(packages: Iterable[str] = ()) -> dict[str, str]:
    """Return an ordered mapping of report fields to values.

    ``packages`` names Python distributions whose installed versions to include.
    """
    info = {
        "os": _os_name(),
        "runtime": f"python {platform.python_version()}",
        "user": _user(),
        "shell": _shell(),
        "packages": _package_managers(),
    }
    for dist in packages:
        info[dist] = _version(dist)
    return info


def render(info: dict[str, str]) -> str:
    """Format ``collect()`` output as aligned ``key: value`` lines."""
    width = max(map(len, info), default=0) + 1
    return "\n".join(f"{k + ':':<{width}}  {v}" for k, v in info.items())
