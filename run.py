
"""
Meeting Notes to Action Items Agent
------------------------------------
Takes a meeting transcript (.txt) and produces:
  1. A concise structured summary of decisions/discussion
  2. A structured list of action items (task, owner, due_date)
 
Usage:
    python run.py --input samples/sample_transcript.txt --output samples/sample_output.json
"""
 
import os
import json
import argparse
from dotenv import load_dotenv
from tabulate import tabulate
from groq import Groq
 
load_dotenv()
 
SYSTEM_PROMPT = """You are a meeting-notes assistant. You will be given a raw meeting transcript.
 
Your job:
1. Write a concise summary (3-6 bullet points) of key decisions and discussion topics.
2. Extract all action items mentioned. For each action item, identify:
   - task: what needs to be done (short, clear phrasing)
   - owner: the person responsible, if explicitly stated in the transcript, otherwise "unassigned"
   - due_date: the date/deadline, if explicitly stated, otherwise null
 
Rules:
- Do not invent owners or dates that are not stated or clearly implied in the transcript.
- If a topic is discussed but explicitly deferred with no owner assigned, do NOT list it as an action item.
- Return ONLY valid JSON in this exact schema, with no extra commentary, no markdown fences:
 
{
  "summary": ["point 1", "point 2"],
  "action_items": [
    {"task": "...", "owner": "...", "due_date": "..."}
  ]
}
"""
 
 
def load_transcript(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()
 
 
def call_model(transcript_text: str) -> str:
    client = Groq()  # reads GROQ_API_KEY from environment
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        max_tokens=1500,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Transcript:\n\n{transcript_text}"}
        ],
    )
    return response.choices[0].message.content
 
 
def parse_json_safely(raw_text: str) -> dict:
    """Try to parse model output as JSON, stripping stray markdown fences if present."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1) if cleaned.startswith("json\n") else cleaned
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Model did not return valid JSON. Raw output:\n{raw_text}\n\nError: {e}"
        )
 
 
def print_results(result: dict):
    print("\n=== MEETING SUMMARY ===")
    for point in result.get("summary", []):
        print(f"- {point}")
 
    print("\n=== ACTION ITEMS ===")
    items = result.get("action_items", [])
    if items:
        table = [
            [i + 1, item.get("task"), item.get("owner"), item.get("due_date")]
            for i, item in enumerate(items)
        ]
        print(tabulate(table, headers=["#", "Task", "Owner", "Due Date"], tablefmt="grid"))
    else:
        print("No action items found.")
 
 
def process_one(input_path: str, output_path: str):
    """Run the full pipeline once: load -> call model -> parse -> print -> save."""
    transcript_text = load_transcript(input_path)
    raw_output = call_model(transcript_text)
    result = parse_json_safely(raw_output)
 
    print_results(result)
 
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    print(f"\nSaved structured output to {output_path}")
 
 
def run_loop():
    """
    Interactive loop mode: keep asking for a transcript file until the
    user types 'exit' or 'quit'. Lets you process multiple transcripts
    in one session without restarting the script each time.
    """
    print("Meeting Notes to Action Items Agent — interactive mode")
    print("Type the path to a transcript .txt file, or 'exit' to quit.\n")
 
    while True:
        input_path = input("Transcript file path: ").strip()
 
        if input_path.lower() in ("exit", "quit"):
            print("Goodbye.")
            break
 
        if not input_path:
            print("Please enter a file path, or 'exit' to quit.\n")
            continue
 
        if not os.path.isfile(input_path):
            print(f"File not found: {input_path}\n")
            continue
 
        # Auto-generate an output filename next to the input file,
        # e.g. samples/my_meeting.txt -> samples/my_meeting_output.json
        base, _ = os.path.splitext(input_path)
        default_output = f"{base}_output.json"
 
        output_path = input(
            f"Output file path [default: {default_output}]: "
        ).strip() or default_output
 
        try:
            process_one(input_path, output_path)
        except Exception as e:
            print(f"Error processing this transcript: {e}\n")
 
        print("\n" + "-" * 50 + "\n")
 
 
def main():
    parser = argparse.ArgumentParser(description="Meeting Notes to Action Items Agent")
    parser.add_argument("--input", help="Path to transcript .txt file (single-run mode)")
    parser.add_argument("--output", default="output.json", help="Path to save JSON result")
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Run in interactive loop mode, processing multiple transcripts in one session",
    )
    args = parser.parse_args()
 
    if not os.getenv("GROQ_API_KEY"):
      raise EnvironmentError(
        "GROQ_API_KEY not found. Copy .env.example to .env and add your key."
    )

 
    if args.loop:
        run_loop()
        return
 
    if not args.input:
        parser.error("--input is required unless --loop is used")
 
    process_one(args.input, args.output)
 
 
if __name__ == "__main__":
    main()