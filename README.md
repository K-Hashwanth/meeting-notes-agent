<<<<<<< HEAD
# Meeting Notes to Action Items Agent

An AI agent that takes a raw meeting transcript and produces:
1. A concise, structured summary of decisions and discussion
2. A structured list of action items — each with an owner and due date, when stated

Built for the Rooman AI Challenge (24-Hour AI Agent Challenge).

---

## What it does

**Input:** a plain-text meeting transcript (`.txt`)
**Output:** a JSON file (and console table) containing:
- `summary`: a list of key decisions/discussion points
- `action_items`: a list of `{task, owner, due_date}` objects

If an action item has no explicitly stated owner or date, the agent marks it as `"unassigned"` / `null` rather than guessing.

---

## Project Structure

```
meeting-notes-agent/
├── run.py                     # main agent script
├── requirements.txt            # Python dependencies
├── .env.example                 # template for your API key
├── .gitignore                     # keeps .env and junk files out of git
├── README.md                       # this file
└── samples/
    ├── sample_transcript.txt        # example input
    └── sample_output.json             # example output (for reviewers)
```

---

## Setup Instructions

### 1. Clone the repo
```bash
git clone https://github.com/<your-username>/meeting-notes-agent.git
cd meeting-notes-agent
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv

# Activate it:
# On Mac/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your API key
```bash
cp .env.example .env
```
Then open `.env` and paste your real Anthropic API key:
```
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxx
```
Get a key at: https://console.anthropic.com

---

## How to Run

Run the agent on the included sample transcript:
```bash
python run.py --input samples/sample_transcript.txt --output samples/sample_output.json
```

Run it on your own transcript:
```bash
python run.py --input path/to/your_transcript.txt --output your_output.json
```

### Example console output
```
=== MEETING SUMMARY ===
- The onboarding flow designs in Figma are complete and development will begin next week.
- The annual discount banner on the pricing page has been removed due to user confusion.
- The checkout bug from last sprint remains open and needs an owner.
- A user interview round for onboarding feedback was proposed but deferred to next week.

=== ACTION ITEMS ===
+----+---------------------------------------------+---------+------------+
|  # | Task                                          | Owner   | Due Date   |
+----+---------------------------------------------+---------+------------+
|  1 | Finalize onboarding designs and hand off      | Rahul   | 2026-08-05 |
|  2 | Investigate and fix the open checkout bug     | Meera   | null       |
+----+---------------------------------------------+---------+------------+

Saved structured output to samples/sample_output.json
```

---

## Sample Input/Output

- Sample transcript: [`samples/sample_transcript.txt`](samples/sample_transcript.txt)
- Sample generated output: [`samples/sample_output.json`](samples/sample_output.json)

---

## Design Choices

- **Model:** Claude (Anthropic API) — chosen for strong instruction-following and reliable structured JSON output on extraction-style tasks.
- **Approach:** Single-pass prompting (no RAG/retrieval needed) — the entire transcript is passed directly in the prompt since meeting transcripts are typically short enough to fit in context.
- **Strict JSON schema in the system prompt** — reduces parsing errors and keeps output machine-readable for downstream use (e.g. feeding into a task tracker).
- **Explicit "don't guess" rule** — the model is instructed not to invent an owner or due date if the transcript doesn't state one, to avoid hallucinated commitments.
- **CLI-first design** — no UI, since the priority was a working, reproducible end-to-end pipeline within the time limit.

---

## Tradeoffs & What I'd Improve With More Time

- **No chunking for very long transcripts.** Right now the whole transcript is sent in one prompt call. For hour-long meetings with huge transcripts, I'd add chunking + a summarize-then-combine pass to stay within context limits.
- **No speaker-diarization correction.** The agent assumes the transcript already has clean `Speaker: text` formatting. Real-world transcripts (e.g. from Zoom/Otter.ai) often have messy or misattributed speaker labels — I'd add a cleanup/normalization step first.
- **Dates aren't normalized.** If a transcript says "next Wednesday" instead of an explicit date, the model may leave it as-is or mark it null rather than resolving it to a calendar date. A more robust version would pass in the meeting date and have the model resolve relative dates.
- **No retry/validation loop.** Currently if the model returns malformed JSON, the script fails with an error. With more time I'd add one automatic retry with a stricter reminder prompt.
- **Single JSON schema, no confidence scores.** I'd consider adding a confidence field per action item so downstream reviewers know which ones to double check.

---

## Requirements

- Python 3.9+
- An Anthropic API key (or swap `run.py`'s `call_model()` function for OpenAI/Groq if preferred)

## Dependencies
```
anthropic
python-dotenv
tabulate
```
=======
# meeting-notes-agent
>>>>>>> 3b541e253fb47febc9777d1275953ebb05474e13

## Agent Loop

This agent follows the standard Input → Think → Act → Output cycle:

1. **Input** — user provides a transcript file path (`--loop` mode) or a single file via `--input`
2. **Fetch** — the transcript text is loaded from disk
3. **Think** — the transcript + system prompt is sent to the Claude API
4. **Act/Receive** — the model's JSON response is parsed
5. **Output** — summary and action items are printed to console
6. **Save** — the structured result is written to a `.json` file
7. **Loop** — in `--loop` mode, the cycle repeats for the next transcript until the user exits