package backend;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.io.FileWriter;
import java.util.*;

/**
 * Main application driver handling CLI commands, persistent server mode,
 * file I/O operations, error checking, and high-level execution of the parallel solver.
 */
public class SudokuSolver {
    private static final int SIZE = 9;

    public static void main(String[] args) {
        if (args.length < 1) {
            System.out.println("ERROR: Missing command or parameters.");
            return;
        }

        // Persistent pipe mode: keeps one JVM alive for instant responses
        if (args[0].equalsIgnoreCase("SERVER")) {
            Scanner scanner = new Scanner(System.in);
            while (scanner.hasNextLine()) {
                String line = scanner.nextLine().trim();
                if (line.equals("EXIT")) break;
                if (line.isEmpty()) continue;

                // Expected format: COMMAND|BOARD_OR_EMPTY|SAVE_PATH
                String[] parts = line.split("\\|", -1);
                if (parts.length < 3) {
                    System.out.println("ERROR: Malformed server request.");
                    System.out.println("END_RESPONSE");
                    System.out.flush();
                    continue;
                }

                String command = parts[0].toUpperCase();
                String boardArg = parts[1].isEmpty() ? null : parts[1];
                String savePath = parts[2];

                dispatchCommand(command, boardArg, savePath);
                System.out.println("END_RESPONSE");
                System.out.flush();
            }
            return;
        }

        // Standard single-shot CLI fallback
        if (args.length < 2) {
            System.out.println("ERROR: Missing command or parameters.");
            return;
        }

        String command = args[0].toUpperCase();
        String savePath = args[args.length - 1];
        String boardArg = (args.length >= 3) ? args[1] : null;
        dispatchCommand(command, boardArg, savePath);
    }

    private static void dispatchCommand(String command, String boardArg, String savePath) {
        switch (command) {
            case "START":
                handleStart(savePath);
                break;
            case "NEW":
                handleNew(savePath);
                break;
            case "CHECK":
                if (boardArg != null) handleCheck(boardArg, savePath);
                break;
            case "HINT":
                if (boardArg != null) handleHint(boardArg, savePath);
                break;
            case "SOLVE":
                if (boardArg != null) handleSolve(boardArg, savePath);
                break;
            case "RESET":
                handleReset(savePath);
                break;
            case "SAVE":
                if (boardArg != null) {
                    String initialStr = readJsonField(savePath, "initial");
                    if (initialStr == null || initialStr.length() != 81) initialStr = boardArg;
                    writeSaveFile(savePath, initialStr, boardArg);
                }
                break;
            default:
                System.out.println("ERROR: Invalid command.");
        }
    }

    // --- Command Handlers ---

    private static void handleStart(String savePath) {
        String savedBoard = readJsonField(savePath, "board");
        if (savedBoard != null && savedBoard.length() == 81) {
            outputBoardAndErrors(savedBoard);
        } else {
            handleNew(savePath);
        }
    }

    private static void handleNew(String savePath) {
        Board board = generateRandomBoard();
        String boardStr = board.toGridString();
        writeSaveFile(savePath, boardStr, boardStr);
        outputBoardAndErrors(boardStr);
    }

    private static void handleCheck(String boardStr, String savePath) {
        String initialStr = readJsonField(savePath, "initial");
        if (initialStr == null || initialStr.length() != 81) initialStr = boardStr;
        writeSaveFile(savePath, initialStr, boardStr);
        outputBoardAndErrors(boardStr);
    }

    private static void handleReset(String savePath) {
        String initialStr = readJsonField(savePath, "initial");
        if (initialStr != null && initialStr.length() == 81) {
            writeSaveFile(savePath, initialStr, initialStr);
            outputBoardAndErrors(initialStr);
        } else {
            handleNew(savePath);
        }
    }

    private static void handleHint(String boardStr, String savePath) {
        Board board = Board.fromGridString(boardStr);
        if (board != null && solveBoardParallel(board)) {
            String solvedStr = board.toGridString();
            List<Integer> emptyIndices = new ArrayList<>();
            for (int i = 0; i < 81; i++) {
                if (i < boardStr.length() && boardStr.charAt(i) == '0') {
                    emptyIndices.add(i);
                }
            }

            String updatedStr = boardStr;
            if (!emptyIndices.isEmpty()) {
                Collections.shuffle(emptyIndices);
                int targetIdx = emptyIndices.get(0);
                char[] chars = boardStr.toCharArray();
                chars[targetIdx] = solvedStr.charAt(targetIdx);
                updatedStr = new String(chars);
            }

            String initialStr = readJsonField(savePath, "initial");
            if (initialStr == null || initialStr.length() != 81) initialStr = boardStr;
            writeSaveFile(savePath, initialStr, updatedStr);
            outputBoardAndErrors(updatedStr);
        } else {
            System.out.println("BOARD:" + boardStr);
            System.out.println("STATUS:UNSOLVABLE");
        }
    }

    private static void handleSolve(String boardStr, String savePath) {
        Board board = Board.fromGridString(boardStr);
        if (board != null && solveBoardParallel(board)) {
            String solvedStr = board.toGridString();
            String initialStr = readJsonField(savePath, "initial");
            if (initialStr == null || initialStr.length() != 81) initialStr = boardStr;
            writeSaveFile(savePath, initialStr, solvedStr);
            outputBoardAndErrors(solvedStr);
        } else {
            System.out.println("BOARD:" + boardStr);
            System.out.println("STATUS:UNSOLVABLE");
        }
    }

