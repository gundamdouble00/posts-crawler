import json
import os
from concurrent.futures import ThreadPoolExecutor

import requests
from markdownify import markdownify as md

URLS: list[str] = [
    "https://support.optisigns.com/api/v2/help_center/articles",
    "https://support.optisigns.com/api/v2/help_center/en-us/articles.json?page=2&per_page=30",
]

ARTICLES_TAG: str = "articles"
ARTICLE_TAG: str = "article"
URL_TAG: str = "url"
BODY_TAG: str = "body"
ID_TAG: str = "id"

headers = {"Content-Type": "application/json"}


def get_posts_url(link: str) -> list[str]:
    try:
        urls: list[str] = []
        response = requests.request("GET", link, headers=headers)
        resDict = json.loads(response.text)
        articles = resDict[ARTICLES_TAG]
        for article in articles:
            urls.append(article[URL_TAG])
        return urls
    except Exception:
        return []


def convert_html_to_md(link: str) -> tuple[str, str]:
    try:
        response = requests.request("GET", link, headers=headers)
        articleDict = json.loads(response.text)
        id: str = articleDict[ARTICLE_TAG][ID_TAG]
        body: str = articleDict[ARTICLE_TAG][BODY_TAG]
        md_str = md(body, strip=["nav", "script"])
        return (id, md_str)
    except Exception:
        return ("-1", "")


def main():
    cpu: int | None = os.cpu_count()
    if cpu is not None:
        cpu //= 2
    else:
        cpu = 1
    url_groups: list[list[str]] = []
    with ThreadPoolExecutor(max_workers=cpu) as executor:
        url_groups = list(executor.map(get_posts_url, URLS))

    support_urls: list[str] = []
    for group in url_groups:
        support_urls.extend(group)

    markdowns: list[tuple[str, str]] = []
    with ThreadPoolExecutor(max_workers=cpu) as executor:
        markdowns = list(executor.map(convert_html_to_md, support_urls))
    for markdown in markdowns:
        if markdown[0] == "-1":
            continue

        with open(f"./articles/{markdown[0]}.md", "w", encoding="utf-8") as f:
            f.write(markdown[1])
    print(f"Converted {len(markdowns)} articles to markdown")


if __name__ == "__main__":
    main()
