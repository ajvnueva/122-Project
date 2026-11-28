import atexit
import glob
import os
import subprocess
import sys

try:
    import config
except ImportError:
    from sudoku import config


class JavaSolverBridge:
    _process: subprocess.Popen | None = None

    @staticmethod
    def ensure_compiled() -> bool:
        java_src = config.JAVA_SOLVER_SRC
        java_class = config.JAVA_SOLVER_CLASS

        if getattr(sys, "frozen", False):
            return os.path.exists(java_class)

        backend_dir = os.path.dirname(java_src)
        java_files = glob.glob(os.path.join(backend_dir, "*.java")) or [java_src]

        needs_compile = not os.path.exists(java_class)
        if not needs_compile:
            class_mtime = os.path.getmtime(java_class)
            for fpath in java_files:
                if os.path.exists(fpath) and os.path.getmtime(fpath) > class_mtime:
                    needs_compile = True
                    break

        if needs_compile:
            try:
                subprocess.run(["javac"] + java_files, check=True, capture_output=True, text=True)
                return True
            except (subprocess.CalledProcessError, FileNotFoundError) as e:
                print(f"Java Compilation Error:\n{e}")
                return False
        return True

    @classmethod
    def _get_process(cls) -> subprocess.Popen | None:
        if cls._process is not None and cls._process.poll() is None:
            return cls._process

        if not cls.ensure_compiled():
            return None

        cmd = [
            "java",
            "-XX:TieredStopAtLevel=1",
            "-cp",
            config.SUDOKU_DIR,
            "backend.SudokuSolver",
            "SERVER",
        ]
        creation_flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0

        try:
            cls._process = subprocess.Popen(
    		cmd,
		stdin=subprocess.PIPE,
    		stdout=subprocess.PIPE,
    		stderr=subprocess.DEVNULL,
    		text=True,
    		bufsize=1,
    		creationflags=creation_flags,
	    )
            atexit.register(cls.shutdown)
            return cls._process
        except FileNotFoundError as e:
            print(f"Java Startup Error:\n{e}")
            return None

    @classmethod
    def shutdown(cls):
        if cls._process is not None and cls._process.poll() is None:
            try:
                cls._process.stdin.write("EXIT\n")
                cls._process.stdin.flush()
                cls._process.terminate()
            except Exception:
                pass
            cls._process = None

    @classmethod
    def _execute_java(cls, command: str, board_str: str | None = None) -> tuple[str, str, str]:
        proc = cls._get_process()
        if proc is None or proc.stdin is None or proc.stdout is None:
            return board_str or "0" * 81, "0" * 81, "ERROR"

        payload = f"{command}|{board_str or ''}|{config.SAVE_FILE_PATH}\n"
        try:
            proc.stdin.write(payload)
            proc.stdin.flush()

            board, error, status = "0" * 81, "0" * 81, "OK"
            while True:
                line = proc.stdout.readline()
                if not line:
                    break
                line = line.strip()
                if line == "END_RESPONSE":
                    break
                if line.startswith("BOARD:"):
                    board = line.split("BOARD:")[1]
                elif line.startswith("ERROR:"):
                    error = line.split("ERROR:")[1]
                elif line.startswith("STATUS:"):
                    status = line.split("STATUS:")[1]
            return board, error, status
        except Exception as e:
            print(f"Java Pipe Error ({command}):\n{e}")
            cls.shutdown()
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
