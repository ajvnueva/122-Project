package backend;

import java.util.ArrayList;
import java.util.List;

/**
 * Container representing a single Sudoku unit (Row, Column, or 3x3 Box)
 * containing 9 pointer references to constituent Cell objects.
 */
public class Unit {
    private final String type;
    private final int index;
    private final List<Cell> cells = new ArrayList<>(9);

    public Unit(String type, int index) {
        this.type = type;
        this.index = index;
    }

    public String getType() { return type; }
    public int getIndex() { return index; }
    public List<Cell> getCells() { return cells; }
}
