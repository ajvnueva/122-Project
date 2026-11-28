import tkinter as tk

try:
    import config
except ImportError:
    from sudoku import config


class MenuView(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=config.COLOR_BG)
        self.controller = controller

        header_box = tk.Frame(
            self, bg=config.COLOR_CARD_BG, bd=2, relief="groove"
        )
        header_box.pack(padx=40, pady=(60, 30), fill="x")

        tk.Label(
            header_box,
            text="S U D O K U",
            font=("Helvetica", 24, "bold"),
            fg=config.COLOR_BTN_NEW,
            bg=config.COLOR_CARD_BG,
        ).pack(pady=(20, 5))

        tk.Label(
            header_box,
            text="Puzzle Game & Solver",
            font=("Helvetica", 11, "italic"),
            fg=config.COLOR_SUBTITLE,
            bg=config.COLOR_CARD_BG,
        ).pack(pady=(0, 20))

        btn_box = tk.Frame(self, bg=config.COLOR_BG)
        btn_box.pack(pady=10)

        btn_style = {
            "font": ("Helvetica", 11, "bold"),
            "bd": 0,
            "width": 24,
            "pady": 10,
            "cursor": "hand2",
        }

        tk.Button(
            btn_box,
            text="Start Game (Load Save)",
            command=self.controller.start_saved_game,
            bg=config.COLOR_BTN_START,
            fg=config.COLOR_BTN_FG,
            **btn_style,
        ).pack(pady=8)
        tk.Button(
            btn_box,
            text="New Game (New Board)",
            command=self.controller.start_new_game,
            bg=config.COLOR_BTN_NEW,
            fg=config.COLOR_BTN_FG,
            **btn_style,
        ).pack(pady=8)
        tk.Button(
            btn_box,
            text="How To Play",
            command=self.controller.show_how_to_play,
            bg=config.COLOR_BTN_HELP,
            fg=config.COLOR_BTN_FG,
            **btn_style,
        ).pack(pady=8)
        tk.Button(
            btn_box,
            text="Exit Application",
            command=self.controller.root.quit,
            bg=config.COLOR_BTN_EXIT,
            fg=config.COLOR_BTN_FG,
            **btn_style,
        ).pack(pady=8)
