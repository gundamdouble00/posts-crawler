import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from dotenv import load_dotenv
from google import genai
from google.genai import types
from markdownify import markdownify as md

from tags.json_tags import ARTICLE_TAG, ARTICLES_TAG, BODY_TAG, ID_TAG, URL_TAG

URL: str = "https://support.optisigns.com/api/v2/help_center/articles"
GEMINI_API_KEY: str = "GEMINI_API_KEY"
headers = {"Content-Type": "application/json"}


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
    response = requests.request("GET", URL, headers=headers)
    resDict = json.loads(response.text)
    articles = resDict[ARTICLES_TAG]
    support_urls: list[str] = []
    for article in articles:
        support_urls.append(article[URL_TAG])

    markdowns: list[tuple[str, str]] = []
    cpu: int | None = os.cpu_count()
    if cpu is not None:
        cpu //= 2
    else:
        cpu = 1
    with ThreadPoolExecutor(max_workers=cpu) as executor:
        markdowns = list(executor.map(convert_html_to_md, support_urls))
    for markdown in markdowns:
        if markdown[0] == "-1":
            continue

        with open(f"./articles/{markdown[0]}.md", "a", encoding="utf-8") as f:
            f.write(markdown[1])
    print(f"Converted {len(markdowns)} articles to markdown")

    # load_dotenv()
    # GEMINI = os.getenv(GEMINI_API_KEY)
    # client = genai.Client(api_key=GEMINI)
    # store = client.file_search_stores.create(config={"display_name": "markdown-docs"})
    # print("Created store:", store.name)

    # # 2. Upload & index all .md files in a directory
    # md_files = sorted(Path("./articles").rglob("*.md"))

    # for md_path in md_files:
    #     op = client.file_search_stores.upload_to_file_search_store(
    #         file_search_store_name=store.name,
    #         file=str(md_path),
    #         config={
    #             "display_name": md_path.name,
    #             "chunking_config": {
    #                 "white_space_config": {
    #                     "max_tokens_per_chunk": 300,
    #                     "max_overlap_tokens": 30,
    #                 }
    #             },
    #         },
    #     )
    #     while not op.done:
    #         time.sleep(2)
    #         op = client.operations.get(op)
    #     print(f"Indexed: {md_path}")


if __name__ == "__main__":
    main()
