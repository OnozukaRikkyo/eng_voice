import re
from pathlib import Path

from moviepy import AudioFileClip, concatenate_audioclips

input_dir = Path("regen_mp3")
text_input_dir = Path("eng_split")
output_dir = Path("voice_concat")
text_output_dir = Path("concat_text")
output_dir.mkdir(exist_ok=True)
text_output_dir.mkdir(exist_ok=True)

files = sorted(input_dir.glob("*.mp3"))
if not files:
    print("No mp3 files found in regen_mp3/")
    exit()

print(f"Found {len(files)} files:")
for f in files:
    print(f"  {f.name}")

base_name = re.sub(r"_part\d+$", "", files[0].stem)

# --- audio concat ---
clips = [AudioFileClip(str(f)) for f in files]
combined = concatenate_audioclips(clips)
output_path = output_dir / f"{base_name}_concat.mp3"
combined.write_audiofile(str(output_path))
for clip in clips:
    clip.close()
combined.close()
print(f"  -> {output_path}")

# --- text concat ---
texts = []
for f in files:
    txt_path = text_input_dir / f"{f.stem}.txt"
    if txt_path.exists():
        texts.append(txt_path.read_text(encoding="utf-8").strip())
    else:
        print(f"  [WARN] text not found: {txt_path}")

text_output_path = text_output_dir / f"{base_name}_concat.txt"
text_output_path.write_text("\n\n".join(texts), encoding="utf-8")
print(f"  -> {text_output_path}")