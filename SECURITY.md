# Security Policy

## Supported Versions

Only the latest state on the `main` branch is actively maintained.

## Reporting a Vulnerability

If you discover a security issue in the installer scripts, archive handling, templates, or workflows, please report it privately rather than opening a public issue:

- **Email**: `supereric918@gmail.com`
- **Include**: Affected file/line, reproduction steps, and potential impact.

We aim to acknowledge reports within 72 hours and ship a minimal, verified fix promptly.

## Scope Notes

- `scripts/install.py` uses only the Python standard library and writes exclusively to the chosen destination directory.
- `scripts/install.py` refuses to overwrite existing files unless `--backup` is explicitly provided.
- `scripts/install.sh` validates tarball member paths against path traversal when executed via remote download.
