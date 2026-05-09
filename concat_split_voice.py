import re
from pathlib import Path

from moviepy import AudioFileClip, concatenate_audioclips

input_dir = Path("split_voice")
output_dir = Path("voice_concat")
output_dir.mkdir(exist_ok=True)

files = sorted(input_dir.glob("*.mp3"))
if not files:
    print("No mp3 files found in split_voice/")
    exit()

print(f"Found {len(files)} files:")
for f in files:
    print(f"  {f.name}")

clips = [AudioFileClip(str(f)) for f in files]
combined = concatenate_audioclips(clips)

base_name = re.sub(r"_part\d+$", "", files[0].stem)
output_path = output_dir / f"{base_name}_concat.mp3"

combined.write_audiofile(str(output_path))

for clip in clips:
    clip.close()
combined.close()

print(f"  -> {output_path}")