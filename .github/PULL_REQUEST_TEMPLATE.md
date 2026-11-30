## Summary

<!-- What does this pull request change, and why? -->

## Type of change

- [ ] Bug fix
- [ ] New feature
- [ ] Refactor / cleanup
- [ ] Documentation
- [ ] CI / tooling
- [ ] Breaking change

## Related issue

<!-- e.g. Closes #123 -->

## Safety checklist

- [ ] No code path bypasses ArduPilot's authority over stabilisation or failsafes.
- [ ] Missing or unavailable hardware still reports `DEGRADED` / `SKIPPED` /
      `CAMERA_UNAVAILABLE` / `MODEL_NOT_AVAILABLE` rather than a false "ready".
- [ ] No secrets, credentials or personal data are included.
- [ ] Any field or hardware claim is supported by evidence and clearly separated
      from simulation results.

## How was this tested?

- [ ] `python -m ruff check src tests`
- [ ] `python -m pytest tests/unit tests/integration -q`
- [ ] `cd dashboard && npm run typecheck && npm run build` (if the UI changed)
- [ ] Manual / hardware test described below

<!-- Describe the exact commands or bench setup used. -->

## Screenshots or logs

<!-- Optional, but helpful for UI or behaviour changes. -->
