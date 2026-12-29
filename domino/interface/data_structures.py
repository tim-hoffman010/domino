from textwrap import fill
from typing import Literal

from pydantic import BaseModel, Field


class Event(BaseModel):
    name: str
    description: str

    def __repr__(self) -> str:
        return fill(f"{self.name}: {self.description}", width=80)

    __str__ = __repr__


class Events(BaseModel):
    events: list[Event]

    def __repr__(self) -> str:
        return "\n\n".join(map(repr, self.events)) or "No events found."

    __str__ = __repr__


class Instrument(BaseModel):
    name: str

    def __repr__(self) -> str:
        return fill(self.name, width=80)

    __str__ = __repr__


class Market(BaseModel):
    instruments: list[Instrument] = Field(max_length=2)

    def __repr__(self) -> str:
        return "\n\n".join(map(repr, self.instruments)) or "No instruments found."

    __str__ = __repr__


class Regime(BaseModel, frozen=True):
    name: str
    description: str

    def __repr__(self) -> str:
        return fill(f"{self.name}: {self.description}", width=80)

    __str__ = __repr__


class Regimes(BaseModel):
    regimes: list[Regime] = Field(max_length=3)

    def __repr__(self) -> str:
        return "\n\n".join(map(repr, self.regimes)) or "No distinct regimes found."

    __str__ = __repr__


class PromptExamples(BaseModel):
    geopolitics: str
    market_move: str
    fed_decision: Literal["cuts interest rates", "raises interest rates", "holds rates steady"]
    company_event: str
    stock_move: Literal["rise", "fall", "rally", "slide", "surge", "plunge"]
