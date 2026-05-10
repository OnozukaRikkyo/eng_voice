import os
import subprocess
import tempfile
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["MINIMAX_API_KEY"]

# 登録済みのクローン音声ID
CLONED_VOICE_ID = "moss_audio_10fc0153-4b51-11f1-8d50-22f63c968931"

TTS_URL = "https://api.minimax.io/v1/t2a_v2"
MAX_CHARS = 5000


def split_text(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """文末（.）でテキストを分割し、max_chars以内のチャンクリストを返す。"""
    sentences = re.split(r'(?<=\.)\s+', text)
    chunks = []
    current = ""
    for sentence in sentences:
        if len(current) + len(sentence) + 1 > max_chars:
            if current:
                chunks.append(current.strip())
            current = sentence
        else:
            current = (current + " " + sentence).strip() if current else sentence
    if current:
        chunks.append(current.strip())
    return chunks


def tts_chunk(text: str, voice_id: str, emotion: str, model: str, output_file: str):
    """1チャンク分のTTSを実行してmp3保存。"""
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "text": text,
        "language_boost": "English",
        "voice_setting": {
            "voice_id": voice_id,
        },
        "emotion": emotion,
        "long_text": 1,
        # "speed": 1.0,
        # "pitch": 0,
        # "volume": 1.0,
        # "sample_rate": 32000,
    }

    resp = requests.post(TTS_URL, headers=headers, json=payload, timeout=120)
    resp.raise_for_status()
    result = resp.json()

    if "base_resp" in result and result["base_resp"].get("status_code") != 0:
        raise RuntimeError(result["base_resp"].get("status_msg", "TTS error"))

    audio_bytes = bytes.fromhex(result["data"]["audio"])
    with open(output_file, "wb") as f:
        f.write(audio_bytes)


def tts_with_cloned_voice(
    text: str,
    voice_id: str,
    emotion: str = "calm",
    output_file: str = "narration.mp3",
    model: str = "speech-2.8-hd",
):
    """
    クローン済みvoice_idとemotionを指定してTTSを実行し、mp3として保存する。
    50000文字超のテキストは自動的に分割してffmpegで結合する。

    emotionの選択肢:
        "happy", "sad", "angry", "fearful", "disgusted",
        "surprised", "calm", "fluent"
    """
    chunks = split_text(text)
    print(f"  チャンク数: {len(chunks)}")

    if len(chunks) == 1:
        tts_chunk(text, voice_id, emotion, model, output_file)
        size = Path(output_file).stat().st_size
        print(f"  Saved to {output_file}, size={size / 1024:.1f} KB")
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        chunk_files = []
        for i, chunk in enumerate(chunks):
            chunk_path = str(tmp / f"chunk_{i:03d}.mp3")
            print(f"  chunk {i+1}/{len(chunks)} ({len(chunk)} chars) ...")
            tts_chunk(chunk, voice_id, emotion, model, chunk_path)
            chunk_files.append(chunk_path)

        # ffmpegでMP3を結合
        list_file = tmp / "list.txt"
        list_file.write_text("\n".join(f"file '{p}'" for p in chunk_files))
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
             "-i", str(list_file), "-c", "copy", output_file],
            check=True, capture_output=True,
        )

    size = Path(output_file).stat().st_size
    print(f"  Saved to {output_file}, size={size / 1024:.1f} KB")


if __name__ == "__main__":
    input_dir = Path("eng_split")
    output_dir = Path("regen_mp3")
    output_dir.mkdir(exist_ok=True)

    txt_files = sorted(input_dir.glob("*.txt"))
    if not txt_files:
        print("regen_text/ にテキストファイルが見つかりません。")
    else:
        for txt_path in txt_files:
            content = txt_path.read_text(encoding="utf-8").strip()
            out = output_dir / (txt_path.stem + ".mp3")
            print(f"Processing: {txt_path.name} -> {out}")
            tts_with_cloned_voice(
                text=content,
                voice_id=CLONED_VOICE_ID,
                emotion="calm",
                output_file=str(out),
            )
