package backend;

import java.util.*;

public class Board {
    private final Cell[] cells = new Cell[81];
    private final List<Unit> units = new ArrayList<>(27);

    public Board() {
        for (int r = 0; r < 9; r++) {
            for (int c = 0; c < 9; c++) {
                cells[r * 9 + c] = new Cell(r, c);
            }
        }

        for (int i = 0; i < 9; i++) {
            Unit rowUnit = new Unit("ROW", i);
            Unit colUnit = new Unit("COL", i);
            Unit boxUnit = new Unit("BOX", i);

            for (int j = 0; j < 9; j++) {
                Cell rCell = cells[i * 9 + j];
                rowUnit.getCells().add(rCell);
                rCell.getUnits().add(rowUnit);

                Cell cCell = cells[j * 9 + i];
                colUnit.getCells().add(cCell);
                cCell.getUnits().add(colUnit);

                int boxRow = 3 * (i / 3) + j / 3;
                int boxCol = 3 * (i % 3) + j % 3;
                Cell bCell = cells[boxRow * 9 + boxCol];
                boxUnit.getCells().add(bCell);
                bCell.getUnits().add(boxUnit);
            }

            units.add(rowUnit);
            units.add(colUnit);
            units.add(boxUnit);
        }

        for (Cell cell : cells) {
            Set<Cell> peerSet = new HashSet<>();
            for (Unit u : cell.getUnits()) {
                for (Cell neighbor : u.getCells()) {
                    if (neighbor != cell) {
                        peerSet.add(neighbor);
                    }
                }
            }
            cell.getPeers().addAll(peerSet);
        }
    }

    public Cell getCell(int r, int c) { return cells[r * 9 + c]; }
    public Cell[] getCells() { return cells; }
    public List<Unit> getUnits() { return units; }

    public static Board fromGridString(String gridStr) {
        Board b = new Board();
        for (int i = 0; i < 81; i++) {
            char ch = (i < gridStr.length()) ? gridStr.charAt(i) : '0';
            if (ch >= '1' && ch <= '9') {
                b.cells[i].assignValue(ch - '0');
            } else {
                b.cells[i].clearValue();
            }
        }
        return b;
    }

    public String toGridString() {
        StringBuilder sb = new StringBuilder();
        for (Cell cell : cells) {
            sb.append(cell.getValue());
        }
        return sb.toString();
    }

    public boolean initializeConstraints() {
        for (Cell cell : cells) {
            if (cell.getValue() != 0) {
                int val = cell.getValue();
                for (Cell peer : cell.getPeers()) {
                    if (peer.getValue() == val) return false;
                    peer.removeCandidate(val);
                }
            }
        }
        return true;
    }

    public List<EliminationDelta> runParallelDeductionPass() {
        List<EliminationDelta> deltas = Collections.synchronizedList(new ArrayList<>());
        boolean[] contradiction = new boolean[]{false};

        units.parallelStream().forEach(unit -> {
            if (contradiction[0]) return;
            List<Cell> uCells = unit.getCells();

            // 1. Order-1: Direct Value Propagation & Naked Singles
            for (Cell c : uCells) {
                if (c.getValue() != 0) {
                    int val = c.getValue();
                    for (Cell p : c.getPeers()) {
                        if (p.getValue() == 0 && p.getCandidates().contains(val)) {
                            deltas.add(new EliminationDelta(p.getIndex(), val));
                        }
                    }
                } else if (c.getCandidates().size() == 1) {
                    int cand = c.getCandidates().iterator().next();
                    for (Cell p : c.getPeers()) {
                        if (p.getValue() == 0 && p.getCandidates().contains(cand)) {
                            deltas.add(new EliminationDelta(p.getIndex(), cand));
                        }
                    }
                } else if (c.getCandidates().isEmpty()) {
                    contradiction[0] = true;
                }
            }

            // 2. Order-1: Hidden Singles
            for (int digit = 1; digit <= 9; digit++) {
                final int d = digit;
                boolean alreadyPlaced = false;
                List<Cell> matchingCells = new ArrayList<>();

                for (Cell c : uCells) {
                    if (c.getValue() == d) {
                        alreadyPlaced = true;
                        break;
                    }
                    if (c.getValue() == 0 && c.getCandidates().contains(d)) {
                        matchingCells.add(c);
                    }
                }

                if (!alreadyPlaced) {
                    if (matchingCells.isEmpty()) {
                        contradiction[0] = true; // Contradiction: Digit cannot be placed anywhere in unit
                    } else if (matchingCells.size() == 1) {
                        Cell target = matchingCells.get(0);
                        for (int cand : target.getCandidates()) {
                            if (cand != d) {
                                deltas.add(new EliminationDelta(target.getIndex(), cand));
                            }
                        }
                    }
                }
            }

            // 3. Order-k Subsets
            evaluateNakedSubsets(uCells, 2, deltas);
            evaluateNakedSubsets(uCells, 3, deltas);
            evaluateHiddenSubsets(uCells, 2, deltas);
            evaluateHiddenSubsets(uCells, 3, deltas);
        });

        if (contradiction[0]) return null;
        return deltas;
    }

