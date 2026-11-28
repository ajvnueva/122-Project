import tkinter as tk

try:
    import config
    from gui.game_view import GameView
    from gui.menu_view import MenuView
    from util import JavaSolverBridge
except ImportError:
    from sudoku import config
    from sudoku.gui.game_view import GameView
    from sudoku.gui.menu_view import MenuView
    from sudoku.util import JavaSolverBridge


class SudokuApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self._setup_window()

        self.container = tk.Frame(self.root, bg=config.COLOR_BG)
        self.container.pack(fill="both", expand=True)

        self.menu_view = MenuView(self.container, self)
        self.game_view = GameView(self.container, self)

        self.root.protocol("WM_DELETE_WINDOW", self.on_exit)
        self.show_main_menu()

    def _setup_window(self):
        self.root.title("CMSC 122 - Sudoku Game & Solver")
        self.root.geometry("520x640")
        self.root.configure(bg=config.COLOR_BG)
        self.root.resizable(False, False)

    def show_main_menu(self):
        if hasattr(self, "game_view"):
            JavaSolverBridge.save_board(self.game_view.get_board_string())
        self.game_view.pack_forget()
        self.menu_view.pack(fill="both", expand=True)

    def show_game_screen(self):
        self.menu_view.pack_forget()
        self.game_view.pack(fill="both", expand=True)

    def start_saved_game(self):
        self.show_game_screen()
        board_str, error_str, status = JavaSolverBridge.start_game()
        self.game_view.apply_java_state(board_str, error_str)
        self.game_view.set_status("Loaded saved board", color=config.COLOR_BTN_NEW)

    def start_new_game(self):
        self.show_game_screen()
        self.game_view.reset_hints()
        board_str, error_str, status = JavaSolverBridge.new_game()
        self.game_view.apply_java_state(board_str, error_str)
        self.game_view.set_status("New random game started", color=config.COLOR_BTN_NEW)

    def show_how_to_play(self):
        modal = tk.Toplevel(self.root)
        modal.title("How To Play Sudoku")
        modal.geometry("420x460")
        modal.configure(bg=config.COLOR_BG)
        modal.resizable(False, False)
        modal.transient(self.root)
        modal.grab_set()

        tk.Label(
            modal,
            text="INSTRUCTIONS",
            font=("Helvetica", 14, "bold"),
            fg=config.COLOR_BTN_NEW,
            bg=config.COLOR_BG,
        ).pack(pady=(20, 10))

        text_box = tk.Text(
            modal,
            font=("Helvetica", 9),
            bg=config.COLOR_CARD_BG,
            fg=config.COLOR_TEXT,
            bd=0,
            padx=15,
            pady=15,
            wrap="word",
        )
        text_box.insert("1.0", config.HOW_TO_PLAY_TEXT)
        text_box.config(state="disabled")
        text_box.pack(padx=20, pady=10, fill="both", expand=True)

        tk.Button(
            modal,
            text="Close",
            command=modal.destroy,
            font=("Helvetica", 9, "bold"),
            bg=config.COLOR_BTN_NEW,
            fg=config.COLOR_BTN_FG,
            bd=0,
            padx=20,
            pady=6,
            cursor="hand2",
        ).pack(pady=(0, 20))

    def on_exit(self):
        if hasattr(self, "game_view"):
            JavaSolverBridge.save_board(self.game_view.get_board_string())
        self.root.destroy()
