import argparse
import random
import secrets
import difflib
from flask import Flask, request, session, redirect, url_for
from markupsafe import escape
import requests

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
app.config['OFFLINE'] = False

tribes = [
    "goblin", "elf", "vampire", "merfolk", "dragon", "zombie", "angel", "wizard",
    "sliver", "human", "soldier", "spirit", "elemental", "demon", "beast", "cat",
    "construct", "knight", "treefolk", "giant"
]

tribe_mechanics = {
    "goblin": "Haste",
    "elf": "Mana Ramp",
    "vampire": "Lifelink",
    "merfolk": "Islandwalk",
    "dragon": "Flying",
    "zombie": "Graveyard Recursion",
    "angel": "Flying",
    "wizard": "Prowess",
    "sliver": "Shared Abilities",
    "human": "Versatility",
    "soldier": "Go-Wide",
    "spirit": "Evasion",
    "elemental": "Triggered Abilities",
    "demon": "High Risk/High Reward",
    "beast": "Powerful Vanilla Creatures",
    "cat": "Exalted",
    "construct": "Artifact Synergy",
    "knight": "First Strike",
    "treefolk": "Toughness Matters",
    "giant": "Cost Reduction"
}

description = ["not ohio", "unslay", "nerfed", "simp", "non-sigma"]

def get_random_card_image_url(tribe):
    try:
        response = requests.get(
            "https://api.scryfall.com/cards/random",
            params={"q": f"type:creature type:{tribe}"},
            headers={
                "User-Agent": "MTGCardGuesser/1.0",
                "Accept": "application/json;q=0.9,*/*;q=0.8",
            },
            timeout=6,
        )
        response.raise_for_status()
        card = response.json()
    except (requests.RequestException, ValueError):
        return None, []

    image_url = (card.get("image_uris") or {}).get("normal")
    if not image_url:
        image_url = next(
            (face.get("image_uris", {}).get("normal") for face in card.get("card_faces", [])
             if face.get("image_uris", {}).get("normal")),
            None,
        )
    return image_url, card.get("colors") or []


@app.route('/')
def home():
    session["chosen_tribe"] = random.choice(tribes)
    chosen = session["chosen_tribe"]
    hint = tribe_mechanics.get(chosen, "Mystery")

    return f'''
    <body style="font-family:'Comic Sans MS', cursive; text-align:center; margin-top:50px;">
        <h1>Guess the Magic: The Gathering tribe!</h1>
        <h2>Here is a simple hint: {hint}</h2>
        <form action="/guess" method="post" style="margin-top:20px;">
            <input type="text" name="tribe" placeholder="Enter a tribe" style="padding:10px; font-size:16px;">
            <button type="submit" style="padding:10px 15px; font-size:16px; margin-left:10px;">Guess</button>
        </form>
    </body>
    '''

@app.route('/guess', methods=['POST'])
def guess():
    user_tribe = request.form.get('tribe', '').strip().lower()
    chosen_tribe = session.get('chosen_tribe', None)

    if not chosen_tribe:
        return redirect(url_for('home'))

    matches = difflib.get_close_matches(user_tribe, tribes, n=1, cutoff=0.7)

    if matches and matches[0] == chosen_tribe:
        session.pop("chosen_tribe", None)
        session["counter"] = counter = session.get("counter", 0) + 1
        if app.config["OFFLINE"]:
            image_url, colors = None, []
            reward = "<p>Offline reward: one imaginary tribe token.</p>"
        else:
            image_url, colors = get_random_card_image_url(chosen_tribe)
            reward = (f'<img src="{escape(image_url)}" alt="MTG card">' if image_url
                      else "<p>Card image unavailable. Your correct guess still counts.</p>")

        color_hex = {
            'W': '#f8f3e3',
            'U': '#cce2ff',
            'B': '#dfd4e8',
            'R': '#ffcccc',
            'G': '#d7f5d3'
        }

        bg_color = color_hex.get(colors[0], '#ffffff') if colors else '#ffffff'

        return f'''
        <body style="background-color:{bg_color}; font-family:'Comic Sans MS', cursive; text-align:center; margin-top:50px;">
            <h1 style="font-size:45px; font-weight:bold;">
                Congratulations!<br>I was thinking of the {matches[0]}s. But no matter what I am thinking of, goblins own my heart.
            </h1>
            {reward}
            <br><br>
            <form action="/" method="get">
                <button type="submit" style="font-size: 18px; padding: 10px 15px;">Play Again, you have {counter} correct guesses now.</button>
            </form>
        </body>
        '''
    else:
        corrected = matches[0] if matches else (user_tribe or "unnamed")
        return f'''
        <body style="font-family:'Comic Sans MS', cursive; text-align:center; margin-top:50px;">
            <h2>That was a good guess, but I do not like the {escape(corrected)} tribe.<br>
            Everyone knows they are {random.choice(description)} 😞.</h2>
            <form action="/" method="get">
                <button type="submit" style="font-size: 18px; padding: 10px 15px;">Try Again</button>
            </form>
        </body>
        '''

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Play the Magic: The Gathering Tribe Guesser locally.")
    parser.add_argument("--offline", action="store_true", help="Use a text-only reward without contacting Scryfall.")
    parser.add_argument("--port", type=int, default=5000, help="Local port (default: 5000).")
    args = parser.parse_args()
    app.config["OFFLINE"] = args.offline
    app.run(host="127.0.0.1", port=args.port, debug=False)
