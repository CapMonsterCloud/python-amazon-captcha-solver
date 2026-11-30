"""Solve the Amazon text captcha with Python requests and the CapMonster Cloud ImageToText SDK.

Usage:
    export CAPMONSTER_API_KEY=your_key
    python examples/solve_amazon_captcha.py                 # Amazon's captcha check page
    python examples/solve_amazon_captcha.py --url https://www.amazon.com/dp/B000000000
"""
from __future__ import annotations

import argparse
import asyncio

import requests
from capmonstercloudclient import CapMonsterClient, ClientOptions
from capmonstercloudclient.requests import ImageToTextRequest

from amazon_captcha import DEMO_URL, UA, clean_answer, is_captcha_page, parse_captcha_page, require_api_key


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--url", default=DEMO_URL)
    p.add_argument("--attempts", type=int, default=3)
    a = p.parse_args()

    client = CapMonsterClient(options=ClientOptions(api_key=require_api_key()))
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    page = session.get(a.url, timeout=30)

    for attempt in range(1, a.attempts + 1):
        if not is_captcha_page(page.text):
            print(f"no captcha on the page (HTTP {page.status_code}); session cookies are ready")
            return
        form = parse_captcha_page(page.text, page.url)
        image = session.get(form["image_url"], timeout=30).content
        text = asyncio.run(client.solve_captcha(ImageToTextRequest(image_bytes=image)))["text"]
        answer = clean_answer(text)
        print(f"attempt {attempt}: recognized {text!r} -> sending {answer!r}")
        page = session.get(form["action"], params={**form["fields"], form["answer_field"]: answer},
                           headers={"Referer": page.url}, timeout=30)
    raise SystemExit("captcha is still shown after all attempts")


if __name__ == "__main__":
    main()
