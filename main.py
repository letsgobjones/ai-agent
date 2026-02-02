import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function
from config import MAX_ITERATIONS


def main():
    # 1. Setup CLI Arguments

    # Creates the "manager" that understands command-line flags.
    parser = argparse.ArgumentParser(description="Chatbot")

    # Defines a "positional argument." It tells Python:
    # "The first word the user types after the filename is the prompt."
    parser.add_argument("user_prompt", type=str, help="User prompt")

    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    # This actually reads the terminal input and stores it in the 'args' object.
    args = parser.parse_args()

    # 2. Load Enviroment and API Key
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError(
            "GEMINI_API_KEY not found. Please ensure it is set in your .env file"
        )
    print("API Key successfully loaded!")

    # 3. Initilize CLient and Message History
    client = genai.Client(api_key=api_key)
    # This list maintains the "state" of the conversation
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")

    # 4. THE AGENT LOOP
    # We use a loop in main to orchestrate the "turns" of the converstation
    for _ in range(MAX_ITERATIONS):
        try:
            # generate_content handles one "turn" of thinking and tool usage
            final_response_text = generate_content(client, messages, args.verbose)

            # IF the function returns text, it means the agent is finished
            if final_response_text:
                print("\nFinal Response:")
                print(final_response_text)
                return

        except Exception as e:
            print(f"\n[CRITICAL ERROR]: {e}")
            sys.exit(1)
    # 5. FAILSAFE
    print(
        f"\nError: Maximum iterations ({MAX_ITERATIONS}) reached without a final answer."
    )
    sys.exit(1)


def generate_content(client, messages, verbose):
    """
    Handles a single turn of reasoning:
    1. Sends history to Gemini.
    2. Records the Model's thoughts/calls.
    3. Executes tools if requested.
    4. Returns the final text if the agent is done.
    """

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    # Ensure metadata exists for tracking
    if not response.usage_metadata:
        raise RuntimeError("API response is missing usage metadata")

    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

    # A. RECORD HISTORY: Add all model candidates to history
    if response.candidates:
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

    # B. BASE CASE: if no tools were called, the agent has a final answer
    if not response.function_calls:
        return response.text

    # C. TOOL EXECUTION: Handle "Work Orders"
    function_responses = []

    for function_call in response.function_calls:
        # Run the tool via your dispatcher
        result = call_function(function_call, verbose=verbose)

        # Drill down and validate the nested data structure

        # Check Parts
        if not result.parts:
            raise RuntimeError(
                f"Tool {function_call.name}: Dispatcher returned no parts."
            )

        # Check Structure
        first_part = result.parts[0]
        if first_part.function_response is None:
            raise RuntimeError(
                f"Tool {function_call.name}: Part missing function_response."
            )

        # Check data
        if first_part.function_response.response is None:
            raise RuntimeError(f"Tool {function_call.name}: Function returned None.")

        # Sucess
        function_responses.append(first_part)

        if verbose:
            print(f" -> Result: {first_part.function_response.response}")

    # D. FEEDBACK: Append the tool result to messages for the new turn
    # role="user" is used here to represent external observations
    messages.append(types.Content(role="user", parts=function_responses))

    # Return None to signal main() that we need another iterations
    return None


if __name__ == "__main__":
    main()
