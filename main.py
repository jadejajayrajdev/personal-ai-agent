import argparse
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from call_function import available_functions, call_function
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

    for _ in range(20):
        exit = generate_content(client, messages, args)
        if exit:
            return
    print("Error: Maximum number of iterations reached. Try again or reduce the scope/complexity of the task.")
    sys.exit(1)


def generate_content(client: OpenAI, messages: list, args: argparse.Namespace) -> bool:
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
    verbose = args.verbose

    if verbose:
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {completion_tokens}")
    message = response.choices[0].message
    messages.append(message)
    if not message.tool_calls:
        print("Response:")
        print(message.content)
        return True

    for tool_call in message.tool_calls:
        if tool_call.type != "function":
            continue
        result_message = call_function(tool_call, verbose)
        if not result_message.get("content"):
            raise RuntimeError(f"Empty function response for {tool_call.function.name}")
        if verbose:
            print(f"-> {result_message['content']}")
        messages.append(result_message)
    return False

if __name__ == "__main__":
    main()
