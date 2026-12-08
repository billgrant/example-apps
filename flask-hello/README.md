# flask-hello

A minimal Flask app whose dependencies come from Chainguard Libraries (`libraries.cgr.dev`), built into a multistage image on Chainguard Containers.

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
Hello, World! (deps from libraries.cgr.dev)
```

6. Clean up the credentials

```
rm -f /tmp/creds.json /tmp/netrc
```
