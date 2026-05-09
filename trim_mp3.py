from moviepy import AudioFileClip
import os

MAX_DURATION = (4 * 60) + 45  # 5分 = 300秒


def trim_mp3(input_path: str, output_path: str = None):
    if output_path is None:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_trimmed{ext}"

    audio = AudioFileClip(input_path)

    if audio.duration <= MAX_DURATION:
        print(f"スキップ: {input_path} ({audio.duration:.1f}秒) は5分以内です。")
        audio.close()
        return

    trimmed = audio.subclipped(0, MAX_DURATION)
    trimmed.write_audiofile(output_path)
    print(f"保存完了: {output_path} ({MAX_DURATION}秒に切り取り)")

    audio.close()
    trimmed.close()


if __name__ == "__main__":
    trim_mp3("/home/sonozuka/PycharmProjects/english_voice/in.mp3",
             "/home/sonozuka/PycharmProjects/english_voice/trimed.mp3")

