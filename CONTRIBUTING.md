# Contributing

Thanks for your interest in the Autonomous Agricultural Drone project. This is a
research and engineering codebase for a companion computer that works alongside
an ArduPilot flight controller. Contributions are welcome — please read the
safety rules below before opening a pull request.

## Ground rules

This project controls, or talks to software that controls, a real aircraft.
Some rules are not negotiable:

1. **ArduPilot is authoritative.** The companion computer may request actions and
   check preconditions, but it must never implement a stabilising control loop or
   bypass a flight-controller failsafe.
2. **Never fake a hardware state.** A missing camera, sensor or model must be
   reported as `CAMERA_UNAVAILABLE`, `MODEL_NOT_AVAILABLE`, `DEGRADED` or
   `SKIPPED` — never as a flattering "ready".
3. **No secrets in the repository.** Credentials, Wi-Fi keys and API tokens
   belong in `.env`, which is git-ignored. Use `.env.example` for new variables.
4. **No real flight claims without evidence.** Simulation and unit tests prove
   plumbing, not airworthiness. Mark hardware or field results clearly and
   separately.

## Development setup

Requirements: Python 3.11 or newer, `git`, and (for the dashboard) Node.js 18+.

```bash
git clone https://github.com/prashantmeni/Autonomous_agridrone_drone.git
cd Autonomous_agridrone_drone

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -U pip
pip install -e ".[dev]"

pre-commit install               # optional: run lint on every commit
```

## Before you push

Run the same checks CI runs:

```bash
python -m ruff check src tests
python -m pytest tests/unit tests/integration -q
```

Frontend changes should also pass:

```bash
cd dashboard
npm ci
npm run typecheck
npm run build
```

`make help` lists the convenience targets (`make test`, `make lint`, `make run`,
`make sim`, ...).

## Code conventions

- **Style:** Ruff with an explicit ruleset in `pyproject.toml` (E, F, W, I). Line
  length is 100; `E701`/`E702` are intentionally ignored because the codebase
  uses compact one-line guards such as `if not available: return None`.
- **Imports:** standard library, third-party, then local — Ruff sorts them.
- **Types:** new public functions should carry type hints. `mypy` runs with
  `ignore_missing_imports`; it is advisory, not a hard gate.
- **Errors:** prefer explicit status strings over silent fallbacks. Degraded
  behaviour must be observable in the API and dashboard.
- **Tests:** add or update tests under `tests/unit` or `tests/integration`.
  Hardware-dependent tests belong under `tests/hardware` and must be marked
  `@pytest.mark.hardware`.

## Commit messages

Use a short imperative subject line, optionally with a conventional prefix:

```
feat: add battery-voltage trend to charging supervisor
fix: keep the ACK hook installed before the command is sent
docs: rewrite README from the project report
ci: pin an explicit ruff ruleset
```

Keep the subject under ~72 characters and explain *why* in the body when the
change is not obvious.

## Pull requests

1. Fork the repository and create a topic branch.
2. Keep the change focused; unrelated cleanup belongs in a separate PR.
3. Fill in the pull-request template, including the safety checklist.
4. Make sure CI is green.
5. Link the issue the PR closes, if any.

## Reporting bugs and security issues

- Functional bugs and feature requests: use the GitHub issue templates.
- Vulnerabilities: **do not** open a public issue. Follow [`SECURITY.md`](SECURITY.md).

## Documentation

Documentation lives in `docs/` and is indexed in [`docs/README.md`](docs/README.md).
Documentation-only pull requests are welcome. If you change behaviour, update the
relevant guide and the `CHANGELOG.md` entry.

## License

By contributing, you agree that your contributions are licensed under the
[MIT License](LICENSE).
