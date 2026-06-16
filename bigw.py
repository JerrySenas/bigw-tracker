import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from notifier import send_products_discord, send_message

URL = "https://www.bigw.com.au/"

opts = Options()
# opts.add_argument("--headless=new")
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=opts)
driver.get(URL)
cookie_expiry = driver.get_cookie("ak_bmsc")['expiry']
print(cookie_expiry)

with open("products.json", 'w') as products_json:
    send_message("Initializing BigW tracker...")
    products_json.write("")

start_time = time.time()

while True:
    result = driver.execute_script("""
    return fetch("https://api.bigw.com.au/search/v1/search", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({
        "format":"1",
        "clientId":"web",
        "page":0,
        "perPage":48,
        "sort":"relevance",
        "text":"",
        "category":"681510201",
        "filter": {
            "inStock": true,
            "soldBy":["BIG W"]},
            "include":{
                "facets":false,
                "additionalFacets":["categorySize"],
                "suggestions":false,
                "productAttributes":[
                    "information.name",
                    "information.media.images",
                ],
                "sponsored":false
            }
    })
    }).then(r => r.json());
    """)

    products = [
        {
            "name": p['information']['name'],
            "image": "https://www.bigw.com.au" + p['information']['media']['images'][0]['largeImg']['url']
        } for p in result['organic']['results']]
    with open("products.json", 'r') as products_json:
        try:
            recorded_products = json.load(products_json)
        except json.decoder.JSONDecodeError:
            recorded_products = []

    new_products = [p for p in products if p not in recorded_products]
    if len(new_products) > 0:
        with open("products.json", 'w') as products_json:
            recorded_products.extend(new_products)
            json.dump(recorded_products, products_json, indent=4)
            send_products_discord(new_products)

    print(f"{time.strftime('%H:%M:%S', time.localtime())}: {new_products}")

    time.sleep(max(60 - time.time() + start_time, 0))
    start_time = time.time()

send_message("Cookies expired. Shutting down...")
driver.quit()
