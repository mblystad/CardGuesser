# MTG Tribe Guesser

A small local Flask game: read a mechanic hint, guess the Magic: The Gathering creature tribe, and collect rewards. The browser session tracks correct guesses while the server is running.

## Install and play offline

Use Python 3.12 and run these commands from the checkout.

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe server.py --offline
```

**macOS or Linux**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python server.py --offline
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. For example, **Haste** points to **goblin** and **Mana Ramp** to **elf**. Offline mode gives a text-only reward and never calls Scryfall. Stop with Ctrl+C, or choose another local port with `--port 5050` if 5000 is already in use.

For a card image on each correct guess, run the same command without `--offline`. Live rewards use the public [Scryfall API](https://scryfall.com/docs/api), with no key. If the service is unavailable, correct guesses still count. The Flask development server is bound to this machine only.

Run the offline tests with `python -m unittest -v` using the virtual-environment interpreter.

Original project by mblystad. Live card data and images come from Scryfall.
