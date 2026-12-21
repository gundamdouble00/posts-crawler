# Post Crawler

> This project scrapes posts on web and converts them to markdown files. Then uploads files to AI services for asking and interacting

## Set up

1. Install [pyenv](https://github.com/pyenv/pyenv) for managing python version. Or you can use [uv](https://docs.astral.sh/uv/) to manage python project
2. Install dependencies in **requirements.txt**
3. Create a Gemini API Key, you can learn more on [Google Gemini API](https://ai.google.dev/gemini-api/docs)
4. Take a look at the _.env.example_ file
5. You can use Makefile for local development

## Run locally

1. Run **main.py** to scrape posts - convert to markdown files and upload files to File Search Store of Google AI Studio
2. Run **sanity_check.py** to check application
3. You can use docker to dockerize application and run

## Result Images

![Sanity Check - via UI](<Sanity Check (UI).png>)

![Sanity Check - via script](<Sanity Check (Script).png>)
