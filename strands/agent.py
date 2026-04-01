import asyncio
import logging
import os
import sys

from openai import AsyncOpenAI
from strands import Agent, tool
from strands.models.openai import OpenAIModel
from strands_tools import calculator, current_time

logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("my_agent")

if "OPENAPI_KEY" not in os.environ:
    raise EnvironmentError("OPENAPI_KEY is not set. Run: export OPENAPI_KEY=your-key")

openrouter_client = AsyncOpenAI(
    api_key=os.environ["OPENAPI_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

model = OpenAIModel(
    client=openrouter_client,
    model_id="openai/gpt-4o",
)


@tool
def letter_counter(word: str, letter: str) -> int:
    """
    Count occurrences of a specific letter in a word.

    Args:
        word (str): The input word to search in
        letter (str): The specific letter to count

    Returns:
        int: The number of occurrences of the letter in the word
    """
    if not isinstance(word, str) or not isinstance(letter, str):
        return 0

    if len(letter) != 1:
        raise ValueError("The 'letter' parameter must be a single character")

    return word.lower().count(letter.lower())


tool_use_ids = []

def callback_handler(**kwargs):
    if "data" in kwargs:
        print(kwargs["data"], end="", flush=True)
    elif "current_tool_use" in kwargs:
        tool = kwargs["current_tool_use"]
        if tool["toolUseId"] not in tool_use_ids:
            print(f"\n[Using tool: {tool.get('name')}]")
            tool_use_ids.append(tool["toolUseId"])


agent = Agent(
    model=model,
    tools=[calculator, current_time, letter_counter],
    callback_handler=callback_handler,
)


def get_input() -> str:
    if not sys.stdin.isatty():
        # Agent Core or piped input: read from stdin
        return sys.stdin.read().strip()
    # Local interactive run: prompt the user
    return input("You: ")


async def process_streaming_response():
    message = get_input()
    async for _ in agent.stream_async(message):
        pass  # callback_handler handles all output


asyncio.run(process_streaming_response())
