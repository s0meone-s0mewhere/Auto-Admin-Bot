from dataclasses import dataclass
from typing import List, Optional
from collections import OrderedDict
from auto_admin_bot.additional_types import TGPost
import datetime
import aiohttp
import asyncio
import re
import bs4
import json


def remove_emoji(text):
    emoji_pattern = re.compile(
        "[" 
        u"\U0001F600-\U0001F64F"  # эмодзи
        u"\U0001F300-\U0001F5FF"  # символы и пиктограммы
        u"\U0001F680-\U0001F6FF"  # транспорт и карты
        u"\U0001F1E0-\U0001F1FF"  # флаги
        u"\U00002702-\U000027B0"
        u"\U000024C2-\U0001F251"
        "]+", flags=re.UNICODE)
    return emoji_pattern.sub(r'', text)

class TgParser:
    async def _get_channel(self, channel_unique_name: str):
        async with aiohttp.client.ClientSession() as session:
            async with session.get(f"https://t.me/s/{channel_unique_name}") as response:
                return await response.text()

    async def get_new_posts(self, channel_unique_name, last_post_id: Optional[int] = None) -> list[TGPost]:
        html = await self._get_channel(channel_unique_name)
        soup = bs4.BeautifulSoup(html, "lxml", parse_only=bs4.SoupStrainer("section", class_="tgme_channel_history js-message_history"))
        posts = reversed(soup.find_all("div", class_="tgme_widget_message_wrap"))
        parsed_posts = []
        for post in posts:
            try:
                text = remove_emoji(post.find("div", class_="tgme_widget_message_text js-message_text").text)
            except AttributeError:
                continue

            if not text:
                continue

            post_id = re.search(r"^(?:(?:https?://)?t\.me/|@)?([A-z0-9_]+)/(\d+)$", post.find("a", class_="tgme_widget_message_date")["href"]).group(2)

            if post_id == last_post_id:
                break

            date = datetime.datetime.strptime(post.find("time", class_="time").get("datetime")[:-6], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)


            images = []
            for i in post.find_all("a", class_="tgme_widget_message_photo_wrap"):
                image = i["style"]
                image_link = re.search(r"background-image:url\('?(.*?)'?\)", image).group(1)
                images.append(image_link)

            parsed_posts.append(TGPost(text=text, images=images, date=date, channel=channel_unique_name, post_id=post_id))
        return parsed_posts



