# Python Version Compatibility

## Issue

If you're encountering build errors with `pydantic-core`, it's likely due to Python version compatibility.

## Recommended Python Version

**Python 3.11** is the recommended version for this project.

## If You're Using Python 3.13

Python 3.13 is very new and some packages (like older versions of pydantic-core) may not have pre-built wheels yet, requiring compilation from source which can fail.

### Solution 1: Use Python 3.11 (Recommended)

1. Install Python 3.11 if you don't have it:
   ```bash
   # On macOS with Homebrew
   brew install python@3.11
   
   # Or use pyenv
   pyenv install 3.11.9
   pyenv local 3.11.9
   ```

2. Create a new virtual environment with Python 3.11:
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

### Solution 2: Use Python 3.12

Python 3.12 should also work:
```bash
python3.12 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Solution 3: Update to Latest Pydantic (for Python 3.13)

If you must use Python 3.13, try updating to the latest Pydantic:
```bash
pip install --upgrade pip
pip install "pydantic>=2.10.0" "pydantic-core>=2.23.0"
pip install -r requirements.txt
```

## Verify Your Python Version

```bash
python --version
# Should show: Python 3.11.x or Python 3.12.x
```

## Check Virtual Environment

Make sure you're using the correct Python in your venv:
```bash
which python
# Should point to your venv's Python
```

