# Android / Chaquopy integration

This directory is the integration plan for the Android shell. The Python engine in the parent directory is the source of truth and can be packaged as a Python module for Chaquopy.

## Planned Android module
- Kotlin UI: account labels, simulation controls, run history and status.
- Foreground service: explicit user-started long-running simulation only, with visible notification and stop control.
- Chaquopy: embed Python 3.11-compatible engine modules.
- SQLite: use Android app-private storage; never store passwords or tokens in plaintext.

## Build status
This is an integration scaffold, not a compiled APK. A complete Android build requires the Android Gradle Plugin, SDK, Chaquopy Maven plugin and a compatible Python runtime. Real Free Fire match joining and real Glory updates are not implemented; they require a documented authorized game API.
