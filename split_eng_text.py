import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

input_dir = Path("eng_text")
output_dir = Path("eng_split")
output_dir.mkdir(exist_ok=True)

MAX_CHARS = 4000

for txt_file in input_dir.glob("*.txt"):
    print(f"Processing: {txt_file.name}")

    text = txt_file.read_text(encoding="utf-8")
    print(f"  Total chars (raw input): {len(text)}")

    system_prompt = f"""
You are given a long transcript of a two-person dialogue in podcast format,
where two speakers discuss and analyze a news topic together.

Your job is to:

1. Rewrite the content as a clear, engaging news explanation delivered by a single narrator
   for use as a video narration script read by an AI voice synthesis system.
2. Organize the rewritten narration into multiple paragraphs (segments).
3. Each paragraph (segment) MUST satisfy ALL of the following:
   - It is a coherent unit of meaning (do NOT cut sentences in the middle).
   - It is at most {MAX_CHARS} characters long (including spaces).
   - Together, all segments cover ALL information and analysis from the original transcript
     without omissions or additions.

Rewriting requirements:
- Narration voice: first-person singular OR neutral third-person narrator, not a dialogue.
- Preserve all key facts, arguments, and analytical insights from the original.
- Remove conversational fillers ("uh", "you know", "right", "exactly", "yeah", etc.).
- Merge back-and-forth exchanges into a single, coherent monologue.
- Maintain the logical structure and depth of analysis from the original.
- Tone: clear, informative, suitable for news / documentary narration.
- Do NOT add new information or opinions not in the original.
- Start with the most compelling conclusion or striking insight from the story,
  with an attention-grabbing opening line that hooks an audience interested in international news.
- Include all information from the original input without omission.
- Keep sentences concise and easy to understand; avoid redundancy.
- Style: persuasive, conversational storytelling that speaks directly to the audience.
- Energy: similar to a popular news website for younger audiences — punchy, accessible, engaging.

Output format:
- Return a JSON array.
- Each element is an object with the following fields:
  - "index": integer, starting from 1, in the order the narration should be read.
  - "text": string, containing exactly one paragraph/segment of the narration.
- The combined "text" fields across all elements must reconstruct the full narration.
"""

    config = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema={
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "required": ["index", "text"],
                "properties": {
                    "index": {"type": "INTEGER"},
                    "text": {"type": "STRING"},
                },
            },
        },
    )

    response = client.models.generate_content(
        model="gemini-3.1-pro-preview",
        contents=[system_prompt + "\n\n" + text],
        config=config,
    )

    raw = response.text or ""
    paragraphs = sorted(json.loads(raw), key=lambda x: x["index"])

    for p in paragraphs:
        idx = p["index"]
        part_text = p["text"].strip()
        print(f"  part {idx:02d}: {len(part_text)} chars")
        output_path = output_dir / f"{txt_file.stem}_part{idx:02d}.txt"
        output_path.write_text(part_text, encoding="utf-8")
        print(f"    -> {output_path}")