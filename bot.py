import requests
import json
import os
import re

STOCK_FILE = "stock_status.json"
WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL")

PRODUCTS = [
    {
        "name": "Xbox Series X",
        "url": "https://www.microsoft.com/ja-jp/d/xbox-series-x/8wj714n3rbtl"
    },
    {
        "name": "Xbox Series S – 1 TB (ホワイト)",
        "url": "https://www.microsoft.com/ja-jp/store/configure/Xbox-Series-S-1-TB-white/8r02lkf9q26r"
    },
    {
        "name": "Xbox Series X – 1 TB デジタル エディション (ホワイト)",
        "url": "https://www.microsoft.com/ja-jp/store/configure/Xbox-Series-X-1TB-white/8z1l85h2g116"
    },
]

OUT_OF_STOCK_PATTERNS = ["在庫切れ", "在庫なし"]


def load_status():
    if os.path.exists(STOCK_FILE):
        with open(STOCK_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_status(status):
    with open(STOCK_FILE, "w", encoding="utf-8") as f:
        json.dump(status, f, ensure_ascii=False, indent=2)


def is_out_of_stock(html):
    return any(p in html for p in OUT_OF_STOCK_PATTERNS)


def notify(name, url):
    if not WEBHOOK_URL:
        print("DISCORD_WEBHOOK_URL未設定のため通知スキップ")
        return
    payload = {
        "content": f"🎮 入荷検知！\n{name}\n🔗 {url}\n今すぐチェックしてください！"
    }
    requests.post(WEBHOOK_URL, json=payload, timeout=10).raise_for_status()


def check():
    status = load_status()
    headers = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36", "Accept-Language": "ja-JP,ja;q=0.9", "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}

    for product in PRODUCTS:
        name = product["name"]
        url = product["url"]
        try:
            res = requests.get(url, headers=headers, timeout=15)
            res.raise_for_status()
            html = res.text
        except Exception as e:
            print(f"取得失敗: {name} ({e})")
            continue

        out_of_stock_now = is_out_of_stock(html)
        prev_out_of_stock = status.get(url, {}).get("out_of_stock", True)

        if prev_out_of_stock and not out_of_stock_now:
            print(f"入荷検知: {name}")
            notify(name, url)
        else:
            print(f"変動なし: {name} (在庫切れ={out_of_stock_now})")

        status[url] = {"name": name, "out_of_stock": out_of_stock_now}

    save_status(status)
    print("チェック完了")


if __name__ == "__main__":
    check()
