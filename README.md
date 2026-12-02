```markdown
# Parallel Object-Oriented Sudoku Solver (CMSC 122 Project)

An Object-Oriented, multi-threaded Sudoku solver and interactive desktop application built in Java and Python. The solver modernizes Peter Norvig’s 2006 constraint propagation and search algorithm using a persistent constraint graph topology and parallelized subset elimination.

**GitHub Repository:** [https://github.com/ajvnueva/122-Project](https://github.com/ajvnueva/122-Project)

---

## Key Architectural Features

- **Object-Oriented Constraint Graph (`backend/`):** Replaces flat string dictionaries with 81 persistent `Cell` nodes interconnected via direct memory references to 20 peer nodes and 27 `Unit` containers (9 rows, 9 columns, and 9 $3 \times 3$ subgrids).
- **Parallel Extended Deductive Engine:** Concurrently evaluates all 27 units across available CPU cores (`parallelStream()`) for Order-1 (**Naked/Hidden Singles**) and Order-$k$ (**Naked/Hidden Pairs and Triples**) candidate eliminations.
- **MRV-Guided Backtracking Fallback:** Switches to Minimum Remaining Values (MRV) state-space search when complex puzzles require branching beyond deductive logic.
- **Interactive Desktop GUI (`gui/`):** Built with Python (`tkinter`), keyboard/mouse navigation, real-time conflict highlighting, hint generation, and persistent game state saving.

---

## Project Structure

```text
├── dist/
│   └── SudokuSolverApp/         # Standalone compiled executable bundle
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
* **Python 3.10+** *(only required if running directly from source code or building the executable)*.

---

## How to Run

### Option 1: Standalone Executable (Deployment)

The standalone bundle in `dist/SudokuSolverApp/` contains all bundled Python dependencies and pre-compiled Java bytecode:

* **Windows:** Open `dist\SudokuSolverApp\` (keep `SudokuSolverApp.exe` and `_internal\` together in the same folder) and double-click **`SudokuSolverApp.exe`**.
* **Linux / macOS:**
```bash
cd dist
./SudokuSolverApp

```



*(Game progress is automatically saved to `resources/savegame.json` alongside the executable.)*

### Option 2: Running from Source Code

1. **Clone the repository:**
```bash
git clone [https://github.com/ajvnueva/122-Project.git](https://github.com/ajvnueva/122-Project.git)
cd 122-Project

```


2. **Compile the Java backend:**
```bash
javac src/sudoku/backend/*.java

```


3. **Launch the Python application:**
```bash
python3 src/sudoku/main.py

```



*(On Windows, use `python src\sudoku\main.py`.)*

---

## Building the Windows Executable (`.exe`)

To compile and package the application into a standalone Windows executable using PyInstaller on a native Windows machine:

1. **Open PowerShell** in the project root directory.
2. **Create and activate a Python virtual environment** (recommended):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1

```


3. **Install PyInstaller:**
```powershell
python -m pip install pyinstaller

```


4. **Compile the Java backend classes** so PyInstaller can bundle them:
```powershell
javac src\sudoku\backend\*.java

```


5. **Build the `--onedir` Windows executable** (run as a single line in PowerShell):
```powershell
python -m PyInstaller --noconfirm --clean --onedir --windowed --paths src --paths src\sudoku --hidden-import util.solver_bridge --add-data "src\sudoku\backend\*.class;backend" --name "SudokuSolverApp" src\sudoku\main.py

```


6. **Locate and distribute the build:**
* The compiled executable is created at `dist\SudokuSolverApp\SudokuSolverApp.exe`.
* When zipping or distributing the Windows build, include the entire `dist\SudokuSolverApp\` folder so `SudokuSolverApp.exe` remains paired with its `_internal\` dependency directory.



---

## Third-Party Resources & Attributions

* **Baseline Algorithm:** Adapted and extended from Peter Norvig’s constraint propagation and search framework (*"Solving Every Sudoku Puzzle"*, 2006).

```

```
