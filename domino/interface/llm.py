import os

from openai import OpenAI


CLIENT = OpenAI() if os.getenv("OPENAI_API_KEY") else None
MODEL = "gpt-6.2-sol"
INVESTOR_PROFILE = "Intermediate investor"



def query(user, developer=None, text_format=None, model=None):
    model = model or MODEL
    if CLIENT is None:
        raise RuntimeError("Set OPENAI_API_KEY before running an analysis.")
    prompt = []
    if developer:
        prompt.append({"role": "developer", "content": developer})
    prompt.append({"role": "user", "content": user})
    if text_format is None:
        return CLIENT.responses.create(model=model, input=prompt).output_text
    response = CLIENT.responses.parse(model=model, input=prompt, text_format=text_format)
    if response.output_parsed is None:
        raise ValueError("No structured response was returned.")
    return response.output_parsed
