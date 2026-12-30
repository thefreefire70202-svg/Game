# GuildBot — Android + Python starter

A local-first account/session manager and multi-player **simulation** for Android. The same Python engine can run in Termux or be embedded in an Android app with Chaquopy.

## Safety and scope
- Simulation mode creates virtual players, simulated matches and simulated guild points. These are local test data, never real Free Fire activity or real Guild Glory.
- Real mode is deliberately read-only/adapter-only until an official, authorized integration is available. This project does not automate account registration, bypass game protections, spoof match results, or modify game services.
- Store account labels and non-secret metadata only. Never commit passwords, OTPs, access tokens or private keys.

## Run in Termux
```sh
pkg update
pkg install python git
git clone https://github.com/thefreefire70202-svg/Game.git
cd Game/guildbot
python -m venv .venv
. .venv/bin/activate
pip install -e .
guildbot init
guildbot simulate --players 8 --matches 3
guildbot status
```

## Run tests
```sh
python -m unittest discover -s tests -v
```

## Android
See [android/README.md](android/README.md) for the Chaquopy integration scaffold and build notes.

## Project layout
- `engine/`: storage, orchestration and simulation
- `termux/`: phone launcher
- `android/`: Chaquopy integration notes (Android app source not yet scaffolded)
- `tests/`: offline tests

No real-game integration is included until a documented, authorized API is identified.
