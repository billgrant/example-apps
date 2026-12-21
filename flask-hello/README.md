# flask-hello

A minimal Flask app whose dependencies come from Chainguard Libraries (`libraries.cgr.dev`), built into a multistage image on Chainguard Containers. The `/` route reports what is inside the running container, using [bg-sysinfo](../libs/bg-sysinfo/), a library published to the org's private Python index.

- **Builder stage:** `cgr.dev/<org>/python:3.13-dev` (includes `uv`) installs dependencies into `/app/.venv`.
- **Runtime stage:** `cgr.dev/<org>/python:3.13` (distroless, runs as `nonroot`) gets only the venv and `main.py`.
- **Indexes:** the remediated index (`python-remediated`) first, then the main Python index (`python`), using `unsafe-first-match`.

## Build and run locally

0. Change into the project directory

```
cd flask-hello
```

1. Create a Python pull token (swap in your org for --parent)

```
chainctl auth pull-token --repository=python --parent=<your-org> -o json > /tmp/creds.json
```

2. Turn it into a netrc file

```
printf 'machine libraries.cgr.dev login %s password %s\n' \
  "$(jq -r .identity_id /tmp/creds.json)" "$(jq -r .token /tmp/creds.json)" > /tmp/netrc
chmod 600 /tmp/netrc
```

3. Build with the secret

```
docker build \
  --build-arg CG_ORG=<your-org> \
  --secret id=netrc,src=/tmp/netrc \
  -t flask-hello .
```

The netrc is mounted only for the `uv sync` step and is never written to an image layer.

4. Run the container

```
docker run --rm -p 5001:5001 flask-hello
```

5. Test

```
curl http://localhost:5001
```

Expected output:

```
Hello, World!

os:          Chainguard
runtime:     python 3.13.18
user:        nonroot (uid 65532)
shell:       none
packages:    none
flask:       3.1.3
werkzeug:    3.1.9
bg-sysinfo:  0.1.0
```

6. Clean up the credentials

```
rm -f /tmp/creds.json /tmp/netrc
```

## How CI builds it

The check is defined in [`.chainguard/ci/flask-hello.yaml`](../.chainguard/ci/flask-hello.yaml) and runs on pull requests that change this folder or the shared Checks config. It:

1. Writes an **empty** netrc and passes it as the build secret.
2. Builds the image with `CG_ORG` set from the check's `ORG` variable.
3. Starts the container and requests `/` from a second container that shares its network.
4. Passes if the response contains `Hello, World!`.

Why the empty netrc and `authenticate = "auto"`:

- In Checks, the proxy adds the real credential only to requests that carry no credential. A placeholder login would be forwarded as-is and rejected with a 401.
- With `authenticate = "always"`, `uv` refuses to send a request when it finds no credentials ("Missing credentials"), so the request never reaches the proxy.
- With `authenticate = "auto"`, `uv` uses netrc credentials when they exist (local builds) and sends none otherwise (CI), so both cases work.

## Notes

- The Dockerfile has no `# syntax=` line because the check cannot reach Docker Hub. The built-in frontend supports the secret and cache mounts used here.
- `# check=skip=InvalidDefaultArgInFrom` silences a build warning caused by `CG_ORG` having no default. The missing default is intentional so a build without `--build-arg CG_ORG=...` fails instead of pulling from the wrong org.
- `app.run()` uses Flask's development server. For anything beyond a demo, add a WSGI server such as gunicorn.
