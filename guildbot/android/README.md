# Android hosting

## Current working route: Termux

The Python networking lab is designed to run directly on Android through Termux. It starts an actual TCP server, independent Python client processes and a local live dashboard.

```sh
pkg update
pkg install python git
git clone https://github.com/thefreefire70202-svg/Game.git
cd Game/guildbot
python network_lab.py run --bots 10
```

Open `http://127.0.0.1:8080` in the Android browser. Stop the lab with Ctrl+C in Termux. Keep Termux running during the test and prevent Android battery management from suspending it.

For a second device on the same trusted Wi-Fi, run the lab with `--host 0.0.0.0`, then connect a client to the phone's Wi-Fi LAN IP using the shared token printed by the lab. Do not expose the plaintext TCP port to the public internet; use a trusted private network or VPN only.

## Native Android APK status

There is not yet a native Kotlin/Chaquopy APK in this repository. The Termux route is the current Android implementation. A native APK would be a separate milestone with Android Gradle Plugin, Android SDK, Chaquopy and a compatible Python runtime.

## Game integration boundary

No Free Fire client automation, account registration, match joining or game-data modification is included. Those would require a documented integration and explicit authorization from Garena.
