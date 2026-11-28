import os
import sys

# Base Directories
import os
import sys

# Base Directories
if getattr(sys, 'frozen', False):
    # Running as a PyInstaller bundled executable
    SUDOKU_DIR = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
    APP_DIR = os.path.dirname(sys.executable)
    RESOURCES_DIR = os.path.join(APP_DIR, "resources")
else:
    # Running normally via Python interpreter
    SUDOKU_DIR = os.path.dirname(os.path.abspath(__file__))
    SRC_DIR = os.path.dirname(SUDOKU_DIR)
    RESOURCES_DIR = os.path.join(SRC_DIR, "resources")

BACKEND_DIR = os.path.join(SUDOKU_DIR, "backend")

os.makedirs(RESOURCES_DIR, exist_ok=True)

# File Paths
SAVE_FILE_PATH = os.path.join(RESOURCES_DIR, "savegame.json")
JAVA_SOLVER_SRC = os.path.join(BACKEND_DIR, "SudokuSolver.java")
JAVA_SOLVER_CLASS = os.path.join(BACKEND_DIR, "SudokuSolver.class")

# Color Palette (Catppuccin Mocha)
COLOR_BG = "#1E1E2E"
COLOR_CARD_BG = "#181825"
COLOR_GRID_BG = "#313244"
COLOR_CELL_BG = "#11111B"
COLOR_TEXT = "#CDD6F4"
COLOR_SUBTITLE = "#A6ADC8"

# Highlight Colors
COLOR_FOCUS_BG = "#45475A"
COLOR_INVALID_BG = "#F38BA8"
COLOR_INVALID_FG = "#11111B"

# Button Palette
COLOR_BTN_START = "#A6E3A1"
COLOR_BTN_NEW = "#89B4FA"
COLOR_BTN_HELP = "#CBA6F7"
COLOR_BTN_EXIT = "#F38BA8"
COLOR_BTN_SAVE = "#FAB387"
COLOR_BTN_FG = "#11111B"

HOW_TO_PLAY_TEXT = (
    "S U D O K U   R U L E S\n\n"
    "1. Objective:\n"
    "   Fill the 9x9 grid so every row, column, and 3x3 subgrid\n"
    "   contains digits 1 to 9 without duplicates.\n\n"
    "2. Game Controls:\n"
    "   • Click any cell or use ARROW KEYS to navigate.\n"
    "   • Type digits 1-9 to insert numbers.\n"
    "   • Backspace/Delete clears a cell.\n\n"
    "3. Real-Time Warnings:\n"
    "   Conflicting duplicate entries highlight in pink/red.\n\n"
    "4. Features:\n"
    "   • Start Game: Restores saved progress from resources/savegame.json.\n"
    "   • New Game: Generates a randomized board using Java backend.\n"
    "   • Solve Grid: Solves active board via Parallel Java CSP Engine."
)

SAMPLE_PUZZLES = [
    "530070000600195000098000060800060003400803001700020006060000280000419005000080079",
    "000000085000210009960080100500800016000000000890006007009070052300054000480000000",
    "000801000080000043500000000000070800000000102020030000600000075003400000000200600",
]
