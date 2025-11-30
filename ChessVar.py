class IllegalMove(Exception):
    """
    Definition for an illegal move exception
    """
    pass


class GameOver(Exception):
    """
    Definition to raise an exception in the case the game has ended
    """
    pass


class ChessVar:
    """
    Creates the chess game. Allows user to make moves, check game state, and print game board.
    """
    def __init__(self):
        """
        Initializes the turn count, the current team (default white as start) and creates the initial board
        by calling the board class.
        """
        self._turn_count = 0
        self._current_team = "W"
        self._board = Board()

    def get_game_state(self):
        """
        Returns the state of the game, either the game has ended and the winning team is returned
        or the state is returned as unfinished
        """
        if self._board.white_king_status() is False:
            return "BLACK_WON"
        elif self._board.black_king_status() is False:
            return "WHITE_WON"
        else:
            return "UNFINISHED"

    def make_move(self, from_pos, to_pos):
        """
        Checks validity of the move, if valid, the move is made. Also calls turn tracker to update team
        """
        # Perform move; move_validity will raise exceptions on illegal moves or game over.
        self._board.move_validity(from_pos, to_pos, self._current_team)
        self.turn_tracker()
        # Return True to indicate the move completed successfully
        return True

    def print_board(self):
        """
        The main function to print the board, passes the current board to the printing function
        """
        board = self._board.get_board()
        return self.helper_print_board(board)

    @staticmethod
    def helper_print_board(board_to_print):
        """
        Prints the current board to the text file Chess_Board.txt
        """
        # Write rows in the order stored by the board dict (a1..h8)
        count = 0
        with open("Chess_Board.txt", 'w') as outfile:
            for _, value in board_to_print.items():
                count += 1
                # write value plus a space for first 7 items in a row
                if count < 8:
                    outfile.write(value + " ")
                # on the 8th item write the value and newline, then reset
                elif count == 8:
                    outfile.write(value + '\n')
                    count = 0

    def turn_tracker(self):
        """
        Updates whose turn it is
        """
        self._turn_count += 1
        if self._turn_count % 2 == 0:
            self._current_team = "W"
        else:
            self._current_team = "B"
        return


