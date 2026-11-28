# src/sudoku/main.py
import sys
import os

# Add src/sudoku to sys.path
SUDOKU_DIR = os.path.dirname(os.path.abspath(__file__))
if SUDOKU_DIR not in sys.path:
    sys.path.insert(0, SUDOKU_DIR)

import tkinter as tk
from gui.app import SudokuApp

def main():
    root = tk.Tk()
    app = SudokuApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
