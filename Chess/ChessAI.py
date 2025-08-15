import random

# --- AI Settings ---
# These were moved from the config.yaml file
AI_VERSION = "v4"
DEPTH = 3  # The number of moves the engine looks ahead
CHECKMATE_SCORE = 1000
STALEMATE_SCORE = 0
POSITIONAL_WEIGHT = 0.1
CASTLING_SCORE = 1
MOVE_REPETITION_PUNISH = 1
# --- End of AI Settings ---


knightScores = [[-50, -40, -30, -30, -30, -30, -40, -50],
                [-40, -20, 0, 0, 0, 0, -20, -40],
                [-30, 0, 10, 15, 15, 10, 0, -30],
                [-30, 5, 15, 20, 20, 15, 5, -30],
                [-30, 0, 15, 20, 20, 15, 0, -30],
                [-30, 5, 10, 15, 15, 10, 5, -30],
                [-40, -20, 0, 5, 5, 0, -20, -40],
                [-50, -40, -30, -30, -30, -30, -40, -50]]

bishopScores = [[-20, -10, -10, -10, -10, -10, -10, -20],
                [-10, 0, 0, 0, 0, 0, 0, -10],
                [-10, 0, 5, 10, 10, 5, 0, -10],
                [-10, 5, 5, 10, 10, 5, 5, -10],
                [-10, 0, 10, 10, 10, 10, 0, -10],
                [-10, 10, 10, 10, 10, 10, 10, -10],
                [-10, 5, 0, 0, 0, 0, 5, -10],
                [-20, -10, -10, -10, -10, -10, -10, -20]]

rookScores = [[0, 0, 0, 0, 0, 0, 0, 0],
              [5, 10, 10, 10, 10, 10, 10, 5],
              [-5, 0, 0, 0, 0, 0, 0, -5],
              [-5, 0, 0, 0, 0, 0, 0, -5],
              [-5, 0, 0, 0, 0, 0, 0, -5],
              [-5, 0, 0, 0, 0, 0, 0, -5],
              [-5, 0, 0, 0, 0, 0, 0, -5],
              [0, 0, 5, 5, 5, 5, 0, 0]]

queenScores = [[-20, -10, -10, -5, -5, -10, -10, -20],
               [-10, 0, 0, 0, 0, 0, 0, -10],
               [-10, 0, 5, 5, 5, 5, 0, -10],
               [-5, 0, 5, 5, 5, 5, 0, -5],
               [0, 0, 5, 5, 5, 5, 0, -5],
               [-10, 5, 5, 5, 5, 5, 0, -10],
               [-10, 0, 5, 0, 0, 0, 0, -10],
               [-20, -10, -10, -5, -5, -10, -10, -20]]

pawnScores = [[0, 0, 0, 0, 0, 0, 0, 0],
              [50, 50, 50, 50, 50, 50, 50, 50],
              [10, 10, 20, 30, 30, 20, 10, 10],
              [5, 5, 10, 25, 25, 10, 5, 5],
              [0, 0, 0, 20, 20, 0, 0, 0],
              [5, -5, -10, 0, 0, -10, -5, 5],
              [5, 10, 10, -20, -20, 10, 10, 5],
              [20, 20, 20, 20, 20, 20, 20, 20]]

kingScores = [[-30, -40, -40, -50, -50, -40, -40, -30],
              [-30, -40, -40, -50, -50, -40, -40, -30],
              [-30, -40, -40, -50, -50, -40, -40, -30],
              [-30, -40, -40, -50, -50, -40, -40, -30],
              [-20, -30, -30, -40, -40, -30, -30, -20],
              [-10, -20, -20, -20, -20, -20, -20, -10],
              [20, 20, 0, 0, 0, 0, 20, 20],
              [20, 30, 10, 0, 0, 10, 30, 20]]

piecePositionScores = {"wN": knightScores, "bN": knightScores[::-1],
                       "wB": bishopScores, "bB": bishopScores[::-1],
                       "wQ": queenScores, "bQ": queenScores[::-1],
                       "wR": rookScores, "bR": rookScores[::-1],
                       "wp": pawnScores, "bp": pawnScores[::-1],
                       "wK": kingScores, "bK": kingScores[::-1]}

