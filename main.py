import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions


def main():
    # Creates the "manager" that understands command-line flags.
    parser = argparse.ArgumentParser(description="Chatbot")

    # Defines a "positional argument." It tells Python:
    # "The first word the user types after the filename is the prompt."
    parser.add_argument("user_prompt", type=str, help="User prompt")

    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    # This actually reads the terminal input and stores it in the 'args' object.
    args = parser.parse_args()

    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None:
        raise RuntimeError(
            "GEMINI_API_KEY not found. Please ensure it is set in your .env file"
        )
    print("API Key successfully loaded!")

    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")
    generate_content(client, messages, args.verbose)


def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-flash-lite-latest",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )

    if not response.usage_metadata:
        raise RuntimeError("Usage metadate not avalable.")

    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print(f"Total tokens: {response.usage_metadata.total_token_count}")

    # STEP A: Check for function calls first
    # Check for text
    if not response.function_calls:
        print("Response")
        print(response.text)
        return

    # STEP B: If we reached this point, it means there IS a function call.
    # Check for "Work Orders" (Function Calls)
    for function_call in response.function_calls:
        print(f"Calling function: {function_call.name}({function_call.args})")


if __name__ == "__main__":
    main()
