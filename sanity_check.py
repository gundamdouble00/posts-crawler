import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

QUESTIONS = [
    "How do I add a YouTube video?",
    "How do I set up OptiSound?",
]


def main():
    load_dotenv()
    system_prompt = os.getenv("SYSTEM_PROMPT")
    if system_prompt is not None:
        system_prompt = system_prompt.strip()
    store_name = os.getenv("FILE_SEARCH_STORE_NAME")
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    for idx, question in enumerate(QUESTIONS, start=1):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=question,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[store_name]
                        )
                    )
                ],
                temperature=0.2,
            ),
        )

        print(f"\n=== Q{idx}: {question} ===")
        print(response.text)


if __name__ == "__main__":
    main()
