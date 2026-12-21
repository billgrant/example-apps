# Example Applications

Small example apps built on Chainguard Containers and Chainguard Libraries, with CI running on Chainguard Checks. Each app lives in its own folder and has its own check.

| App | Language | What it shows |
|---|---|---|
| [flask-hello](flask-hello/) | Python | Multistage build on `cgr.dev` images, dependencies from `libraries.cgr.dev` via `uv`, including a privately uploaded library |

| Library | Language | What it does |
|---|---|---|
| [bg-sysinfo](libs/bg-sysinfo/) | Python | Reports OS, user, shell, package managers, and package versions inside a container. Published as a private upload to Chainguard Repository (beta) |

## CI with Chainguard Checks

Checks run in a microVM per pull request. Configuration uses the directory layout under `.chainguard/ci/`:

```
.chainguard/ci/
├── flask-hello.yaml          # one check file per app
├── identities.yaml           # workload identity + trust (read from main, not from the PR)
├── env/
│   └── docker.yaml           # shared environment: Docker service + docker-cli-buildx
└── services/docker/
    ├── docker.yaml           # runs dockerd as a service
    └── docker.sh
```

### How credentials work

There are no stored tokens or secrets. The `cgr-pull` identity in `identities.yaml` maps to an assumable identity in the Chainguard org with `registry.pull` and `libraries.python.pull`. Checks adds the credential to requests for `cgr.dev` and `libraries.cgr.dev` on the way out of the VM, so the credential never exists inside the build.

The proxy only adds a credential to requests that carry none (or an empty `:` Basic pair). That is why the app builds use an empty netrc in CI and `authenticate = "auto"` in `pyproject.toml`. See [flask-hello/README.md](flask-hello/README.md#how-ci-builds-it).

The `trust` section limits the identity to pull requests opened by the repo owner, so PRs from forks do not get pull access.

### Adding a new app

1. Create the app folder.
2. Copy `.chainguard/ci/flask-hello.yaml` to `.chainguard/ci/<app>.yaml`.
3. Update `workdir`, the `when.changed` paths, the image tag, and the smoke-test assertion.
4. Name the check `build`. The identity's selector `"*.checks.build"` already covers it, so `identities.yaml` does not change.
5. Run `chainctl checks validate .` before pushing.

### Lessons learned during setup

- **One layout per repo.** A `.chainguard/ci.yaml` (single-file layout) next to other files in `.chainguard/` makes Checks read everything as single-file config. Use only `.chainguard/ci/`.
- **Identities come from the base branch.** Changes to `identities.yaml` must be merged to `main` before a PR can use them. An invalid file on `main` (e.g. `scopes` not written as a list) disables every identity.
- **A PR cannot remove its own checks.** Deleting a check file in a PR fails with "a change cannot deselect itself". Remove obsolete checks with a direct commit to `main`.
- **No Docker Hub.** Egress only allows Chainguard hosts. `# syntax=docker/dockerfile:1` pulls a frontend from Docker Hub, so the Dockerfiles leave it out and use the built-in frontend.
- **Test from inside a container.** Requests from the check's shell to `127.0.0.1` on a published port did not reach the app. The smoke test runs a second container with `--network container:<app>` instead.
- **Validate locally.** `chainctl checks validate .` and `chainctl checks explain` catch config errors without using a run.
- **chainctl needs its own destination.** The Checks proxy only adds credentials to outgoing requests, but `chainctl` refuses to start without a session. Adding `console-api.enforce.dev` to the identity (and to egress) gives `chainctl` a session inside the check. `cgruser.dev` is not a supported destination yet.
- **Private uploads resolve like any other package.** A privately uploaded Python package is served on the `python-remediated` index as well as `python`, so no index changes were needed. `chainctl libraries verify` reports it as 0% built by Chainguard, which is expected.
- **Report coverage, don't gate on it.** `chainctl libraries verify --help` says the count is informational and not meant to gate builds, so the check keeps `COVERAGE_MODE: report`.

## Roadmap

- [x] Build and smoke-test flask-hello in Chainguard Checks
- [x] Coverage check: run `chainctl libraries verify` on the app's venv and report how many packages Chainguard built (7 of 8: `bg-sysinfo` is a private upload, not built by Chainguard)
- [ ] Move dependency resolution to Chainguard Repository
- [x] Publish `bg-sysinfo` as a private upload and consume it from flask-hello
- [ ] Publish private uploads from CI: a separate identity with publish rights, allowed only on `main`, that runs `uv publish` for `bg-sysinfo` from a check
- [ ] Upstream comparison: build flask-hello on an upstream Python base image and show its `bg-sysinfo` report next to the Chainguard one (OS, user, shell, package managers, package versions)
- [ ] Upload the flask-hello image to Chainguard Repository private image uploads (`cgruser.dev`). Checks does not support `cgruser.dev` as an identity destination yet, so start with a push from a laptop
- [ ] Add more example apps
