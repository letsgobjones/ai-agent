import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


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

    # This list will store the validated results to send back to Gemini later
    function_responses = []

    # Iterate through each "Work Order" sent by Gemini
    for function_call in response.function_calls:
        # 1. Actually CALL the function using your dispatcher
        function_call_result = call_function(function_call, verbose=verbose)

        # 2. VALIDATION: Check the .parts list
        if not function_call_result.parts:
            raise Exception("Function call returned a Content object with no parts.")

        # 3. VALIDATION: Check the FunctionResponse object
        first_part = function_call_result.parts[0]
        if first_part.function_response is None:
            raise Exception("The response part does not contain a function_response.")

        # 4. VALIDATION: Check the actual response data field
        if first_part.function_response.response is None:
            raise Exception("The function_response does not contain a response field.")

        # 5. Success! Add the validated part to our list
        function_responses.append(first_part)

        # 6. Verbose logging: Print the actual data inside the response
        if verbose:
            print(f"-> {function_call_result.parts[0].function_response.response}")


if __name__ == "__main__":
    main()
