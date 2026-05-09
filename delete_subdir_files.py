import os


def delete_files_in_subdirs(root_dir: str) -> None:
    """
    サブディレクトリ内のファイルをすべて削除する。
    '.' で始まる隠しディレクトリは除く。
    """
    for entry in os.scandir(root_dir):
        if entry.is_dir() and not entry.name.startswith("."):
            for sub_entry in os.scandir(entry.path):
                if sub_entry.is_file():
                    os.remove(sub_entry.path)
                    print(f"削除: {sub_entry.path}")
            # 再帰的にサブディレクトリも処理する場合は以下を有効化
            # delete_files_in_subdirs(entry.path)


if __name__ == "__main__":
    target = os.getcwd()
    print(f"対象ディレクトリ: {target}")
    delete_files_in_subdirs(target)
    print("完了")