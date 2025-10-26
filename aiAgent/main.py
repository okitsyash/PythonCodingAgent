import sys
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

from prompts import system_prompt
from functions.call_function import call_function, available_functions

def main():
    load_dotenv()
    max_iters=20
    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I fix the calculator?"')
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)

    if verbose:
        print(f"User prompt: {user_prompt}\n")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]
    for i in range(0,max_iters):
        # FIX: Capture the return value from generate_content
        final_response = generate_content(client, messages, verbose)
        
        # FIX: If we get a response (it's not None), print it and stop.
        if final_response:
            print(f"\nAI Response:\n{final_response}")
            break # Exit the loop
    
    # Optional: Add a check if the loop finished without an answer
    if i == max_iters - 1:
        print("Max iterations reached without a final answer.")

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)

    if not response.function_calls:
        return response.text
    
    if response.candidates:
        for candidate in response.candidates:
            if candidate is None or candidate.content is None:
                continue
            messages.append(candidate.content)
            
    if response.function_calls:
        for function_call_part in response.function_calls:
            function_call_result = call_function(function_call_part ,verbose) 
            messages.append(function_call_result)
     
    else:
        print(response.text)
        return       

if __name__ == "__main__":
    main()
