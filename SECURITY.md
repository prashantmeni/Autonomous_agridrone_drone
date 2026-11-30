# Security Policy

## Scope

This repository contains the **companion-computer software** for an
autonomous agricultural drone. The most security-relevant areas are:

- the FastAPI server and its command endpoints (`src/drone/api/`);
- MAVLink command and parameter handling (`src/drone/mavlink/`);
- the config loader and `.env` handling (`src/drone/core/config.py`);
- the camera/disease pipeline and uploaded files.

The flight-controller firmware (ArduPilot) is maintained upstream and is out of
scope for this repository.

## Supported versions

This is a research project and only the latest `main` branch is supported.

| Version | Supported |
|---|---|
| `main` | ✅ |
| Older commits | ❌ |

## Reporting a vulnerability

**Please do not open a public issue for a security problem.**

Use one of the following private channels:

1. GitHub's private vulnerability reporting:
   <https://github.com/prashantmeni/Autonomous_agridrone_drone/security/advisories/new>
2. Email the maintainer at **prashantmeni2005@gmail.com** with the subject
   `[SECURITY] Autonomous Agricultural Drone`.

Include:

- the affected file, endpoint or subsystem;
- steps to reproduce, or a proof of concept;
- the impact you believe it has (for example: unauthenticated command, path
  traversal, secret leak);
- any suggested fix.

You can expect an acknowledgement within a few days. Please allow time for a fix
before public disclosure.

## Safety-critical reports

If a defect could cause **uncommanded motion, loss of failsafe behaviour, or a
false "ready" state**, say so explicitly in the report. These are treated as
safety-critical and take priority over ordinary bugs.

## Secrets

The repository must never contain credentials, API keys, Wi-Fi passwords or
private keys. Runtime secrets belong in `.env` (git-ignored). If you believe a
secret has been committed, report it privately so it can be rotated and removed
from history.
