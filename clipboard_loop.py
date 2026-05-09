import sys
from pathlib import Path

try:
    import pyperclip
except ImportError:
    print("pyperclip が見つかりません。pip install pyperclip でインストールしてください。")
    sys.exit(1)

input_dir = Path("eng_split")
files = sorted(input_dir.glob("*.txt"))

if not files:
    print("eng_split にテキストファイルが見つかりません。")
    sys.exit(0)

total = len(files)
for i, path in enumerate(files, start=1):
    text = path.read_text(encoding="utf-8")
    pyperclip.copy(text)
    print(f"\n[{i}/{total}] クリップボード: {path.name}")

    if i == total:
        print("最後のファイルです。完了しました。")
        break

    while True:
        ans = input("次のファイルへ進みますか？ (Y/N): ").strip().lower()
        if ans in ("y", "yes"):
            break
        elif ans in ("n", "no"):
            print("中断しました。")
            sys.exit(0)
        else:
            print("Y または N を入力してください。")