    private static void outputBoardAndErrors(String boardStr) {
        int[][] matrix = stringToMatrix(boardStr);
        int[][] errorMatrix = new int[SIZE][SIZE];

        for (int r = 0; r < SIZE; r++) {
            for (int c = 0; c < SIZE; c++) {
                int val = matrix[r][c];
                if (val != 0) {
                    matrix[r][c] = 0;
                    if (!canPlace(matrix, r, c, val)) {
                        errorMatrix[r][c] = 1;
                    }
                    matrix[r][c] = val;
                }
            }
        }

        StringBuilder errSb = new StringBuilder();
        for (int r = 0; r < SIZE; r++) {
            for (int c = 0; c < SIZE; c++) {
                errSb.append(errorMatrix[r][c]);
            }
        }

        System.out.println("BOARD:" + boardStr);
        System.out.println("ERROR:" + errSb.toString());
        System.out.println("STATUS:OK");
    }

    private static boolean canPlace(int[][] matrix, int row, int col, int num) {
        for (int i = 0; i < SIZE; i++) {
            if (matrix[row][i] == num) return false;
            if (matrix[i][col] == num) return false;
            int subRow = 3 * (row / 3) + i / 3;
            int subCol = 3 * (col / 3) + i % 3;
            if (matrix[subRow][subCol] == num) return false;
        }
        return true;
    }

    private static int[][] stringToMatrix(String str) {
        int[][] matrix = new int[SIZE][SIZE];
        for (int i = 0; i < 81; i++) {
            char ch = (i < str.length()) ? str.charAt(i) : '0';
            matrix[i / SIZE][i % SIZE] = (ch >= '1' && ch <= '9') ? (ch - '0') : 0;
        }
        return matrix;
    }

    // --- Parallel OO Constraint Propagation Solver Engine ---

    public static boolean solveBoardParallel(Board board) {
        if (!board.initializeConstraints()) {
            return false;
        }
        return propagateAndSearch(board);
    }

    private static boolean propagateAndSearch(Board board) {
        // Phase 1: Parallel Extended Deductive Engine
        while (true) {
            List<EliminationDelta> deltas = board.runParallelDeductionPass();
            if (deltas == null) {
                return false; // Contradiction detected during parallel scan
            }
            if (deltas.isEmpty()) {
                break; // Logic impasse reached
            }
            if (!board.applyDeltas(deltas)) {
                return false; // Contradiction caused by domain collapse
            }
        }

        if (board.isSolved()) {
            return true;
        }

        // Phase 2: Fallback State-Space Search (MRV Heuristic Selection)
        Cell mrvCell = board.getMRVCell();
        if (mrvCell == null) {
            return board.isSolved();
        }

        List<Integer> candidatesToTry = new ArrayList<>(mrvCell.getCandidates());
        for (int cand : candidatesToTry) {
            Board snapshot = board.cloneBoard();
            Cell target = snapshot.getCell(mrvCell.getRow(), mrvCell.getCol());
            target.assignValue(cand);
            if (propagateAndSearch(snapshot)) {
                board.copyStateFrom(snapshot);
                return true;
            }
        }

        return false;
    }

    private static Board generateRandomBoard() {
        Board board = new Board();
        Random rand = new Random();
        solveRandomBoard(board, rand);

        List<Integer> indices = new ArrayList<>();
        for (int i = 0; i < 81; i++) indices.add(i);
        Collections.shuffle(indices, rand);

        int removals = 50;
        for (int idx : indices) {
            if (removals == 0) break;
            int r = idx / SIZE;
            int c = idx % SIZE;
            board.getCell(r, c).clearValue();
            removals--;
        }

        return board;
    }

    private static boolean solveRandomBoard(Board board, Random rand) {
        Cell cell = board.getMRVCell();
        if (cell == null) return board.isSolved();

        List<Integer> cands = new ArrayList<>(cell.getCandidates());
        Collections.shuffle(cands, rand);

        for (int val : cands) {
            Board snapshot = board.cloneBoard();
            Cell target = snapshot.getCell(cell.getRow(), cell.getCol());
            target.assignValue(val);
            if (target.getPeers().stream().noneMatch(p -> p.getValue() == val)) {
                if (solveRandomBoard(snapshot, rand)) {
                    board.copyStateFrom(snapshot);
                    return true;
                }
            }
        }
        return false;
    }

    // --- File IO Utilities ---

    private static String readJsonField(String path, String field) {
        try {
            File f = new File(path);
            if (!f.exists()) return null;
            try (BufferedReader br = new BufferedReader(new FileReader(f))) {
                StringBuilder sb = new StringBuilder();
                String line;
                while ((line = br.readLine()) != null) {
                    sb.append(line.trim());
                }
                String content = sb.toString();
                String key = "\"" + field + "\":";
                if (content.contains(key)) {
                    int start = content.indexOf(key) + key.length();
                    int quoteStart = content.indexOf("\"", start) + 1;
                    int quoteEnd = content.indexOf("\"", quoteStart);
                    return content.substring(quoteStart, quoteEnd);
                }
            }
        } catch (Exception e) {
            // Suppress missing field errors
        }
        return null;
    }

    private static void writeSaveFile(String path, String initialBoard, String currentBoard) {
        try {
            File f = new File(path);
            if (f.getParentFile() != null) f.getParentFile().mkdirs();
            try (FileWriter fw = new FileWriter(f)) {
                fw.write("{\n  \"initial\": \"" + initialBoard + "\",\n  \"board\": \"" + currentBoard + "\"\n}");
            }
        } catch (Exception e) {
            // Suppress file save errors
        }
    }
}
