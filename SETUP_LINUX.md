# ORCHID Linux Setup

## Install

1. Copy the ORCHID project folder to the Linux computer.
2. Make sure Python 3 and its `venv` support are installed.
3. Open a terminal in the ORCHID folder and run:

   ```sh
   ./setup/install-linux.sh
   ```

The installer creates a project-local `.venv` and installs the dependencies
from `requirements.txt` there. It does not change the system Python.

If the installer says it cannot create the environment, install the Python
`venv` package provided by your Linux distribution and run it again. On
Debian or Ubuntu, use:

```sh
sudo apt install python3-venv
```

## Start ORCHID

Run:

```sh
./start-dashboard.sh
```

The launcher uses the project-local environment when available. For automatic
startup at login, run:

```sh
./setup/install-autostart-linux.sh
```

The auto-start installer also uses the project-local environment when it exists.
