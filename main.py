import argparse
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions
from config import TEMPERATURE
from prompts import SYSTEM_PROMPT


def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("OPENROUTER_API_KEY not found!")

    # Read user input
    parser = argparse.ArgumentParser(description="Talk to your personal agent to read, write, and execute files.")
    parser.add_argument("user_prompt", type=str, help="Write your message to talk to the LLM.")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": args.user_prompt},
    ]

    generate_content(client, messages, args)


def generate_content(client: OpenAI, messages: list, args: argparse.Namespace) -> None:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        temperature=TEMPERATURE,
        tools=available_functions,
    )

    if response.usage is None:
         raise RuntimeError("API request failed!")

    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    user_prompt = args.user_prompt

    if args.verbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {completion_tokens}")
    print("Response:")
    message = response.choices[0].message
    if message.tool_calls:
        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                continue
            function_args = json.loads(tool_call.function.arguments or "{}")
            print(f"Calling function: {tool_call.function.name}({function_args})")
    else:
        print(message.content)


if __name__ == "__main__":
    main()
