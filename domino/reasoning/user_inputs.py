from domino.interface.data_structures import Event, Events
from domino.interface.llm import query
from domino.reasoning.prompts import ANALYST_ROLE, EVENT_FORMAT, EVENT_GUIDELINES

def get_event(input):
    developer = f"""{ANALYST_ROLE}
        Translate the user's hypothesis into a single, well-defined event.
        {EVENT_GUIDELINES}
        {EVENT_FORMAT}"""
    return query(input, developer, Event)


def get_cause_effect(input):
    developer = f"""{ANALYST_ROLE}
        Extract exactly two events from the user's hypothesis in this order.
        1. The initiating causal event.
        2. The hypothesized financial market outcome.
        Do not evaluate whether the proposed causal relationship is plausible.
        {EVENT_GUIDELINES}
        {EVENT_FORMAT}"""
    return query(input, developer, Events)
