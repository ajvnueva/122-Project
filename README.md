# Parallel Object-Oriented Sudoku Solver (CMSC 122 Project)

An Object-Oriented, multi-threaded Sudoku solver and interactive desktop application built in Java and Python. The solver modernizes Peter Norvig’s 2006 constraint propagation and search algorithm using a persistent constraint graph topology and parallelized subset elimination.

---

## Key Architectural Features

* **Object-Oriented Constraint Graph (`backend/`):** Replaces flat string dictionaries with 81 persistent `Cell` nodes interconnected via direct memory references to 20 peer nodes and 27 `Unit` containers (9 rows, 9 columns, and 9 $3 \times 3$ subgrids).
* **Parallel Extended Deductive Engine:** Concurrently evaluates all 27 units across available CPU cores (`parallelStream()`) for Order-1 (**Naked/Hidden Singles**) and Order-$k$ (**Naked/Hidden Pairs and Triples**) candidate eliminations.
* **MRV-Guided Backtracking Fallback:** Switches to Minimum Remaining Values (MRV) state-space search when complex puzzles require branching beyond deductive logic.
* **Interactive Desktop GUI (`gui/`):** Built with Python (`tkinter`), keyboard/mouse navigation, real-time conflict highlighting, hint generation, and persistent game state saving.

---

## Project Structure

```text
├── dist/
│   └── SudokuSolverApp          # Standalone compiled executable binary
├── src/
│   ├── resources/               # Persistent save state (savegame.json)
│   └── sudoku/
│       ├── backend/             # Modularized Java Parallel CSP Engine
│       │   ├── Board.java
│       │   ├── Cell.java
│       │   ├── EliminationDelta.java
│       │   ├── SudokuSolver.java
│       │   └── Unit.java
│       ├── gui/                 # Python Desktop Interface
│       ├── util/                # Python-to-Java Subprocess Bridge
│       ├── config.py            # Path & Theme Configuration
│       └── main.py              # Application Entry Point
└── README.md
```

---

## System Requirements

* **Java Runtime Environment (JRE) / JDK 17 or higher** (`java` must be accessible in the system `PATH` to execute the backend solver engine).
* **Python 3.10+** *(only required if running directly from source code rather than the standalone executable)*.

---

## How to Run

### Option 1: Standalone Executable (Deployment)
The standalone binary in `dist/` contains all bundled Python dependencies and pre-compiled Java bytecode:

```bash
cd dist
./SudokuSolverApp
```
*(Game progress is automatically saved to `dist/resources/savegame.json`.)*

### Option 2: Running from Source Code
1. **Compile the Java backend:**
   ```bash
   javac src/sudoku/backend/*.java
   ```
2. **Launch the Python application:**
   ```bash
   python3 src/sudoku/main.py
   ```

---

## Third-Party Resources & Attributions

* **Baseline Algorithm:** Adapted and extended from Peter Norvig’s constraint propagation and search framework (*"Solving Every Sudoku Puzzle"*, 2006).
