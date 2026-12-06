# Releasing LabBook (Practical 11, SE/CYB/IT/DS track)

Complete every step and tick it. Your peer tester will follow the **Setup** section exactly as written, on a
computer that has never run your code, so it must be complete.

## Setup (what a new user does)

1. Install Python 3.10 or newer and Git.
2. `git clone <your repository URL> labbook` then `cd labbook` and `git checkout v1.0.0`
3. `python -m venv .venv` then activate it (Windows: `.venv\Scripts\activate`; macOS/Linux: `source .venv/bin/activate`)
4. `pip install -r requirements.txt`
5. Create `instance/config.py` containing one line: `SECRET_KEY = "<a long random string>"`
   (make one with `python -c "import secrets; print(secrets.token_hex(32))"`). Never commit this file.
6. `flask --app labbook.web init-db`
7. `flask --app labbook.web create-user <name> --role staff --trained` (asks for a password)
8. `flask --app labbook.web run` and open http://127.0.0.1:5000

## Checks before tagging

- [ ] `python -m unittest` passes (all tests)
- [ ] `python -m tools.smoke_test` passes
- [ ] `requirements.txt` pins exact versions (`pip freeze` shows what you have)
- [ ] `.gitignore` excludes `instance/`, `.venv/`, `__pycache__/`
- [ ] `labbook/__init__.py` has the version, and CHANGELOG.md has an entry for it
- [ ] `git tag -a v1.0.0 -m "LabBook 1.0.0"` and `git push origin v1.0.0`

## Known limitations

Fill in: what this release does not do (for example: e-mail, HTTPS, more than one server).
