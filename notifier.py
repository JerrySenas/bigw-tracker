import requests
from datetime import datetime, timezone, timedelta

DISCORD_WEBHOOK = "https://discord.com/api/webhooks/1437794333737746554/A3wpXG2pCpYswl65LE7wholCS4y-wY1MrS2s_vGfHeYrkOx6iQSYMM0ks0ui8Bu0kQIV"
TIMEZONE = timezone(timedelta(hours=10))

def send_products_discord(new):
    datetime_now = datetime.now(tz=TIMEZONE).isoformat()
    message_embeds = [
        {
            "title": product["name"],
            "timestamp": datetime_now,
            "description": product["url"],
            "image": {"url": product['image']},
            "color": 65280
        }
        for product in new
    ]

    r = requests.post(
        url=DISCORD_WEBHOOK,
        json={
            "content": f"<@&1407662797893926953> **{len(new)}** products have been added!",
            "allowed_mentions": {
                "parse": ["roles"]
            },
            "embeds": message_embeds
        }
    )
    return r

def send_message(message):
    requests.post(
        url=DISCORD_WEBHOOK,
        json={
            "content": message
        }
    )

def still_alive():
    requests.post(
        url=DISCORD_WEBHOOK,
        json={
            "content": "*You took a peek into Celadon Gym.*\n\"Zzz...\"\n*It seems Erika has dozed off...*"
        }
    )

if __name__ == "__main__":
    still_alive()
