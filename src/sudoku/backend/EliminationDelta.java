package backend;

/**
 * Immutable delta payload representing a candidate removal proposal generated
 * during parallel unit inspection passes.
 */
public class EliminationDelta {
    private final int cellIndex;
    private final int candidateToRemove;

    public EliminationDelta(int cellIndex, int candidateToRemove) {
        this.cellIndex = cellIndex;
        this.candidateToRemove = candidateToRemove;
    }

    public int getCellIndex() { return cellIndex; }
    public int getCandidateToRemove() { return candidateToRemove; }
}
