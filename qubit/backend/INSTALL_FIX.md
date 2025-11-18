# Installation Fix for Python 3.13

## Problem

You're using Python 3.13, which is very new. The pinned versions in `requirements.txt` (pydantic 2.5.0) don't have pre-built wheels for Python 3.13, causing build failures.

## Solution Options

### Option 1: Use Python 3.11 (Recommended - Most Stable)

The project was designed for Python 3.11. This is the most reliable option:

```bash
# Install Python 3.11 (if not already installed)
# macOS with Homebrew:
brew install python@3.11

# Or use pyenv:
pyenv install 3.11.9
pyenv local 3.11.9

# Create new venv with Python 3.11
cd qubit/backend
rm -rf venv  # Remove old venv if exists
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Option 2: Use Updated Requirements (For Python 3.13)

I've updated `requirements.txt` to use newer versions that support Python 3.13. Try:

```bash
cd qubit/backend
source venv/bin/activate  # or create new venv
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

If that still fails, try installing pydantic separately first:

```bash
pip install --upgrade pip
pip install "pydantic>=2.10.0" "pydantic-core>=2.23.0"
pip install -r requirements.txt
```

### Option 3: Use Python 3.12

Python 3.12 is also well-supported:

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Verify Installation

After installation, verify it works:

```bash
python --version  # Should show 3.11.x, 3.12.x, or 3.13.x
python -c "import pydantic; print(pydantic.__version__)"
python -c "import fastapi; print(fastapi.__version__)"
```

## If Issues Persist

1. **Clear pip cache:**
   ```bash
   pip cache purge
   ```

2. **Install without cache:**
   ```bash
   pip install --no-cache-dir -r requirements.txt
   ```

3. **Install packages one by one to identify the problematic one:**
   ```bash
   pip install fastapi
   pip install uvicorn[standard]
   pip install pydantic
   # etc.
   ```

## Recommended: Use Python 3.11

For the most stable experience, I strongly recommend using Python 3.11 as specified in the original requirements. Python 3.13 is very new and some packages may still have compatibility issues.

