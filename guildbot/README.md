# GuildBot — Python networking lab + Android/Termux starter

GuildBot now includes a real TCP networking experiment: independent Python client processes connect to an authenticated server, send heartbeats, and appear in a live HTTP dashboard. This tests hosting and network orchestration only; it is not a Free Fire client or game bot.

## Safety and scope
- Sandbox accounts in `test_account_lab.py` belong only to our local test service. They are not Garena/Free Fire accounts.
- `network_lab.py` uses real TCP connections and independent processes, but does not connect to Free Fire.
- No unofficial game endpoints, game-client automation, account creation against Garena, packet modification, or anti-cheat bypass is implemented.
- Never commit passwords, OTPs, session tokens or private keys.
- The network demo uses plaintext TCP. Do not expose it directly to the public internet. For remote testing, use a private VPN/tunnel and a strong shared token.

## Stage 1 — Multi-bot networking (Termux, Linux, Windows)

```sh
pkg update
pkg install python git
git clone https://github.com/thefreefire70202-svg/Game.git
cd Game/guildbot
python network_lab.py run --bots 10
```

Open `http://127.0.0.1:8080` in the phone/browser. JSON status is at `http://127.0.0.1:8080/api`. The command starts 10 independent Python client processes, one TCP server and a dashboard. Press Ctrl+C in the server terminal to stop all clients.

Try 50 clients:

```sh
python network_lab.py run --bots 50
```

## Stage 2 — Android hosting

The same script runs on Android through Termux. Keep Termux open while testing and disable battery optimization for Termux if Android suspends it. The dashboard is local to the phone at `http://127.0.0.1:8080`.

To accept other clients on the same trusted Wi-Fi, bind the TCP server to all interfaces:

```sh
python network_lab.py run --bots 0 --host 0.0.0.0 --client-host 127.0.0.1
```

For a separate client on the private network, run on that device:

```sh
python network_lab.py client --id phone-client-01 --host PHONE_LAN_IP --port 8765 --token YOUR_SHARED_TOKEN
```

For this remote-client arrangement, start the server separately with a token:

```sh
python network_lab.py server --host 0.0.0.0 --port 8765 --token YOUR_LONG_RANDOM_TOKEN
```

Then start local clients with the same token using the `client` command. Do not use public port forwarding. The demo has no TLS; only use a trusted LAN or VPN. Keep the dashboard bound to localhost unless you add authentication.

## Account sandbox

`test_account_lab.py` is a separate local registration/login demo for our own test users. It does not create Free Fire accounts:

```sh
python test_account_lab.py
```

## Tests

```sh
python -m unittest discover -s tests -v
```

The network tests cover authentication, registration, heartbeat counting and disconnect status. Run them on your device or let the GitHub Actions workflow run them.

## Stage 3 — Free Fire integration research

Garena's India Terms of Service prohibit creating/accessing/using multiple accounts for one game/service and say accounts are personal and non-transferable. Garena's support guidance also warns against unauthorized programs interacting with the game client. We have not identified a documented public Garena API for bot control, account creation or live match automation. Therefore `engine/real_mode.py` remains a safe adapter boundary and does not make network calls. Only add a game integration if Garena provides documented authorization for the specific use.

## Project layout
- `engine/`: local storage, simulation and safe integration boundary
- `network_lab.py`: authenticated multi-process TCP clients and dashboard
- `test_account_lab.py`: local sandbox registration/login service
- `termux/`: phone launcher
- `android/`: Android/Termux build notes
- `tests/`: automated tests

This repository does not claim a compiled native Android APK. The current Android hosting route is Termux.
