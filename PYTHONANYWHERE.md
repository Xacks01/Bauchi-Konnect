# PythonAnywhere free demonstration

Choose one free web app with manual WSGI configuration. Use a Python version supported by PythonAnywhere. Enable **Force HTTPS** in the Web tab before sharing the link. The free plan has a one-month app expiry and a disk quota. This demo uses offline guidance and fictional data only.

From your PythonAnywhere Bash console:

```sh
git clone https://github.com/Xacks01/Bauchi-Konnect.git
mkdir -m 700 -p "$HOME/.bauchi-demo"
python3 - <<'PY'
import getpass, json, os
from pathlib import Path
folder = Path.home() / ".bauchi-demo"
access = getpass.getpass("Reviewer access password: ")
officer = getpass.getpass("Officer password: ")
if min(len(access), len(officer)) < 16 or access == officer:
    raise SystemExit("Choose two distinct passwords of at least 16 characters.")
path = folder / "config.json"
with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
    json.dump(dict(access_password=access, officer_password=officer), f)
PY
```

In the Web tab, open the generated WSGI configuration file. Replace the default example with:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Bauchi-Konnect"))
from pythonanywhere_wsgi import make_application

application = make_application(Path.home() / ".bauchi-demo" / "config.json")
```

Reload the web app. Access the protected app with username `demo` and the reviewer access password. Use the separate officer password for officer login. Keep both passwords outside GitHub and chat. The case database is stored beside the private configuration. Submit a fictional report, update it as an officer, reload the app and verify that tracking retains the record.
