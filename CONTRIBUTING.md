# Contributing

## Local setup

Create an isolated environment and install the project dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Before committing

Run the checks relevant to the change:

```powershell
python -m compileall -q .
python -m pytest -q
```

For GUI changes, also launch the application and manually verify the affected
workflow with a representative Gerber or Excellon file.
