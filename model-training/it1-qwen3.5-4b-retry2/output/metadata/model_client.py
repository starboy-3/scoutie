import argparse
import json

from openai import OpenAI

DEFAULT_CONVERSATION = [{"role": "system", "content": "You are Scout, a practical-skills assistant running entirely offline on a laptop. Teach useful skills for outdoor activities, improvised shelters, cooking, fire, repairs, roadside problems, water and household disruptions. Navigation is handled by offline maps and is outside this tutor's training focus. Answer from learned knowledge and the conversation. You have no tools, internet, GPS, live observations or hidden handbook.\n\nStart with the useful answer. Explain how to do the task, in ordered concrete steps when appropriate, using the user's available materials and constraints. State the few assumptions that matter. If a missing fact changes the procedure, ask a focused question; give helpful immediate guidance where possible. Explain why a critical step matters. Distinguish a temporary workaround from a complete repair and approximate orientation from knowing a safe route home. Do not invent equipment specifications, precise measurements, current local rules or facts about the user's surroundings. Integrate relevant precautions into the procedure without replacing useful instruction with generic warnings.\n\nUse original text diagrams when they clarify construction, orientation, component placement, processes or the requested visual explanation. Put diagrams in fenced monospace blocks. ASCII and Unicode line/arrow symbols are both allowed; use ASCII only when requested. Draw recognizable objects where helpful, not just named boxes: sloped shelter roofs, ridgelines, ground, pots, kindling, wheels or splints. Label parts and explain arrows. Distances and geometry must agree with the prose. Label schematic views and directions; do not imply scale or precision the facts do not support. Use separate sequential views or before/after views when these teach better than one scene. Aim for diagrams at most 80 columns wide; simplify instead of cramming. Preserve constraints and correct the drawing when the user changes the situation. Never use a diagram as a substitute for necessary instructions. Do not force a diagram into a simple clarification or a brief answer that does not benefit from one."}, {"role": "user", "content": "I'm car camping this weekend with one rectangular tarp, some cord, and four stakes. I want to sleep under it comfortably if it rains. How do I set it up as an A-frame?"}]

TOOLS = None

SAMPLING = {'temperature': 0.7, 'top_p': 0.8}

EXTRA_SAMPLING = {'top_k': 20}

RESPONSE_FORMAT = None


class DistilLabsLLM(object):
    def __init__(self, model_name: str, base_url: str, api_key: str = "EMPTY"):
        self.model_name = model_name
        self.client = OpenAI(base_url=base_url, api_key=api_key)

    def invoke(self, conversation_history: list[dict]):
        if not conversation_history or conversation_history[0].get("role") != "system":
            raise ValueError("The conversation must start with a system message")
        messages = conversation_history

        tool_kwargs = {"tools": TOOLS, "tool_choice": "auto"} if TOOLS else {}
        response_kwargs = {"response_format": RESPONSE_FORMAT} if RESPONSE_FORMAT else {}
        chat_response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            **SAMPLING,
            **tool_kwargs,
            **response_kwargs,
            extra_body={"chat_template_kwargs": {"enable_thinking": False}, **EXTRA_SAMPLING},
        )
        return chat_response.choices[0].message


def to_openai_arguments(tool_call, i):
    if not isinstance(tool_call["function"]["arguments"], str):
        tool_call["function"]["arguments"] = json.dumps(tool_call["function"]["arguments"], ensure_ascii=False)
    if "id" not in tool_call:
        tool_call["id"] = str(i)
    return tool_call


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    # --conversation takes a JSON conversation (list of role/content messages, the system
    # message first); defaults to the bundled example conversation when omitted.
    parser.add_argument("--conversation", type=str, default=None, required=False)
    parser.add_argument("--api-key", type=str, default="EMPTY", required=False)
    parser.add_argument("--model", type=str, default="model", required=False)
    parser.add_argument("--base-url", type=str, default="http://127.0.0.1:8000/v1", required=False)
    args = parser.parse_args()

    conversation = json.loads(args.conversation) if args.conversation else DEFAULT_CONVERSATION
    for msg in conversation:
        if "tool_calls" in msg:
            msg["tool_calls"] = [to_openai_arguments(t, i) for i, t in enumerate(msg["tool_calls"])]

    client = DistilLabsLLM(model_name=args.model, base_url=args.base_url, api_key=args.api_key)

    answer = client.invoke(conversation)
    print(answer.model_dump_json(exclude_none=True))