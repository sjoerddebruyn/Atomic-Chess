Atomic Chess — portfolio project
================================

**Short description:**
- This is a compact Python implementation of Atomic Chess rules intended as a portfolio project. It models a chess board, validates moves for each piece type, enforces turn order, and implements atomic captures (explosions) that remove pieces in a 3x3 area.

**Why this project:**
- Demonstrates understanding of board modeling, rule enforcement, and handling non-standard chess mechanics (atomic captures). It's a small codebase suitable for speaking about design decisions and trade-offs during interviews or on a portfolio page.

**What the program contains**
- **`ChessVar.py`**: The main source file. Key classes:
    - `ChessVar`: game controller (tracks current turn, exposes `make_move`, `print_board`, `get_game_state`).
    - `Board`: stores the board as a dictionary mapping `a1`..`h8` to string tokens (e.g. `"W.P"`, `"B.K"`, `" _ "`) and contains move validation, collision checks, and explosion logic.
    - `IllegalMove` / `GameOver`: custom exceptions used for error handling.

**Key behavior & rules implemented**
- Piece rules: pawn (incl. initial two-square move and captures), knight, bishop, rook, queen, king.
- Collision checking for sliding pieces (bishop/rook/queen) to prevent moving through other pieces.
- Atomic captures: when a capture occurs, a 3x3 area centered on the capture square is cleared. If both kings would be removed by the explosion the capture is disallowed.

Usage (quick)
-------------
Open PowerShell in the project folder and run the demo or interact in a REPL. Examples:

One-liner test:
```powershell
py -c "from ChessVar import ChessVar; g=ChessVar(); g.make_move('a2','a4'); g.print_board(); print(g.get_game_state())"
```

Run the demo script:
```powershell
py run_moves.py
```

Interactive example (Python REPL):
```python
from ChessVar import ChessVar
g = ChessVar()
print(g.make_move('d2','d4'))  # True
print(g.make_move('g7','g5'))  # True
print(g.make_move('c1','g5'))  # True (atomic capture)
g.print_board()
print(g.get_game_state())      # 'UNFINISHED'
```

Lessons learned
--------------
- Value of clear data models: the initial code relied on substring checks; extracting a `piece_code` made validation clearer and reduced bugs.
- Edge-case handling matters: special rules for atomic captures required careful handling of board borders and simultaneous king removals.
- Iterative improvements: refactoring helpers to use direct dictionary lookups improved clarity and performance.
- Testing importance: this kind of rule-heavy logic benefits greatly from unit tests that exercise legal/illegal moves and explosion outcomes.

