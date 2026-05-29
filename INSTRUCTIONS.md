# termplotx — Complete build & publish guide (0% → `pip install termplotx`)

This is the end-to-end walkthrough, written for **Windows 11 + PowerShell +
Python 3.14 + VS Code**, GitHub user **`amanmukati09`**, repo **`termplot`**,
package **`termplotx`**.

Every step has copy-paste commands. There are **two publishing paths** and you
can use either (or both):

- **Path A — Automated:** GitHub Actions builds and publishes when you push a
  git tag. Set it up once; future releases are one command.
- **Path B — Manual:** you build and upload from your laptop with `twine`.

> If you already have this folder (you do), you can skip straight to
> [Step 4](#step-4--git--github) and just push + publish. Steps 0–3 document how
> it was built so you can reproduce it from an empty folder.

---

## ⚠️ Step 0 — Security first (do this now)

You shared a PyPI API token in plain text. **Treat it as compromised.**

1. Go to <https://pypi.org/manage/account/token/> and **delete** that token.
2. Do **not** put any token in the code, in `pyproject.toml`, in `.pypirc`
   committed to git, or anywhere tracked. Tokens live only in:
   - GitHub **Actions Secrets** (Path A), or
   - your local `%USERPROFILE%\.pypirc` which is **git-ignored** (Path B).
3. You'll generate fresh, **project-scoped** tokens in [Step 5](#step-5--pypi-accounts--api-tokens).

---

## Prerequisites

Check you have everything (PowerShell):

```powershell
py --version        # Python 3.14.x
git --version       # any recent git
```

- A GitHub account: **amanmukati09** (email: amanmukati2002@gmail.com)
- A PyPI account: <https://pypi.org/account/register/>
- A TestPyPI account (separate!): <https://test.pypi.org/account/register/>

---

## Step 1 — Project layout (reference)

```
termplot/                     <- repo root (folder name can be anything)
├─ termplotx/                 <- the importable package (pip install termplotx)
│  ├─ __init__.py             <- public API + __version__
│  ├─ cli.py                  <- `termplotx` command
│  ├─ py.typed                <- marks the package as typed (Pylance/mypy)
│  ├─ _core/                  <- terminal, color, symbols, canvas, scale, frame
│  ├─ _charts/                <- sparkline, line, bar, histogram, scatter, heatmap, live
│  └─ _io/                    <- csv/tsv/json/txt/stdin loaders
├─ tests/                     <- pytest suite (85 tests)
├─ examples/                  <- demo_all.py, live_demo.py, sample data
├─ .github/workflows/         <- ci.yml, publish.yml
├─ .vscode/                   <- Pylance settings
├─ pyproject.toml             <- all packaging metadata
├─ README.md                  <- shown on PyPI
├─ CHANGELOG.md
├─ LICENSE                    <- MIT
├─ MANIFEST.in
└─ .gitignore
```

---

## Step 2 — Local environment

From the repo root:

```powershell
# Create and activate a virtual environment
py -m venv .venv
.\.venv\Scripts\Activate.ps1
# If activation is blocked, allow scripts for this session:
#   Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned

# Upgrade tooling and install the package in editable mode with dev extras
python -m pip install --upgrade pip setuptools wheel build twine
pip install -e ".[dev]"
```

In VS Code: `Ctrl+Shift+P` → **Python: Select Interpreter** → choose
`.venv`. Pylance will then resolve `termplotx` and type hints.

---

## Step 3 — Verify locally

```powershell
# Run the test suite (should be all green)
pytest

# See every chart type
$env:PYTHONUTF8 = "1"          # ensures block glyphs render in the console
python examples\demo_all.py

# Try the CLI
termplotx sparkline 1 5 3 9 2 7
termplotx plot examples\sample.csv

# Build the distribution and validate metadata
python -m build
twine check dist/*
```

`twine check` must say **PASSED** for both files before you publish.

> **UTF-8 tip:** the classic Windows console (cp1252) can't print block/braille
> glyphs and will raise `UnicodeEncodeError`. Set `$env:PYTHONUTF8 = "1"` (or use
> Windows Terminal, which is UTF-8 by default). `termplotx` auto-falls back to
> ASCII when it detects a non-UTF stream, so piping to files is always safe.

---

## Step 4 — Git & GitHub

### 4.1 One-time git identity (skip if already set)

```powershell
git config --global user.name  "Aman Mukati"
git config --global user.email "amanmukati2002@gmail.com"
```

### 4.2 Initialize and commit

```powershell
git init -b main
git add .
git status                      # confirm .venv/ and dist/ are NOT listed (ignored)
git commit -m "Initial release: termplotx 0.1.0"
```

### 4.3 Create the GitHub repo and push

**Option 1 — GitHub CLI (easiest):**
```powershell
winget install --id GitHub.cli -e      # if you don't have gh
gh auth login                          # choose GitHub.com, HTTPS, login in browser
gh repo create termplot --public --source=. --remote=origin --push
```

**Option 2 — Manually:**
1. Go to <https://github.com/new>, name it **`termplot`**, **Public**, do **not**
   add a README/license (you already have them). Create.
2. Connect and push:
   ```powershell
   git remote add origin https://github.com/amanmukati09/termplot.git
   git push -u origin main
   ```

After the push, open the **Actions** tab — the `CI` workflow runs the tests on
Linux/macOS/Windows automatically.

---

## Step 5 — PyPI accounts & API tokens

You need two **separate** accounts (TestPyPI is a sandbox):

- PyPI:     <https://pypi.org/manage/account/token/>
- TestPyPI: <https://test.pypi.org/manage/account/token/>

For the **first upload** the project doesn't exist yet, so create an
**account-scoped** token on each site:

1. Account settings → **API tokens** → **Add API token**.
2. Name it `termplotx-upload`, scope **"Entire account"** (you'll re-scope later).
3. Copy the token (starts with `pypi-…`). You won't see it again.

> After your first successful upload, delete the account-scoped token and create
> a new one **scoped to the `termplotx` project** for least privilege.

---

## Step 6 — Publish to TestPyPI (validate first)

Pick **Path A** (GitHub Actions) or **Path B** (local). Both are set up.

### Path A — via GitHub Actions

1. Add the TestPyPI token to the repo:
   - GitHub repo → **Settings → Secrets and variables → Actions → New repository secret**
   - Name: `TEST_PYPI_API_TOKEN`  ·  Value: your TestPyPI `pypi-…` token
2. GitHub repo → **Actions → Publish → Run workflow** → set **target =
   `testpypi`** → **Run workflow**.
3. Watch it build and upload.

### Path B — locally with twine

```powershell
python -m build
twine upload --repository testpypi dist/*
# Username: __token__
# Password: <paste your TestPyPI token, including the "pypi-" prefix>
```

### Verify the TestPyPI install

```powershell
# In a throwaway venv so you test the real published artifact
py -m venv .verify; .\.verify\Scripts\Activate.ps1
pip install --index-url https://test.pypi.org/simple/ `
            --extra-index-url https://pypi.org/simple/ termplotx
termplotx sparkline 1 2 3 4 5
deactivate; Remove-Item -Recurse -Force .verify
```

(The `--extra-index-url` lets pip find any real dependencies from PyPI;
`termplotx` has none, but it's good practice.)

---

## Step 7 — Publish to the real PyPI

### Path A — via GitHub Actions (recommended: tag-driven)

1. Add the PyPI token as a secret named **`PYPI_API_TOKEN`**
   (Settings → Secrets and variables → Actions).
2. Tag the release and push the tag — this triggers `publish.yml` → PyPI:
   ```powershell
   git tag v0.1.0
   git push origin v0.1.0
   ```
3. Watch **Actions → Publish**. Done.

### Path B — locally with twine

```powershell
python -m build            # if you haven't already
twine upload dist/*
# Username: __token__
# Password: <paste your PyPI token>
```

### The finish line 🎉

```powershell
pip install termplotx
```

Project page: <https://pypi.org/project/termplotx/>

---

## Step 8 — Releasing future versions

1. Bump the version in **two** places (keep them in sync):
   - `pyproject.toml` → `version = "0.2.0"`
   - `termplotx/__init__.py` → `__version__ = "0.2.0"`
2. Add a section to `CHANGELOG.md`.
3. Commit, then tag:
   ```powershell
   git add -A
   git commit -m "Release 0.2.0"
   git push
   git tag v0.2.0
   git push origin v0.2.0      # Path A auto-publishes to PyPI
   ```
   (PyPI versions are immutable — you can never re-upload the same version.)

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `UnicodeEncodeError` printing charts | `$env:PYTHONUTF8 = "1"` or use Windows Terminal; or pass `unicode=False`. |
| `twine check` fails on README | Ensure `README.md` exists and `readme = "README.md"` is in `pyproject.toml`. |
| `403 Forbidden` on upload | Wrong token, or the name is taken / not yours. Username must be literally `__token__`. |
| `File already exists` on upload | That version was already uploaded. Bump the version. |
| Activation blocked in PowerShell | `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`. |
| GitHub Action can't publish | Confirm secret names exactly: `PYPI_API_TOKEN`, `TEST_PYPI_API_TOKEN`. |
| Colors don't show | They're off for non-TTY output by design. Force with `color=True` / `--color` or `FORCE_COLOR=1`. |

---

## Quick command reference

```powershell
pytest                                  # test
python -m build                         # build dist/
twine check dist/*                      # validate
twine upload --repository testpypi dist/*   # TestPyPI (manual)
twine upload dist/*                      # PyPI (manual)
git tag v0.1.0; git push origin v0.1.0  # PyPI (via Actions)
```
