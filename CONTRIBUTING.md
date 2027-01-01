# Contributing

Contributions that sharpen agent behavior while keeping this repository lean are welcome.

## Quality Bar

Every rule proposed for `templates/` or `presets/` must pass three tests:

1. **Observable behavior change**: It prevents a real, repeatable failure mode (over-engineering, blind edits, sycophancy, unsafe deletion, fabricated numbers, or robotic prose). Cut vague slogans.
2. **Lean footprint**: Keep `AGENTS.md`, `templates/AGENTS.en.md`, and `templates/AGENTS.zh-CN.md` strictly between **4 KB and 10 KB**. Put specialized workflows into `presets/` rather than bloating the base file.
3. **Add one, subtract one**: If you add a new rule, consider tightening or merging an existing line first.

## Workflow

1. Fork the repository and create a short-lived branch from `main`.
2. Keep `AGENTS.md` byte-identical to `templates/AGENTS.en.md`.
3. Add or update unit tests in `tests/test_install.py` if you change installer logic, presets, or template structure.
4. Run locally before opening a PR:
   ```bash
   python3 -m unittest discover -s tests -v
   sh -n scripts/install.sh
   ```
5. In your PR description, lead with three lines: what changed, what stayed untouched, and one real before/after example showing how the edit improves agent behavior.

## What We Decline

- Vendor promotions, affiliate links, or model-specific hype that expires in a month.
- Multi-page historical narratives or personal setup paths inside shared templates.
- New external dependencies for the installer (keep it pure Python stdlib).

## License of Contributions

By submitting a pull request, patch, or other contribution to this repository, you agree that your contribution is licensed under the same [MIT License](LICENSE) that covers the project (inbound = outbound).
You represent that you have the right to submit the contribution under these terms and that it contains no secrets or third-party proprietary material.
No separate Contributor License Agreement (CLA) is required.