class Board:
    """
    This class creates the game board. It also holds all the condition to make a move valid as well as the methods
    to move and remove pieces.
    """
    def __init__(self):
        """
        Creates a private board object for use in the rest of the class. Uses the generate method to create an initial
        board
        """
        self._board = Board.generate_blank_board()

    def get_board(self):
        """
        Get function to make the board accessible to other classes
        """
        return self._board

    @staticmethod
    def generate_blank_board():
        """
        Generates a dictionary of key-value pairs for the positions of the board. Fills them with placeholders and calls
        the populate method to fill in the initial pieces
        """
        letter_list = ["a", "b", "c", "d", "e", "f", "g", "h"]
        board_list = []
        for number in range(1, 9):
            for letter in letter_list:
                board_list.append(letter + str(number))
        some_dict = {}
        for combination in board_list:
            some_dict[combination] = " _ "
        initial_board = Board.populate_board(some_dict)
        return initial_board

    @staticmethod
    def populate_board(blank_board):
        """
        Fills the empty board with the required pieces in their initial positions
        """
        count = 0
        for pos in blank_board:
            if count in range(8, 16) or count in range(48, 56):  # pawn
                blank_board[pos] = "P"
            if count == 0 or count == 7 or count == 56 or count == 63:  # rook
                blank_board[pos] = "R"
            if count == 1 or count == 6 or count == 57 or count == 62:  # knight
                blank_board[pos] = "H"
            if count == 2 or count == 5 or count == 58 or count == 61:  # bishop
                blank_board[pos] = "B"
            if count == 3 or count == 59:  # queen
                blank_board[pos] = "Q"
            if count == 4 or count == 60:  # king
                blank_board[pos] = "K"
            if count in range(0, 16):   # assign team value for white
                blank_board[pos] = "W." + blank_board[pos]
            if count in range(48, 64):  # assign team value for black
                blank_board[pos] = "B." + blank_board[pos]
            count += 1
        return blank_board

    def check_from_pos(self, from_pos):
        """
        Checks if there exists a piece at the from position
        """
        # Direct dictionary lookup is faster and clearer than iterating.
        val = self._board.get(from_pos)
        if val is None:
            return False
        return val != ' _ '

    def check_to_pos(self, to_pos):
        """
        Checks if the to position is occupied or empty
        """
        val = self._board.get(to_pos)
        if val is None:
            return "Empty"
        return "Empty" if val == ' _ ' else "Occupied"

    def white_king_status(self):
        """
        Checks white king status, returns true if still on board
        """
        return any(value == "W.K" for value in self._board.values())

    def black_king_status(self):
        """
        Checks black king status, returns true if still on board
        """
        return any(value == "B.K" for value in self._board.values())

    def piece_move(self, from_pos, to_pos, team):
        """
        Checks turn to see if team is allowed to move. Then checks what piece is moving. Ensures the move made is legal,
        otherwise raises an exception explaining what move cannot be made and why.
        """
        # Pull current piece and coordinates; use simple helpers for clarity
        current_piece = self._board[from_pos]
        to_pos_letter_val = ord(to_pos[0])
        to_pos_digit_val = int(to_pos[1])
        from_pos_letter_val = ord(from_pos[0])
        from_pos_digit_val = int(from_pos[1])

        # piece code is the character after the team prefix, e.g. 'P', 'K', 'Q'
        piece_code = current_piece.split('.')[-1]

        # ensure it's the correct team's turn
        if current_piece.startswith("W.") and team != "W":
            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. "
                              f"That is a white piece and it is not white's turn.")
        if current_piece.startswith("B.") and team != "B":
            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. "
                              f"That is a black piece and it is not black's turn.")

        # Pawn movement and capture logic
        if piece_code == "P":
            if current_piece.startswith("W."):
                if self.check_to_pos(to_pos) == "Empty":
                    # initial two-square move
                    if (to_pos_digit_val - from_pos_digit_val) == 2 and from_pos_digit_val == 2 \
                            and (to_pos_letter_val - from_pos_letter_val) == 0:
                        return True
                    # single square forward
                    elif (to_pos_digit_val - from_pos_digit_val) == 1 \
                            and (to_pos_letter_val - from_pos_letter_val) == 0:
                        return True
                    else:
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. "
                                          f"A pawn cannot make the desired move.")
                else:
                    # capture diagonally
                    if (to_pos_digit_val - from_pos_digit_val) == 1 and \
                            abs(to_pos_letter_val - from_pos_letter_val) == 1:
                        return True
                    else:
                        raise IllegalMove(
                            f"The move {from_pos, to_pos} is illegal. A pawn cannot make the desired move.")

            else:  # black pawn
                if self.check_to_pos(to_pos) == "Empty":
                    if (to_pos_digit_val - from_pos_digit_val) == -2 and from_pos_digit_val == 7 \
                            and (to_pos_letter_val - from_pos_letter_val) == 0:
                        return True
                    elif (to_pos_digit_val - from_pos_digit_val) == -1 \
                            and (to_pos_letter_val - from_pos_letter_val) == 0:
                        return True
                    else:
                        raise IllegalMove(
                            f"The move {from_pos, to_pos} is illegal. A pawn cannot make the desired move.")
                else:
                    if (to_pos_digit_val - from_pos_digit_val) == -1 and \
                            abs(to_pos_letter_val - from_pos_letter_val) == 1:
                        return True
                    else:
                        raise IllegalMove(
                            f"The move {from_pos, to_pos} is illegal. A pawn cannot make the desired move.")

        # Knight moves (jumps)
        if piece_code == "H":
            if (abs(to_pos_letter_val - from_pos_letter_val) == 1 and abs(to_pos_digit_val - from_pos_digit_val) == 2) \
                    or (abs(to_pos_letter_val - from_pos_letter_val) == 2 and abs(to_pos_digit_val - from_pos_digit_val) == 1):
                return True
            else:
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. A knight cannot make the desired move.")

        # Bishop moves (diagonals)
        if piece_code == "B":
            if abs(to_pos_letter_val - from_pos_letter_val) == abs(to_pos_digit_val - from_pos_digit_val):
                return True
            else:
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. A bishop cannot make the desired move.")

        # Rook moves (straight)
        if piece_code == "R":
            if (abs(to_pos_digit_val - from_pos_digit_val) >= 1 and abs(to_pos_letter_val - from_pos_letter_val) == 0) \
                    or (abs(to_pos_digit_val - from_pos_digit_val) == 0 and abs(to_pos_letter_val - from_pos_letter_val) >= 1):
                return True
            else:
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. A rook cannot make the desired move.")

        # Queen moves (combination)
        if piece_code == "Q":
            if (abs(to_pos_letter_val - from_pos_letter_val) == abs(to_pos_digit_val - from_pos_digit_val)) \
                    or ((abs(to_pos_digit_val - from_pos_digit_val) >= 1 and abs(to_pos_letter_val - from_pos_letter_val) == 0) \
                        or (abs(to_pos_digit_val - from_pos_digit_val) == 0 and abs(to_pos_letter_val - from_pos_letter_val) >= 1)):
                return True
            else:
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. A queen cannot make the desired move.")

        # King moves (one square any direction)
        if piece_code == "K":
            if (abs(to_pos_letter_val - from_pos_letter_val) == 1 and abs(to_pos_digit_val - from_pos_digit_val) == 1) \
                    or (abs(to_pos_letter_val - from_pos_letter_val) == 0 and abs(to_pos_digit_val - from_pos_digit_val) == 1) \
                    or (abs(to_pos_letter_val - from_pos_letter_val) == 1 and abs(to_pos_digit_val - from_pos_digit_val) == 0):
                return True
            else:
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. A king cannot make the desired move.")

    @staticmethod
    def piece_removal(to_pos):
        """
        Creates a 3 x 3 area that must be removed. Accounts for borders to prevent removing out of limits.
        """
        pos_letter = ord(to_pos[0])
        pos_digit = int(to_pos[1])

        # creates a list of positions to be cleared
        if 104 > pos_letter > 97 and 8 > pos_digit > 1:
            remove_list = [to_pos, chr(pos_letter+1) + str(pos_digit + 1), chr(pos_letter + 1) + str(pos_digit),
                           chr(pos_letter + 1) + str(pos_digit - 1), chr(pos_letter - 1) + str(pos_digit + 1),
                           chr(pos_letter - 1) + str(pos_digit), chr(pos_letter - 1) + str(pos_digit - 1),
                           chr(pos_letter) + str(pos_digit + 1), chr(pos_letter) + str(pos_digit - 1)]
            return remove_list
        # To ensure no removal outside boundaries : top and right
        elif pos_letter == 104 and pos_digit == 8:
            remove_list = [to_pos, chr(pos_letter) + str(pos_digit), chr(pos_letter - 1) + str(pos_digit),
                           chr(pos_letter - 1) + str(pos_digit - 1), chr(pos_letter) + str(pos_digit - 1)]
            return remove_list
        # To ensure no removal outside boundaries : bottom and right
        elif pos_letter == 104 and pos_digit == 1:
            remove_list = [to_pos, chr(pos_letter) + str(pos_digit + 1), chr(pos_letter) + str(pos_digit),
                           chr(pos_letter - 1) + str(pos_digit + 1), chr(pos_letter - 1) + str(pos_digit)]
            return remove_list
        # To ensure no removal outside boundaries : top and left
        elif pos_letter == 97 and pos_digit == 8:
            remove_list = [to_pos, chr(pos_letter + 1) + str(pos_digit), chr(pos_letter + 1) + str(pos_digit - 1),
                           chr(pos_letter) + str(pos_digit), chr(pos_letter) + str(pos_digit - 1)]
            return remove_list
        # To ensure no removal outside boundaries : bottom and left
        elif pos_letter == 97 and pos_digit == 1:
            remove_list = [to_pos, chr(pos_letter + 1) + str(pos_digit + 1), chr(pos_letter + 1) + str(pos_digit),
                           chr(pos_letter) + str(pos_digit + 1), chr(pos_letter) + str(pos_digit)]
            return remove_list

        # To ensure no removal outside boundaries : right
        elif pos_letter == 104:
            remove_list = [to_pos, chr(pos_letter - 1) + str(pos_digit + 1),
                           chr(pos_letter - 1) + str(pos_digit), chr(pos_letter - 1) + str(pos_digit - 1),
                           chr(pos_letter) + str(pos_digit + 1), chr(pos_letter) + str(pos_digit - 1)]
            return remove_list

        # To ensure no removal outside boundaries : top
        elif pos_digit == 8:
            remove_list = [to_pos, chr(pos_letter + 1) + str(pos_digit), chr(pos_letter + 1) + str(pos_digit - 1),
                           chr(pos_letter - 1) + str(pos_digit), chr(pos_letter - 1) + str(pos_digit - 1),
                           chr(pos_letter) + str(pos_digit - 1)]
            return remove_list

        # To ensure no removal outside boundaries : left
        elif pos_letter == 97:
            remove_list = [to_pos, chr(pos_letter + 1) + str(pos_digit + 1), chr(pos_letter + 1) + str(pos_digit),
                           chr(pos_letter + 1) + str(pos_digit - 1), chr(pos_letter) + str(pos_digit + 1),
                           chr(pos_letter) + str(pos_digit - 1)]
            return remove_list

        # To ensure no removal outside boundaries : bottom
        elif pos_digit == 1:
            remove_list = [to_pos, chr(pos_letter + 1) + str(pos_digit + 1), chr(pos_letter + 1) + str(pos_digit),
                           chr(pos_letter - 1) + str(pos_digit + 1), chr(pos_letter - 1) + str(pos_digit),
                           chr(pos_letter) + str(pos_digit + 1)]
            return remove_list

    def collision_check(self, from_pos, to_pos):
        """
        Checks to see if there are any pieces in desired path. Only applies for pieces that move more than one
        square at a time (bishop, rook, queen) and do not jump (knight)
        """
        from_pos_digit = int(from_pos[1])
        from_pos_letter = ord(from_pos[0])
        to_pos_digit = int(to_pos[1])
        to_pos_letter = ord(to_pos[0])

        # Use the piece code (single letter) for comparisons
        piece_code = self._board[from_pos].split('.')[-1]

        if piece_code == "B":   # Bishop collision check
            # pos change in letter, pos change in number
            if (to_pos_letter - from_pos_letter) > 0 and (to_pos_digit - from_pos_digit) > 0:
                counter = (to_pos_letter - from_pos_letter)

                pos_check = 1

                while counter != 1:
                    if self.check_to_pos(
                            (chr(from_pos_letter + pos_check) + str(from_pos_digit + pos_check))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos_check += 1
                        counter -= 1
                return True
            # neg change in letter, neg change in number
            elif (to_pos_letter - from_pos_letter) < 0 and (to_pos_digit - from_pos_digit) < 0:
                counter = (to_pos_letter - from_pos_letter)
                pos_check = 1

                while counter != -1:
                    if self.check_to_pos(
                            (chr(from_pos_letter - pos_check) + str(from_pos_digit - pos_check))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos_check += 1
                        counter += 1
                return True

            # pos change in letter, neg change in number
            elif (to_pos_letter - from_pos_letter) > 0 > (to_pos_digit - from_pos_digit):
                counter = (to_pos_letter - from_pos_letter)

                pos_check = 1

                while counter != 1:
                    if self.check_to_pos(
                            (chr(from_pos_letter + pos_check) + str(from_pos_digit - pos_check))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos_check += 1
                        counter -= 1
                return True

            # neg change in letter, pos change in num
            elif (to_pos_letter - from_pos_letter) < 0 < (to_pos_digit - from_pos_digit):
                counter = (to_pos_letter - from_pos_letter)

                pos_check = 1

                while counter != -1:
                    if self.check_to_pos(
                            (chr(from_pos_letter - pos_check) + str(from_pos_digit + pos_check))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos_check += 1
                        counter += 1
                return True

        elif piece_code == "R":  # Rook collision check
            # change among letters
            if abs(to_pos_letter - from_pos_letter) > 0 and abs(to_pos_digit - from_pos_digit) == 0:
                # negative change among letters
                if (to_pos_letter - from_pos_letter) < 0:
                    counter = (to_pos_letter - from_pos_letter)
                    pos = 1

                    while counter != -1:
                        if self.check_to_pos(
                                (chr(from_pos_letter - pos) + str(from_pos_digit))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos += 1
                            counter += 1
                    return True
                # positive change among letters
                counter = (to_pos_letter - from_pos_letter)
                pos = 1

                while counter != 1:
                    if self.check_to_pos(
                            (chr(from_pos_letter + pos) + str(from_pos_digit))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos += 1
                        counter -= 1
                return True

            # change among numbers
            elif abs(to_pos_letter - from_pos_letter) == 0 and abs(to_pos_digit - from_pos_digit) > 0:
                # negative change among numbers
                if (to_pos_digit - from_pos_digit) < 0:
                    counter = (to_pos_digit - from_pos_digit)
                    pos = 1

                    while counter != -1:
                        if self.check_to_pos(
                                (chr(from_pos_letter) + str(from_pos_digit - pos))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos += 1
                            counter += 1
                    return True
                # positive change among numbers
                counter = (to_pos_digit - from_pos_digit)
                pos = 1

                while counter != 1:
                    if self.check_to_pos(
                            (chr(from_pos_letter) + str(from_pos_digit + pos))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos += 1
                        counter -= 1
                return True

        elif piece_code == "Q":  # Queen collision check
            # change among letters
            if abs(to_pos_letter - from_pos_letter) > 0 and abs(to_pos_digit - from_pos_digit) == 0:
                # negative change among letters
                if (to_pos_letter - from_pos_letter) < 0:
                    counter = (to_pos_letter - from_pos_letter)
                    pos = 1

                    while counter != -1:
                        if self.check_to_pos(
                                (chr(from_pos_letter - pos) + str(from_pos_digit))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos += 1
                            counter += 1
                    return True
                # positive change among letters
                counter = (to_pos_letter - from_pos_letter)
                pos = 1

                while counter != 1:
                    if self.check_to_pos(
                            (chr(from_pos_letter + pos) + str(from_pos_digit))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos += 1
                        counter -= 1
                return True

            # change among numbers
            elif abs(to_pos_letter - from_pos_letter) == 0 and abs(to_pos_digit - from_pos_digit) > 0:
                # negative change among numbers
                if (to_pos_digit - from_pos_digit) < 0:
                    counter = (to_pos_digit - from_pos_digit)
                    pos = 1

                    while counter != -1:
                        if self.check_to_pos(
                                (chr(from_pos_letter) + str(from_pos_digit - pos))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos += 1
                            counter += 1
                    return True
                # positive change among numbers
                counter = (to_pos_digit - from_pos_digit)
                pos = 1

                while counter != 1:
                    if self.check_to_pos(
                            (chr(from_pos_letter) + str(from_pos_digit + pos))) == "Occupied":
                        raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                    else:
                        pos += 1
                        counter -= 1
                return True

            # change in among numbers and letters
            elif abs(to_pos_letter - from_pos_letter) > 0 and abs(to_pos_digit - from_pos_digit) > 0:
                # pos change in letter, pos change in number
                if (to_pos_letter - from_pos_letter) > 0 and (to_pos_digit - from_pos_digit) > 0:
                    counter = (to_pos_letter - from_pos_letter)

                    pos_check = 1

                    while counter != 1:
                        if self.check_to_pos(
                                (chr(from_pos_letter + pos_check) + str(from_pos_digit + pos_check))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos_check += 1
                            counter -= 1
                    return True
                # neg change in letter, neg change in number
                elif (to_pos_letter - from_pos_letter) < 0 and (to_pos_digit - from_pos_digit) < 0:
                    counter = (to_pos_letter - from_pos_letter)
                    pos_check = 1

                    while counter != -1:
                        if self.check_to_pos(
                                (chr(from_pos_letter - pos_check) + str(from_pos_digit - pos_check))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos_check += 1
                            counter += 1
                    return True

                # pos change in letter, neg change in number
                elif (to_pos_letter - from_pos_letter) > 0 > (to_pos_digit - from_pos_digit):
                    counter = (to_pos_letter - from_pos_letter)

                    pos_check = 1

                    while counter != 1:
                        if self.check_to_pos(
                                (chr(from_pos_letter + pos_check) + str(from_pos_digit - pos_check))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos_check += 1
                            counter -= 1
                    return True

                # neg change in letter, pos change in num
                elif (to_pos_letter - from_pos_letter) < 0 < (to_pos_digit - from_pos_digit):
                    counter = (to_pos_letter - from_pos_letter)

                    pos_check = 1

                    while counter != -1:
                        if self.check_to_pos(
                                (chr(from_pos_letter - pos_check) + str(from_pos_digit + pos_check))) == "Occupied":
                            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is a piece in the way.")
                        else:
                            pos_check += 1
                            counter += 1
                    return True
        else:   # Any other piece (knight, pawn, king) doesn't require collision logic
            return True

    def move_validity(self, from_pos, to_pos, team):
        """
        Overarching method to check all validity requirements. Raises exceptions matching the move that cannot be made
        and why it cannot be made. If a move can be made, the move is processed within this method.
        """
        if self.white_king_status() is False or self.black_king_status() is False:
            raise GameOver("The game has ended, no more moves can be made.")
        elif self.check_from_pos(from_pos) is False:
            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. There is no piece to be moved.")
        elif from_pos == to_pos:
            raise IllegalMove(f"The move {from_pos, to_pos} is illegal. A piece must be moved.")

        if self.piece_move(from_pos, to_pos, team) is True and self.check_to_pos(to_pos) == "Empty" and \
                self.collision_check(from_pos, to_pos) is True:     # Move piece to blank square
            self._board[to_pos] = self._board[from_pos]
            self._board[from_pos] = " _ "

        elif self.piece_move(from_pos, to_pos, team) is True and self.check_to_pos(to_pos) == "Occupied" \
                and self.collision_check(from_pos, to_pos) is True:
            # cannot capture own piece
            if (team == "W" and self._board[to_pos].startswith("W.")) or (team == "B" and self._board[to_pos].startswith("B.")):
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. Cannot capture own piece.")
            # kings are not allowed to capture
            if self._board[from_pos].split('.')[-1] == 'K':
                raise IllegalMove(f"The move {from_pos, to_pos} is illegal. King cannot capture pieces.")

            # Atomic capture: compute explosion area
            pieces_to_remove_list = self.piece_removal(to_pos)
            white_king_present = False
            black_king_present = False

            # First pass: detect if both kings would be destroyed
            for key in pieces_to_remove_list:
                val = self._board.get(key, ' _ ')
                if val == 'W.K':
                    white_king_present = True
                if val == 'B.K':
                    black_king_present = True

            if white_king_present and black_king_present:
                raise IllegalMove(
                    f"The move {from_pos, to_pos} is illegal. Both kings cannot be captured at the same time.")

            # Second pass: remove all pieces in the explosion area (including pawns)
            for key in pieces_to_remove_list:
                if key in self._board:
                    self._board[key] = " _ "

            # Clear both the source and target squares (the capturing piece is destroyed by the explosion)
            self._board[to_pos] = " _ "
            self._board[from_pos] = " _ "


game = ChessVar()
print(game.make_move('d2', 'd4'))  # output True
print(game.make_move('g7', 'g5'))  # output True
print(game.make_move('c1', 'g5'))  # output True
game.print_board()
print(game.get_game_state())  # output UNFINISHED