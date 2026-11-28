import tkinter as tk

try:
    import config
    from util import JavaSolverBridge
except ImportError:
    from sudoku import config
    from sudoku.util import JavaSolverBridge


class GameView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=config.COLOR_BG)
        self.controller = controller
        self.hints_remaining = 5
        self.was_solved = False

        self.entries: list[list[tk.Entry | None]] = [
            [None for _ in range(9)] for _ in range(9)
        ]

        self._build_ui()
        self._bind_navigation()

    def _build_ui(self):
        top_bar = tk.Frame(self, bg=config.COLOR_BG)
        top_bar.pack(fill="x", padx=20, pady=(15, 5))

        tk.Button(
            top_bar,
            text="‹ Main Menu",
            command=self.controller.show_main_menu,
            font=("Helvetica", 9, "bold"),
            bg=config.COLOR_CARD_BG,
            fg=config.COLOR_TEXT,
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left")

        tk.Label(
            top_bar,
            text="S U D O K U",
            font=("Helvetica", 14, "bold"),
            fg=config.COLOR_BTN_NEW,
            bg=config.COLOR_BG,
        ).pack(side="right")

        grid_container = tk.Frame(self, bg=config.COLOR_GRID_BG, bd=3)
        grid_container.pack(padx=20, pady=15)

        for r in range(9):
            for c in range(9):
                top_pad = 3 if r % 3 == 0 and r != 0 else 1
                left_pad = 3 if c % 3 == 0 and c != 0 else 1

                cell_frame = tk.Frame(
                    grid_container, bg=config.COLOR_CELL_BG, width=46, height=46
                )
                cell_frame.grid(
                    row=r, column=c, padx=(left_pad, 1), pady=(top_pad, 1)
                )
                cell_frame.grid_propagate(False)

                entry = tk.Entry(
                    cell_frame,
                    font=("Helvetica", 16, "bold"),
                    justify="center",
                    bd=0,
                    bg=config.COLOR_CELL_BG,
                    fg=config.COLOR_TEXT,
                    insertbackground=config.COLOR_TEXT,
                    selectbackground="#585B70",
                )
                entry.place(relwidth=1, relheight=1)

                entry.bind(
                    "<KeyRelease>",
                    lambda e, row=r, col=c: self._on_key_release(e, row, col),
                )
                entry.bind(
                    "<FocusIn>",
                    lambda e, row=r, col=c: self._on_cell_focus(row, col),
                )

                self.entries[r][c] = entry

        self.status_label = tk.Label(
            self,
            text="Ready",
            font=("Helvetica", 10, "italic"),
            fg=config.COLOR_BTN_START,
            bg=config.COLOR_BG,
        )
        self.status_label.pack(pady=(0, 10))

        # Action Bar: Reset Inputs | Hint | Solve
        btn_frame = tk.Frame(self, bg=config.COLOR_BG)
        btn_frame.pack(fill="x", padx=20, pady=(0, 15))

        btn_opts = {
            "font": ("Helvetica", 9, "bold"),
            "bd": 0,
            "pady": 8,
            "cursor": "hand2",
        }

        tk.Button(
            btn_frame,
            text="Reset Inputs",
            command=self.trigger_reset,
            bg=config.COLOR_BTN_SAVE,
            fg=config.COLOR_BTN_FG,
            **btn_opts,
        ).pack(side="left", fill="x", expand=True, padx=3)

        self.hint_button = tk.Button(
            btn_frame,
            text=f"Hint ({self.hints_remaining} Left)",
            command=self.trigger_hint,
            bg=config.COLOR_BTN_HELP,
            fg=config.COLOR_BTN_FG,
            **btn_opts,
        )
        self.hint_button.pack(side="left", fill="x", expand=True, padx=3)

        tk.Button(
            btn_frame,
            text="Solve",
            command=self.trigger_solve,
            bg=config.COLOR_BTN_START,
            fg=config.COLOR_BTN_FG,
            **btn_opts,
        ).pack(side="left", fill="x", expand=True, padx=3)

    def _bind_navigation(self):
        self.controller.root.bind("<Up>", lambda e: self._move_focus(-1, 0))
        self.controller.root.bind("<Down>", lambda e: self._move_focus(1, 0))
        self.controller.root.bind("<Left>", lambda e: self._move_focus(0, -1))
        self.controller.root.bind("<Right>", lambda e: self._move_focus(0, 1))

    def _move_focus(self, r_delta: int, c_delta: int):
        focused = self.controller.root.focus_get()
        for r in range(9):
            for c in range(9):
                if self.entries[r][c] == focused:
                    nr, nc = (r + r_delta) % 9, (c + c_delta) % 9
                    target = self.entries[nr][nc]
                    if target is not None:
                        target.focus_set()
                    return

    def _on_key_release(self, event, r: int, c: int):
        if event.keysym in ("Up", "Down", "Left", "Right", "Tab"):
            return

        entry = self.entries[r][c]
        if entry is None:
            return

        val = entry.get().strip()
        if len(val) > 1:
            val = val[-1]
            entry.delete(0, tk.END)
            entry.insert(0, val)

        if val and (not val.isdigit() or val == "0"):
            entry.delete(0, tk.END)

        board_str, error_str, status = JavaSolverBridge.check_board(self.get_board_string())
        self.apply_java_state(board_str, error_str)

    def _on_cell_focus(self, r: int, c: int):
        entry = self.entries[r][c]
        if entry is not None and entry.cget("bg") != config.COLOR_INVALID_BG:
            entry.config(bg=config.COLOR_FOCUS_BG)

    def get_board_string(self) -> str:
        board_chars = []
        for r in range(9):
            for c in range(9):
                entry = self.entries[r][c]
                val = entry.get().strip() if entry is not None else ""
                board_chars.append(val if val.isdigit() and 1 <= int(val) <= 9 else "0")
        return "".join(board_chars)

    def apply_java_state(self, board_str: str, error_str: str):
        if len(board_str) != 81 or len(error_str) != 81:
            return

        has_error = False
        for i in range(81):
            r, c = i // 9, i % 9
            entry = self.entries[r][c]
            if entry is None:
                continue

            val = board_str[i]
            is_err = error_str[i] == "1"

            entry.delete(0, tk.END)
            if val != "0":
                entry.insert(0, val)

            if is_err:
                has_error = True
                entry.config(bg=config.COLOR_INVALID_BG, fg=config.COLOR_INVALID_FG)
            else:
                entry.config(bg=config.COLOR_CELL_BG, fg=config.COLOR_TEXT)

        is_complete = "0" not in board_str and not has_error

        if has_error:
            self.set_status("Rule conflict detected!", color=config.COLOR_INVALID_BG)
            self.was_solved = False
        elif is_complete:
            self.set_status("🎉 Puzzle Solved!", color=config.COLOR_BTN_START)
            if not self.was_solved:
                self.was_solved = True
                self.show_victory_dialog()
        else:
            self.set_status("Board state valid", color=config.COLOR_BTN_START)
            self.was_solved = False

    def show_victory_dialog(self):
        dialog = tk.Toplevel(self)
        dialog.title("Puzzle Solved!")
        dialog.geometry("380x200")
        dialog.configure(bg=config.COLOR_BG)
        dialog.resizable(False, False)
        dialog.transient(self.controller.root)
        dialog.grab_set()

        tk.Label(
            dialog,
            text="🎉 PUZZLE SOLVED! 🎉",
            font=("Helvetica", 14, "bold"),
            fg=config.COLOR_BTN_START,
            bg=config.COLOR_BG,
        ).pack(pady=(25, 10))

        tk.Label(
            dialog,
            text="Great job completing the puzzle!",
            font=("Helvetica", 10),
            fg=config.COLOR_TEXT,
            bg=config.COLOR_BG,
        ).pack(pady=(0, 20))

        btn_frame = tk.Frame(dialog, bg=config.COLOR_BG)
        btn_frame.pack(fill="x", padx=20)

        btn_opts = {
            "font": ("Helvetica", 9, "bold"),
            "bd": 0,
            "pady": 6,
            "cursor": "hand2",
        }

        def on_new_game():
            dialog.destroy()
            self.controller.start_new_game()

        def on_main_menu():
            dialog.destroy()
            self.controller.show_main_menu()

        tk.Button(
            btn_frame,
            text="New Game",
            command=on_new_game,
            bg=config.COLOR_BTN_NEW,
            fg=config.COLOR_BTN_FG,
            **btn_opts,
        ).pack(side="left", fill="x", expand=True, padx=4)

        tk.Button(
            btn_frame,
            text="Main Menu",
            command=on_main_menu,
            bg=config.COLOR_BTN_SAVE,
            fg=config.COLOR_BTN_FG,
            **btn_opts,
        ).pack(side="left", fill="x", expand=True, padx=4)

        tk.Button(
            btn_frame,
            text="Inspect Board",
            command=dialog.destroy,
            bg=config.COLOR_CARD_BG,
            fg=config.COLOR_TEXT,
            **btn_opts,
        ).pack(side="left", fill="x", expand=True, padx=4)

    def trigger_reset(self):
        board_str, error_str, status = JavaSolverBridge.reset_board()
        self.apply_java_state(board_str, error_str)
        self.set_status("Cleared user inputs (Restored initial puzzle)", color=config.COLOR_BTN_NEW)

    def trigger_hint(self):
        if self.hints_remaining <= 0:
            self.set_status("No hints remaining!", color=config.COLOR_INVALID_BG)
            return

        board_str, error_str, status = JavaSolverBridge.get_hint(self.get_board_string())
        if status == "UNSOLVABLE":
            self.set_status("Cannot hint: Current entries lead to a dead end!", color=config.COLOR_INVALID_BG)
            return

        self.hints_remaining -= 1
        self.hint_button.config(text=f"Hint ({self.hints_remaining} Left)")
        if self.hints_remaining == 0:
            self.hint_button.config(state="disabled", bg=config.COLOR_CARD_BG)

        self.apply_java_state(board_str, error_str)

    def trigger_solve(self):
        board_str, error_str, status = JavaSolverBridge.solve_board(self.get_board_string())
        if status == "UNSOLVABLE":
            self.set_status("Cannot solve: An incorrect guess leads to a dead end!", color=config.COLOR_INVALID_BG)
        else:
            self.apply_java_state(board_str, error_str)

    def reset_hints(self):
        self.hints_remaining = 5
        self.was_solved = False
        self.hint_button.config(
            text=f"Hint ({self.hints_remaining} Left)",
            state="normal",
            bg=config.COLOR_BTN_HELP,
        )

    def set_status(self, text: str, color: str = config.COLOR_BTN_START):
        if hasattr(self, "status_label") and self.status_label.winfo_exists():
            self.status_label.config(text=text, fg=color)
