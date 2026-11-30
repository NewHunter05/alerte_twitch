"""
Alerte Twitch -> Discord via webhook, lancée par GitHub Actions toutes les 5 minutes.
Aucune dépendance : uniquement la bibliothèque standard de Python.

Le fichier deja_annonces.json garde les ID des lives déjà annoncés,
pour ne jamais annoncer deux fois le même live.
"""

import json
import os
import time
import urllib.parse
import urllib.request

WEBHOOK = os.environ["DISCORD_WEBHOOK_URL"]
CLIENT_ID = os.environ["TWITCH_CLIENT_ID"]
CLIENT_SECRET = os.environ["TWITCH_CLIENT_SECRET"]
STREAMERS = [s.strip().lower() for s in os.environ["STREAMERS"].split(",") if s.strip()]
MENTION = os.environ.get("MENTION", "")
FICHIER_ETAT = "deja_annonces.json"


def requete(url, data=None, headers=None, methode=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=methode)
    req.add_header("User-Agent", "alerte-twitch-discord")
    with urllib.request.urlopen(req, timeout=20) as r:
        corps = r.read()
        return json.loads(corps) if corps else None


def token_twitch():
    params = urllib.parse.urlencode({
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials",
    })
    return requete(f"https://id.twitch.tv/oauth2/token?{params}", methode="POST")["access_token"]


def streams_en_live(token):
    lives = []
    for i in range(0, len(STREAMERS), 100):
        params = urllib.parse.urlencode([("user_login", s) for s in STREAMERS[i:i + 100]])
        data = requete(
            f"https://api.twitch.tv/helix/streams?{params}",
            headers={"Client-ID": CLIENT_ID, "Authorization": f"Bearer {token}"},
        )
        lives.extend(data["data"])
    return lives


def envoyer_alerte(stream):
    login = stream["user_login"]
    lien = f"https://www.twitch.tv/{login}"
    miniature = (stream["thumbnail_url"].replace("{width}", "640").replace("{height}", "360")
                 + f"?t={int(time.time())}")
    champs = [{"name": "Spectateurs", "value": str(stream.get("viewer_count", 0)), "inline": True}]
    if stream.get("game_name"):
        champs.insert(0, {"name": "Jeu", "value": stream["game_name"], "inline": True})

    message = {
        "content": MENTION or None,
        "embeds": [{
            "title": stream["title"] or "Live en cours",
            "url": lien,
            "description": f"**{stream['user_name']}** est en live !\n{lien}",
            "color": 0x9146FF,
            "fields": champs,
            "image": {"url": miniature},
        }],
    }
    requete(WEBHOOK, data=json.dumps(message).encode(),
            headers={"Content-Type": "application/json"}, methode="POST")


def main():
    try:
        with open(FICHIER_ETAT) as f:
            deja = set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        deja = set()

    lives = streams_en_live(token_twitch())
    ids_actuels = set()

    for stream in lives:
        ids_actuels.add(stream["id"])
        if stream["id"] not in deja:
            print(f"Nouveau live : {stream['user_login']}")
            envoyer_alerte(stream)

    # on ne garde que les lives encore en cours (le fichier reste petit)
    if ids_actuels != deja:
        with open(FICHIER_ETAT, "w") as f:
            json.dump(sorted(ids_actuels), f)
    print(f"{len(lives)} live(s) en cours sur {len(STREAMERS)} streamer(s) surveillé(s).")


if __name__ == "__main__":
    main()
