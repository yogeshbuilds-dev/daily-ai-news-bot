
import os
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import html
import re

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://blog.google/technology/ai/rss/",
]

def clean_text(text):
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", "", text)
    return " ".join(text.split())

def get_news():
    news = []

    for feed_url in FEEDS:
        try:
            request = urllib.request.Request(
                feed_url,
                headers={"User-Agent": "DailyAINewsBot/1.0"}
            )

            with urllib.request.urlopen(request, timeout=20) as response:
                root = ET.fromstring(response.read())

            items = root.findall(".//item")

            # Also support Atom feeds
            if not items:
                items = root.findall(
                    ".//{http://www.w3.org/2005/Atom}entry"
                )

            for item in items[:5]:
                title = item.findtext("title")
                link = item.findtext("link")

                if not link:
                    link_element = item.find(
                        "{http://www.w3.org/2005/Atom}link"
                    )
                    if link_element is not None:
                        link = link_element.attrib.get("href")

                if title and link:
                    news.append((clean_text(title), link))

        except Exception as error:
            print("Feed error:", error)

    return news[:10]

def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": message
    }).encode()

    request = urllib.request.Request(url, data=data)

    with urllib.request.urlopen(request, timeout=30) as response:
        print("Telegram status:", response.status)

def main():
    news = get_news()

    if not news:
        send_telegram("Daily AI News\n\nNo news articles were found today.")
        return

    message = "🤖 DAILY AI NEWS\n\n"

    for number, (title, link) in enumerate(news, start=1):
        item = f"{number}. {title}\n{link}\n\n"

        if len(message) + len(item) > 3500:
            break

        message += item

    send_telegram(message)
    print("News sent successfully!")

if __name__ == "__main__":
    main()
