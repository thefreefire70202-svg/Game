# GuildBot — Python networking lab + Android/Termux starter

GuildBot includes a real TCP networking experiment: independent Python client processes connect to an authenticated server, send heartbeats, and appear in a live HTTP dashboard. This tests hosting and network orchestration only; it is not a Free Fire client or game bot.

## Safety and scope
- Sandbox accounts in `test_account_lab.py` belong only to our local test service. They are not Garena/Free Fire accounts.
- `network_lab.py` uses real TCP connections and independent processes, but does not connect to Free Fire.
- No unofficial game endpoints, game-client automation, account creation against Garena, packet modification, or anti-cheat bypass is implemented.
- Never commit passwords, OTPs, session tokens or private keys.
- The network demo uses plaintext TCP. Do not expose it directly to the public internet. For remote testing, use a private VPN/tunnel and a strong shared token.

## Stage 1 — Multi-bot networking

On Android Termux, Linux or Windows with Python 3.11+:

```sh
pkg update
pkg install python git
git clone https://github.com/thefreefire70202-svg/Game.git
cd Game/guildbot
python network_lab.py run --bots 10
```

Open `http://127.0.0.1:8080`. JSON status is at `http://127.0.0.1:8080/api`. The command starts 10 independent Python client processes, one TCP server and a dashboard. Press Ctrl+C in the server terminal to stop all clients.

Try 50 clients:

```sh
python network_lab.py run --bots 50
```

## Stage 2 — Android hosting and remote clients

The same script runs on Android through Termux. Keep Termux open while testing; if Android suspends it, adjust Termux battery optimization settings. Dashboard: `http://127.0.0.1:8080`.

To let another device on the same trusted Wi-Fi connect to the phone, start:

```sh
python network_lab.py run --bots 10 --host 0.0.0.0 --client-host 127.0.0.1
```

Copy the shared test token printed by the command. On the other device, run:

```sh
python network_lab.py client --id remote-test-01 --host PHONE_LAN_IP --port 8765 --token YOUR_SHARED_TOKEN
```

Find the phone's LAN IP in Android Wi-Fi details. Do not use public port forwarding. The demo uses plaintext TCP; use only a trusted LAN or VPN. Keep the dashboard bound to localhost.

## Account sandbox

`test_account_lab.py` is a separate local registration/login demo for our own test users. It does not create Free Fire accounts:

```sh
python test_account_lab.py
```

## Tests

```sh
python -m unittest discover -s tests -v
```

The network tests cover authentication, heartbeat counting and disconnect status. Run them locally or let GitHub Actions run them.

## Stage 3 — Free Fire integration research

Garena's India Terms of Service prohibit creating/accessing/using multiple accounts for one game/service and say accounts are personal and non-transferable. Garena support also warns against unauthorized programs interacting with the game client. We have not identified a documented public Garena API for bot control, account creation or live match automation. Therefore `engine/real_mode.py` remains a safe adapter boundary and does not make network calls. Only add a game integration if Garena provides documented authorization for the specific use.

## Project layout
- `engine/`: local storage, simulation and safe integration boundary
- `network_lab.py`: authenticated multi-process TCP clients and dashboard
- `test_account_lab.py`: local sandbox registration/login service
- `termux/`: phone launcher
- `android/`: Android/Termux build notes
- `tests/`: automated tests

This repository does not yet contain a compiled native Android APK. The current Android hosting route is Termux.