    private void evaluateNakedSubsets(List<Cell> unitCells, int k, List<EliminationDelta> deltas) {
        List<Cell> unassigned = new ArrayList<>();
        for (Cell c : unitCells) {
            if (c.getValue() == 0 && !c.getCandidates().isEmpty() && c.getCandidates().size() <= k) {
                unassigned.add(c);
            }
        }

        if (unassigned.size() < k) return;

        List<List<Cell>> combinations = getCombinations(unassigned, k);
        for (List<Cell> combo : combinations) {
            Set<Integer> unionCandidates = new HashSet<>();
            for (Cell c : combo) unionCandidates.addAll(c.getCandidates());

            if (unionCandidates.size() == k) {
                for (Cell uCell : unitCells) {
                    if (uCell.getValue() == 0 && !combo.contains(uCell)) {
                        for (int cand : unionCandidates) {
                            if (uCell.getCandidates().contains(cand)) {
                                deltas.add(new EliminationDelta(uCell.getIndex(), cand));
                            }
                        }
                    }
                }
            }
        }
    }

    private void evaluateHiddenSubsets(List<Cell> unitCells, int k, List<EliminationDelta> deltas) {
        List<Integer> activeDigits = new ArrayList<>();
        for (int d = 1; d <= 9; d++) {
            final int digit = d;
            if (unitCells.stream().noneMatch(c -> c.getValue() == digit)) {
                activeDigits.add(d);
            }
        }

        if (activeDigits.size() < k) return;

        List<List<Integer>> digitCombos = getCombinations(activeDigits, k);
        for (List<Integer> combo : digitCombos) {
            Set<Cell> containingCells = new HashSet<>();
            for (Cell c : unitCells) {
                if (c.getValue() == 0) {
                    for (int d : combo) {
                        if (c.getCandidates().contains(d)) {
                            containingCells.add(c);
                            break;
                        }
                    }
                }
            }

            if (containingCells.size() == k) {
                for (Cell hCell : containingCells) {
                    for (int cand : hCell.getCandidates()) {
                        if (!combo.contains(cand)) {
                            deltas.add(new EliminationDelta(hCell.getIndex(), cand));
                        }
                    }
                }
            }
        }
    }

    public boolean applyDeltas(List<EliminationDelta> deltas) {
        for (EliminationDelta delta : deltas) {
            Cell cell = cells[delta.getCellIndex()];
            if (cell.getValue() == 0 && cell.getCandidates().contains(delta.getCandidateToRemove())) {
                cell.removeCandidate(delta.getCandidateToRemove());
                
                if (cell.getCandidates().isEmpty()) {
                    return false; // Domain collapse -> Genuine contradiction
                }
                
                if (cell.getCandidates().size() == 1) {
                    int val = cell.getCandidates().iterator().next();
                    cell.assignValue(val);
                }
            }
        }
        return true; // Return true regardless of redundant deltas
    }

    public boolean isSolved() {
        for (Cell c : cells) {
            if (c.getValue() == 0 || c.getCandidates().size() != 1) return false;
        }
        return true;
    }

    public Cell getMRVCell() {
        Cell minCell = null;
        int minSize = 10;
        for (Cell c : cells) {
            if (c.getValue() == 0) {
                int size = c.getCandidates().size();
                if (size < minSize) {
                    minSize = size;
                    minCell = c;
                }
            }
        }
        return minCell;
    }

    public Board cloneBoard() {
        Board copy = new Board();
        for (int i = 0; i < 81; i++) {
            copy.cells[i].value = this.cells[i].value;
            copy.cells[i].candidates.clear();
            copy.cells[i].candidates.addAll(this.cells[i].candidates);
        }
        return copy;
    }

    public void copyStateFrom(Board other) {
        for (int i = 0; i < 81; i++) {
            this.cells[i].value = other.cells[i].value;
            this.cells[i].candidates.clear();
            this.cells[i].candidates.addAll(other.cells[i].candidates);
        }
    }

    private static <T> List<List<T>> getCombinations(List<T> list, int k) {
        List<List<T>> result = new ArrayList<>();
        combineHelper(list, k, 0, new ArrayList<>(), result);
        return result;
    }

    private static <T> void combineHelper(List<T> list, int k, int start, List<T> current, List<List<T>> result) {
        if (current.size() == k) {
            result.add(new ArrayList<>(current));
            return;
        }
        for (int i = start; i < list.size(); i++) {
            current.add(list.get(i));
            combineHelper(list, k, i + 1, current, result);
            current.remove(current.size() - 1);
        }
    }
}
