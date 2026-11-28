import glob
import os
import subprocess
import sys

try:
    import config
except ImportError:
    from sudoku import config


class JavaSolverBridge:
    @staticmethod
    def ensure_compiled() -> bool:
        java_src = config.JAVA_SOLVER_SRC
        java_class = config.JAVA_SOLVER_CLASS

        # In a frozen PyInstaller bundle, .class files are pre-compiled and bundled
        if getattr(sys, "frozen", False):
            return os.path.exists(java_class)

        backend_dir = os.path.dirname(java_src)
        java_files = glob.glob(os.path.join(backend_dir, "*.java"))
        if not java_files:
            java_files = [java_src]

        needs_compile = not os.path.exists(java_class)
        if not needs_compile:
            class_mtime = os.path.getmtime(java_class)
            for fpath in java_files:
                if os.path.exists(fpath) and os.path.getmtime(fpath) > class_mtime:
                    needs_compile = True
                    break

        if needs_compile:
            try:
                subprocess.run(
                    ["javac"] + java_files,
                    check=True,
                    capture_output=True,
                    text=True,
                )
                return True
            except subprocess.CalledProcessError as e:
                print(f"Java Compilation Error:\n{e.stderr}")
                return False
        return True

    @staticmethod
    def _execute_java(command: str, board_str: str | None = None) -> tuple[str, str, str]:
        if not JavaSolverBridge.ensure_compiled():
            return "0" * 81, "0" * 81, "ERROR"

        cmd = ["java", "-cp", config.SUDOKU_DIR, "backend.SudokuSolver", command]
        if board_str is not None:
            cmd.append(board_str)
        cmd.append(config.SAVE_FILE_PATH)

        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, check=True
            )
            output = result.stdout.strip().splitlines()
            board, error, status = "0" * 81, "0" * 81, "OK"
            for line in output:
                if line.startswith("BOARD:"):
                    board = line.split("BOARD:")[1]
                elif line.startswith("ERROR:"):
                    error = line.split("ERROR:")[1]
                elif line.startswith("STATUS:"):
                    status = line.split("STATUS:")[1]
            return board, error, status
        except subprocess.CalledProcessError as e:
            print(f"Java Execution Error ({command}):\n{e.stderr.strip()}")
            return board_str or "0" * 81, "0" * 81, "ERROR"

    @staticmethod
    def start_game() -> tuple[str, str, str]:
        return JavaSolverBridge._execute_java("START")

    @staticmethod
    def new_game() -> tuple[str, str, str]:
        return JavaSolverBridge._execute_java("NEW")

    @staticmethod
    def check_board(board_str: str) -> tuple[str, str, str]:
        return JavaSolverBridge._execute_java("CHECK", board_str)

    @staticmethod
    def get_hint(board_str: str) -> tuple[str, str, str]:
        return JavaSolverBridge._execute_java("HINT", board_str)

    @staticmethod
    def solve_board(board_str: str) -> tuple[str, str, str]:
        return JavaSolverBridge._execute_java("SOLVE", board_str)

    @staticmethod
    def reset_board() -> tuple[str, str, str]:
        return JavaSolverBridge._execute_java("RESET")

    @staticmethod
    def save_board(board_str: str):
        JavaSolverBridge._execute_java("SAVE", board_str)

