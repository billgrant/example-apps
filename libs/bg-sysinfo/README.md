# bg-sysinfo

A small, dependency-free Python library that reports what a running container contains. It's meant for comparing the same app built on different base images.

```python
from bg_sysinfo import collect, render

print(render(collect(["flask", "werkzeug"])))
```

Example output on a Chainguard Python image:

```
os:        Chainguard
runtime:   python 3.13.18
user:      nonroot (uid 65532)
shell:     none
packages:  none
flask:     3.1.3
werkzeug:  3.1.9
```

| Field | Source |
|---|---|
| `os` | `PRETTY_NAME` from `/etc/os-release` |
| `runtime` | Python interpreter version |
| `user` | Effective user name and uid |
| `shell` | Whether `/bin/sh` exists |
| `packages` | Which of `apt`, `apk`, `dnf`, `yum`, `pip`, `uv` are on `PATH` |
| one line per name passed to `collect()` | Installed version from package metadata |

## Distribution

The library is not on PyPI. It's published to this org's private Python index in Chainguard Repository, and apps install it from `libraries.cgr.dev` like any other dependency. Each released version is permanent, so bump `version` in `pyproject.toml` for every change.

### Releasing

1. Bump `version` in `pyproject.toml` and open a pull request. The `build` check builds the package, runs the wheel, and says whether merging will publish.
2. Merge it. The `publish` check uploads the new version from `main`, and skips a version that is already published.

Both checks are in [`.chainguard/ci/bg-sysinfo.yaml`](../../.chainguard/ci/bg-sysinfo.yaml).
