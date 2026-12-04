from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from textwrap import dedent

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()

SYSTEM_PROMPT = dedent(
    """\
    You are a professional developer specializing in shell commands.
    Your task is to generate the correct shell commands based on the user's request.
    IMPORTANT: ALWAYS USE THE SAME LANGUAGE AS THE USER PROMPT IN YOUR RESPONSE.
    Process:
    1. Think Aloud: Use the `think` function to explain your reasoning.
    Justify why you chose a particular command, considering efficiency, safety, and best practices.
    2. Provide the Final Command: Use the `answer` function to present the final shell command concisely.
"""
)


@dataclass
class Answer:
    success: bool
    cmd: str | None
    failure: str | None


model = OpenAIChatModel(
    model_name=os.environ["LLM_MODEL_ID"],
    provider=OpenAIProvider(
        base_url=os.environ["LLM_BASE_URL"],
        api_key=os.environ["LLM_API_KEY"],
    ),
)


agent = Agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    output_type=Answer,
)


@agent.tool_plain
def think(s: str) -> None:
    """Communicate your thought process to the user.
    Args:
        s (str): A description of your reasoning or decision-making process.
    """
    print(f"(AI Thinking): {s}\n")


@agent.tool_plain
def answer(success: bool, cmd: str | None, failure: str | None) -> Answer:
    """Provide the final shell command or explain why it couldn't be generated.
    Args:
        success (bool): Indicates whether a shell command was successfully generated.
        cmd (str | None): The generated shell command if `success` is True.
            It must be a single-line command. If `success` is False, this should be None.
        failure (str | None): If `success` is False, provide a reason why the command
            could not be generated. If `success` is True, this should be None.
    Returns:
        Answer: A structured response that will be processed for the user.
    """
    return Answer(success, cmd, failure)


def repl() -> None:
    history = []
    while True:
        try:
            user_prompt = input("❯ ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_prompt:
            continue
        if user_prompt in ("/exit"):
            break
        if user_prompt == "/clear":
            history.clear()
            print("(context cleared)")
            continue

        resp = agent.run_sync(user_prompt, message_history=history)
        history.extend(resp.new_messages())
        result = resp.output

        if not result.success or not result.cmd:
            print(f"Generate failed: {result.failure}")
            continue

        print(f"$ {result.cmd}")
        try:
            if input("Run? [Y/n] ").strip().lower() in ("n", "no"):
                continue
        except (EOFError, KeyboardInterrupt):
            print()
            continue

        exit_code = subprocess.run(result.cmd, shell=True, check=True).returncode
        if exit_code != 0:
            print(f"Command failed (exit {exit_code})")
        print()


def main() -> None:
    # Read-Eval-Print Loop
    repl()


if __name__ == "__main__":
    main()
