package backend;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class Cell {
    private final int row;
    private final int col;
    private final int index;
    int value;
    final Set<Integer> candidates = new HashSet<>();
    private final List<Cell> peers = new ArrayList<>(20);
    private final List<Unit> units = new ArrayList<>(3);

    public Cell(int row, int col) {
        this.row = row;
        this.col = col;
        this.index = row * 9 + col;
        this.value = 0;
        for (int i = 1; i <= 9; i++) {
            this.candidates.add(i);
        }
    }

    public int getRow() { return row; }
    public int getCol() { return col; }
    public int getIndex() { return index; }
    public int getValue() { return value; }
    public Set<Integer> getCandidates() { return candidates; }
    public List<Cell> getPeers() { return peers; }
    public List<Unit> getUnits() { return units; }

    public void assignValue(int val) {
        this.value = val;
        this.candidates.clear();
        if (val != 0) {
            this.candidates.add(val);
            // Instantly propagate elimination to all 20 peer cells
            for (Cell peer : peers) {
                peer.removeCandidate(val);
            }
        } else {
            for (int i = 1; i <= 9; i++) this.candidates.add(i);
        }
    }

    public void clearValue() {
        assignValue(0);
    }

    public boolean removeCandidate(int cand) {
        return this.candidates.remove(cand);
    }
}
