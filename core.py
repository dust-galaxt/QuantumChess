import chess
import sqlite3
from PIL import Image
import sys
import os
import random


class GameManager:
    def __init__(self):
        self.boards = []
        self.boards.append(chess.Board())
        self.get_visual_board()
        self.mate = 0

    def get_save_king_moves(self):
        is_checked = False
        avalible = []
        moves_by_board = []
        for b in self.boards:
            if b.is_check():
                is_checked = True
            temp_moves_to_board = []
            for tm in b.legal_moves:
                move = b.uci(tm)
                avalible.append(move)
                temp_moves_to_board.append(move)
            moves_by_board.append(temp_moves_to_board)

        result = []
        if not is_checked:
            result = avalible
        else:
            result = list(set.intersection(*(map(set, moves_by_board)))) if moves_by_board else []
        print(avalible)

        print(result)
        if len(result) == 0:
            if self.boards[0].turn:
                self.mate = 1
            else:
                self.mate = -1
        return result

    def collapser(self):
        for x in range(8):
            for y in range(8):
                pieces_on_block = []
                for board in self.boards:
                    if board.piece_at(chess.square(x, y)):
                        pieces_on_block.append(board.piece_at(chess.square(x, y)).symbol())
                if len(set(pieces_on_block)) > 1:
                    alive_mark = random.choice(pieces_on_block)
                    deads = []
                    for board in self.boards:
                        if board.piece_at(chess.square(x, y)):
                            if board.piece_at(chess.square(x, y)).symbol() != alive_mark:
                                deads.append(board)
                    for i in deads:
                        self.boards.remove(i)

    def normal_move(self, move):
        doit = False
        for b in self.boards:
            if move in [b.uci(move) for move in b.legal_moves] and move in [m for m in self.get_save_king_moves()]:
                doit = True
        for b in self.boards:
            if b.color_at(chess.parse_square(move[2::])) == b.turn:
                doit = False
        if doit:
            for b in self.boards:
                if move in [b.uci(move) for move in b.legal_moves]:
                    b.push_uci(move)
                else:
                    b.turn = not b.turn
        self.collapser()
        self.get_save_king_moves()

    def quantum_move(self, move, is_sec=False, second_move=""):
        doit = False
        for b in self.boards:
            if move in [b.uci(move) for move in b.legal_moves] and move not in [move.uci() for move in
                                                                                [move for move in b.legal_moves if
                                                                                 b.is_capture(move)]] and move in [m for
                                                                                                                   m in
                                                                                                                   self.get_save_king_moves()]:
                doit = True
        for b in self.boards:

            if b.color_at(chess.parse_square(move[2::])) == b.turn or b.is_check():
                doit = False
        if doit:
            tb = []
            for b in self.boards:
                tb.append(b.copy())
                if move in [b.uci(move) for move in b.legal_moves] and move not in [move.uci() for move in
                                                                                    [move for move in b.legal_moves if
                                                                                     b.is_capture(move)]] and move in [m
                                                                                                                       for
                                                                                                                       m
                                                                                                                       in
                                                                                                                       self.get_save_king_moves()]:
                    b.push_uci(move)
                    if is_sec:
                        b.turn = not b.turn
                        if second_move in [b.uci(move) for move in b.legal_moves] and second_move not in [b.uci(move)
                                                                                                          for move in
                                                                                                          [move for move
                                                                                                           in
                                                                                                           b.legal_moves
                                                                                                           if
                                                                                                           b.is_capture(
                                                                                                               move)]] and move[
                            2::] == second_move[0:2] and second_move in [move for move in self.get_save_king_moves()]:
                            b.push_uci(second_move)
                        else:
                            b.turn = not b.turn
                else:
                    b.turn = not b.turn

            for i in tb:
                y = i
                y.turn = not y.turn
                self.boards.append(y)
        self.collapser()
        self.get_save_king_moves()

    def get_visual_board(self):
        result = [[["", 0, 0] for _ in range(8)] for _ in range(8)]
        for board in self.boards:
            for x in range(8):
                for y in range(8):
                    piece = board.piece_at(chess.square(x, y))
                    result[x][y][2] = result[x][y][2] + 1
                    if piece:
                        result[x][y][0] = piece.symbol()
                        result[x][y][1] = result[x][y][1] + 1

        print("\n" * 10)
        for i in self.boards:
            print(i)
            print()
        return result


def draw_board(board):
    pim = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
    for x in range(8):
        for y in range(8):
            piece = board[x][y][0]
            pieces_list = {"p": ("Pictures/ChessPieces/wP.png", 22),
                           "k": ("Pictures/ChessPieces/wK.png", 12),
                           "b": ("Pictures/ChessPieces/wB.png", 27),
                           "q": ("Pictures/ChessPieces/wQ.png", 9),
                           "n": ("Pictures/ChessPieces/wN.png", 13),
                           "r": ("Pictures/ChessPieces/wR.png", 19)}

            if piece.lower() != "":
                if piece == piece.lower():
                    pim.paste(
                        convert_color(Image.open(pieces_list[piece.lower()][0]), board[x][y][1] / board[x][y][2],
                                      "blue", pieces_list[piece.lower()][1]),
                        (90 * x, 720 - 90 - 90 * y))
                else:
                    pim.paste(
                        convert_color(Image.open(pieces_list[piece.lower()][0]), board[x][y][1] / board[x][y][2], "red",
                                      pieces_list[piece.lower()][1]),
                        (90 * x, 720 - 90 - 90 * y))

                pim = Image.alpha_composite(Image.open("Pictures/ChessPieces/720.png").convert("RGBA"),
                                            pim.convert("RGBA"))
    return pim


def convert_color(im, val, color, first_pix):
    nim = im
    pix = nim.load()

    box = (first_pix, 0, int(val * (90 - 2 * first_pix)) + first_pix, 90)  # x1, y1, x2, y2

    target_color = (255, 255, 255, 255)
    if color == "red":
        new_color = (176, 0, 0)
        soft_color = (255, 116, 108)
    else:
        new_color = (0, 149, 182)
        soft_color = (173, 216, 230)

    for x in range(0, box[2]):
        for y in range(box[1], box[3]):
            if pix[x, y] == target_color:
                pix[x, y] = new_color
    for x in range(box[2], 90):
        for y in range(0, 90):
            if pix[x, y] == target_color:
                pix[x, y] = soft_color

    return nim