pieceValue = {"K": 0, "Q": 9, "R": 5, "B": 3, "N": 3, "p": 1}
pieces = ["bB", "bK", "bN", "bp", "bQ", "bR", "wB", "wK", "wN", "wp", "wQ", "wR"]
nextMove = None
transpositionTableHits = 0


def findBestMove(gs, validMoves, zobristKeys, transpositionTable):
    global nextMove, transpositionTableHits
    transpositionTableHits = 0
    nextMove = None

    if AI_VERSION == "v4":
        findMoveMinMaxAlphaBeta(gs, validMoves, DEPTH, -CHECKMATE_SCORE, CHECKMATE_SCORE, 1 if gs.whiteToMove else -1,
                                zobristKeys, transpositionTable)
    elif AI_VERSION == "v1":
        findRandomMove(validMoves)

    return nextMove


def findMoveMinMaxAlphaBeta(gs, validMoves, depth, alpha, beta, turnMultiplier, zobristKeys, transpositionTable):
    global nextMove, transpositionTableHits

    zobristKey = getPositionZobrist(gs.board, zobristKeys)
    transpositionTableEntry = checkZobristPosition(zobristKey, transpositionTable)

    if transpositionTableEntry is not None and transpositionTableEntry["depth"] >= depth:
        transpositionTableHits += 1
        return transpositionTableEntry["score"]

    if depth == 0:
        return turnMultiplier * scoreBoard(gs)

    maxScore = -CHECKMATE_SCORE
    for move in validMoves:
        gs.makeMove(move)
        nextMoves = gs.getValidMoves()
        score = -findMoveMinMaxAlphaBeta(gs, nextMoves, depth - 1, -beta, -alpha, -turnMultiplier, zobristKeys,
                                         transpositionTable)
        if score > maxScore:
            maxScore = score
            if depth == DEPTH:
                nextMove = move
        gs.undoMove()
        if maxScore > alpha:
            alpha = maxScore
        if alpha >= beta:
            break

    addZobristPosition(zobristKey, transpositionTable, maxScore, alpha, beta, depth)
    return maxScore


def scoreBoard(gs):
    if gs.checkMate:
        if gs.whiteToMove:
            return -CHECKMATE_SCORE
        else:
            return CHECKMATE_SCORE
    elif gs.staleMate:
        return STALEMATE_SCORE

    score = 0
    for row in range(len(gs.board)):
        for col in range(len(gs.board[row])):
            square = gs.board[row][col]
            if square != "--":
                piecePositionScore = 0
                if square in piecePositionScores:
                    piecePositionScore = piecePositionScores[square][row][col]

                if square[0] == 'w':
                    score += pieceValue[square[1]] + piecePositionScore * POSITIONAL_WEIGHT
                elif square[0] == 'b':
                    score -= pieceValue[square[1]] + piecePositionScore * POSITIONAL_WEIGHT

    # Add bonus for castling
    if len(gs.moveLog) > 0:
        lastMove = gs.moveLog[-1]
        if lastMove.isCastleMove:
            if lastMove.pieceMoved[0] == 'w':
                score += CASTLING_SCORE
            else:
                score -= CASTLING_SCORE

    # Add penalty for move repetition
    if len(gs.moveLog) > 3:
        if gs.moveLog[-1] == gs.moveLog[-3]:
            if gs.whiteToMove:
                score += MOVE_REPETITION_PUNISH  # black repeated, good for white
            else:
                score -= MOVE_REPETITION_PUNISH  # white repeated, good for black

    return score


def findRandomMove(validMoves):
    global nextMove
    nextMove = random.choice(validMoves)
    return nextMove


# --- Zobrist Hashing Functions ---
def generate_zobrist_keys():
    zobristKeys = {}
    for row in range(8):
        for col in range(8):
            pieceZobristKeys = {piece: random.getrandbits(64) for piece in pieces}
            zobristKeys[(row, col)] = pieceZobristKeys
    return zobristKeys


def getPositionZobrist(board, zobristKeys):
    key = 0
    for row in range(8):
        for col in range(8):
            piece = board[row][col]
            if piece != "--":
                key ^= zobristKeys[(row, col)][piece]
    return key


def checkZobristPosition(zobristKey, transpositionTable):
    try:
        return transpositionTable[zobristKey]
    except KeyError:
        return None


def addZobristPosition(zobristKey, transpositionTable, score, alpha, beta, depth):
    transpositionTable[zobristKey] = {"depth": depth, "score": score, "alpha": alpha, "beta": beta}