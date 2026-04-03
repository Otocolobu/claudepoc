import sys
from pathlib import Path


def get_app_dir() -> Path:
    """実行ファイル (.exe) または スクリプトのあるディレクトリを返す。"""
    if getattr(sys, "frozen", False):
        # PyInstaller でビルドされた .exe として実行中
        return Path(sys.executable).parent
    else:
        # スクリプトとして実行中
        return Path(__file__).parent.parent
