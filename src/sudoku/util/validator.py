class SudokuValidator:
    @staticmethod
    def get_conflicting_cells(board: list[list[int]]) -> set[tuple[int, int]]:
        conflicts = set()

        for r in range(9):
            for c in range(9):
                val = board[r][c]
                if val == 0:
                    continue

                for i in range(9):
                    if i != c and board[r][i] == val:
                        conflicts.add((r, c))
                        conflicts.add((r, i))
                    if i != r and board[i][c] == val:
                        conflicts.add((r, c))
                        conflicts.add((i, c))

                sub_r, sub_c = 3 * (r // 3), 3 * (c // 3)
                for i in range(3):
                    for j in range(3):
                        cr, cc = sub_r + i, sub_c + j
                        if (cr != r or cc != c) and board[cr][cc] == val:
                            conflicts.add((r, c))
                            conflicts.add((cr, cc))

        return conflicts
