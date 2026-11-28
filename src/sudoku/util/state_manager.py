import json
import os
import random

try:
    import config
except ImportError:
    from sudoku import config


class StateManager:
    @staticmethod
    def save_to_file(
        board_string: str, filepath: str = config.SAVE_FILE_PATH
    ) -> bool:
        try:
            data = {"board": board_string}
            with open(filepath, "w") as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            print(f"Save Error: {e}")
            return False

    @staticmethod
    def load_from_file(filepath: str = config.SAVE_FILE_PATH) -> str | None:
        if not os.path.exists(filepath):
            return None
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
                return data.get("board", "0" * 81)
        except Exception:
            return None

    @staticmethod
    def get_fallback_preset() -> str:
        return random.choice(config.SAMPLE_PUZZLES)
