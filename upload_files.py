import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai


def main():
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    system_prompt = os.getenv("SYSTEM_PROMPT")
    client = genai.Client(api_key=api_key)
    if system_prompt is not None:
        system_prompt = system_prompt.strip()
    DISPLAY_NAME = "markdown-docs"
    for existing in client.file_search_stores.list():
        if existing.display_name == DISPLAY_NAME:
            client.file_search_stores.delete(
                name=existing.name,
                config={"force": True},
            )
            print(f"Deleted old store: {existing.name}")

    store = client.file_search_stores.create(config={"display_name": DISPLAY_NAME})
    print("Created store:", store.name)

    md_files = sorted(Path("./articles").rglob("*.md"))

    for md_path in md_files:
        op = client.file_search_stores.upload_to_file_search_store(
            file_search_store_name=store.name,
            file=str(md_path),
            config={
                "display_name": md_path.name,
                "chunking_config": {
                    "white_space_config": {
                        "max_tokens_per_chunk": 300,
                        "max_overlap_tokens": 30,
                    }
                },
            },
        )
        while not op.done:
            time.sleep(2)
            op = client.operations.get(op)
        print(f"Indexed: {md_path}")

    with open(".env", "w", encoding="utf-8") as f:
        f.write(f'GEMINI_API_KEY="{api_key}"\n')
        f.write(f'SYSTEM_PROMPT="{system_prompt}"\n')
        f.write(f'FILE_SEARCH_STORE_NAME="{store.name}"\n')


if __name__ == "__main__":
    main()
