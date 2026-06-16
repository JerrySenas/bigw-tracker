# import requests

# headers = {
#     'sec-ch-ua-platform': '"Windows"',
#     'Referer': 'https://www.target.com/c/trading-cards-toys-games/pokemon/-/N-27p31Z569t0?sortBy=newest',
#     'Accept-Language': 'en-GB,en;q=0.9',
#     'Accept': 'application/json',
#     'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
#     'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
#     'sec-ch-ua-mobile': '?0',
# }

# params = {
#     'category': '27p31',
#     'count': '24',
#     'default_purchasability_filter': 'true',
#     'faceted_value': '569t0',
#     'include_sponsored': 'true',
#     'include_review_summarization': 'true',
#     'offset': '0',
#     'page': '/c/27p31',
#     'platform': 'desktop',
#     'pricing_store_id': '1771',
#     'sort_by': 'newest',
#     'spellcheck': 'true',
#     'store_ids': '1771,1768,1113,3374,1792',
#     'visitor_id': '019ECB1A1E2902008856D993C11A7C2F',
#     'scheduled_delivery_store_id': '1771',
#     'zip': '52404',
#     'key': '9f36aeafbe60771e321a7cc95a78140772ab3e96',
#     'channel': 'WEB',
#     'include_dmc_dmr': 'true',
#     'useragent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
# }

# response = requests.get('https://redsky.target.com/redsky_aggregations/v1/web/plp_search_v2', params=params, headers=headers)
# print(response.json())

import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from notifier import send_products_discord, send_message

URL = "https://www.target.com/c/trading-cards-toys-games/pokemon/-/N-27p31Z569t0?sortBy=newest"

opts = Options()
# opts.add_argument("--headless=new")
opts.add_argument("--no-sandbox")
opts.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(options=opts)
driver.get(URL)
visitor_id = driver.get_cookie("visitorId")['value']
url_params = f"category=27p31&count=28&default_purchasability_filter=true&faceted_value=569t0&include_review_summarization=true&offset=0&page=%2Fc%2F27p31&platform=desktop&pricing_store_id=1771&sort_by=newest&spellcheck=true&store_ids=1771%2C1768%2C1113%2C3374%2C1792&visitor_id={visitor_id}&scheduled_delivery_store_id=1771&zip=52404&key=9f36aeafbe60771e321a7cc95a78140772ab3e96&channel=WEB&include_dmc_dmr=true&useragent=Mozilla%2F5.0+%28Windows+NT+10.0%3B+Win64%3B+x64%29+AppleWebKit%2F537.36+%28KHTML%2C+like+Gecko%29+Chrome%2F143.0.0.0+Safari%2F537.36"

query_url = f"https://redsky.target.com/redsky_aggregations/v1/web/plp_search_v2?{url_params}"

with open("target_products.json", 'w') as products_json:
    send_message("Initializing Target tracker...")
    products_json.write("")

start_time = time.time()

while True:
    result = driver.execute_async_script(f"""
    var callback = arguments[arguments.length - 1];

    fetch("{query_url}", {{
        method: "GET",
        credentials: "include"
    }})
    .then(response => response.json())
    .then(data => callback(data))
    .catch(err => callback({{"error": err.toString()}}));
    """)

    products = [{
        "name": item["item"]["product_description"]["title"],
        "url": item["item"]["enrichment"]["buy_url"],
        "image": item["item"]["enrichment"]["image_info"]["primary_image"]["url"]
    } for item in result["data"]["search"]["products"]]

    with open("target_products.json", 'r') as products_json:
        try:
            recorded_products = json.load(products_json)
        except json.decoder.JSONDecodeError:
            recorded_products = []

    new_products = [p for p in products if p not in recorded_products]
    if len(new_products) > 0:
        with open("target_products.json", 'w') as products_json:
            recorded_products.extend(new_products)
            products_json.write(json.dumps(recorded_products, indent=2))
            send_products_discord(new_products)

        for product in new_products:
            print(f"{time.strftime('%H:%M:%S', time.localtime())}: {product["name"]}")
        print("=================")

    time.sleep(max(30 - time.time() + start_time, 0))
    start_time = time.time()

print(json.dumps(products, indent=2))
driver.quit()
