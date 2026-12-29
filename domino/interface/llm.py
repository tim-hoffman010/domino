from textwrap import fill
from hashlib import sha256

from openai import OpenAI
from pydantic import BaseModel, computed_field, field_validator


CLIENT = OpenAI()
MODEL = "gpt-5.4"
INVESTOR_PROFILE = "Advanced investor"


def query(user, developer=None, text_format=None):
    prompt = [{"role": "user",
              "content": user}]
    if developer is not None:
        prompt.append({"role": "developer",
                       "content": developer})
    if text_format is None:
        response = CLIENT.responses.create(model=MODEL,
                                           input=prompt)
        return response.output_text
    else:
        response = CLIENT.responses.parse(model=MODEL,
                                          input=prompt,
                                          text_format=text_format)
        return response.output_parsed
        


class Event(BaseModel):
    name: str
    description: str

    @computed_field
    @property
    def id(self) -> str:
        return sha256((self.name + self.description).encode("utf-8")).hexdigest()

    def __repr__(self) -> str:
        return fill(f"{self.name}: {self.description}", width=80)


class Events(BaseModel):
    events: list[Event]

    def __repr__(self) -> str:
        return "\n\n".join(map(repr, self.events)) or "No events found."


class Instrument(BaseModel):
    name: str

    def __repr__(self) -> str:
        return fill(self.name, width=80)


class Market(BaseModel):
    instruments: list[Instrument]

    def __repr__(self) -> str:
        return "\n\n".join(map(repr, self.instruments)) or "No instruments found."


class Regime(BaseModel):
    name: str
    description: str

    def __repr__(self) -> str:
        return fill(f"{self.name}: {self.description}", width=80)

    __str__ = __repr__


class Regimes(BaseModel):
    regimes: list[Regime]

    def __repr__(self) -> str:
        return "\n\n".join(map(repr, self.regimes)) or "No distinct regimes found."

    __str__ = __repr__
