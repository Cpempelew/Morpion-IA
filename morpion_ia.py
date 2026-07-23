import time
import math

# ==============================================================
# CONSTANTES
# ==============================================================
X, O, EMPTY = 1, -1, 0
TIE = 2

MACRO_LINES = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6],
]

MACRO_WEIGHTS = [
    3, 2, 3,
    2, 4, 2,
    3, 2, 3,
]

CELL_WEIGHTS = [
    3, 2, 3,
    2, 4, 2,
    3, 2, 3,
]


# ==============================================================
# CLASSE DU JEU
# ==============================================================
class UltimateTicTacToe:
    def __init__(self):
        self.board = [[EMPTY for _ in range(9)] for _ in range(9)]
        self.macro_board = [EMPTY for _ in range(9)]
        self.next_macro = -1

    def print_board(self):
        print("\n    1 2 3   4 5 6   7 8 9 (Colonnes)")
        print("  +-------+-------+-------+")
        for r in range(9):
            row_str = f"{r + 1} | "
            for c in range(9):
                val = self.board[r][c]
                symbol = "X" if val == X else "O" if val == O else "."
                row_str += symbol + " "
                if c % 3 == 2:
                    row_str += "| "
            print(row_str)
            if r % 3 == 2:
                print("  +-------+-------+-------+")
        print("(Lignes)\n")

    def get_macro_index(self, r, c):
        return (r // 3) * 3 + (c // 3)

    def get_possible_moves(self):
        moves = []

        if self.next_macro != -1 and self.macro_board[self.next_macro] == EMPTY:
            mr = (self.next_macro // 3) * 3
            mc = (self.next_macro % 3) * 3
            for r in range(mr, mr + 3):
                for c in range(mc, mc + 3):
                    if self.board[r][c] == EMPTY:
                        moves.append((r, c))
        else:
            for r in range(9):
                for c in range(9):
                    macro_idx = self.get_macro_index(r, c)
                    if self.board[r][c] == EMPTY and self.macro_board[macro_idx] == EMPTY:
                        moves.append((r, c))

        return moves

    def check_small_win(self, mr, mc, player):
        for i in range(3):
            if all(self.board[mr + i][mc + j] == player for j in range(3)):
                return True
            if all(self.board[mr + j][mc + i] == player for j in range(3)):
                return True

        if all(self.board[mr + i][mc + i] == player for i in range(3)):
            return True
        if all(self.board[mr + i][mc + 2 - i] == player for i in range(3)):
            return True

        return False

    def is_small_full(self, mr, mc):
        return all(
            self.board[mr + r][mc + c] != EMPTY
            for r in range(3)
            for c in range(3)
        )

    def make_move(self, r, c, player):
        self.board[r][c] = player
        macro_idx = self.get_macro_index(r, c)
        mr = (macro_idx // 3) * 3
        mc = (macro_idx % 3) * 3

        prev_macro_val = self.macro_board[macro_idx]
        prev_next_macro = self.next_macro

        if self.check_small_win(mr, mc, player):
            self.macro_board[macro_idx] = player
        elif self.is_small_full(mr, mc):
            self.macro_board[macro_idx] = TIE

        next_m = (r % 3) * 3 + (c % 3)
        self.next_macro = -1 if self.macro_board[next_m] != EMPTY else next_m

        return macro_idx, prev_macro_val, prev_next_macro

    def undo_move(self, r, c, undo_info):
        macro_idx, prev_macro_val, prev_next_macro = undo_info
        self.board[r][c] = EMPTY
        self.macro_board[macro_idx] = prev_macro_val
        self.next_macro = prev_next_macro

    def check_global_win(self):
        for line in MACRO_LINES:
            vals = [self.macro_board[i] for i in line]
            if vals[0] == vals[1] == vals[2] and vals[0] in (X, O):
                return vals[0]
        return None

    def count_line_threats(self, lines_values, player, count):
        threats = 0
        for line in lines_values:
            p = sum(1 for v in line if v == player)
            o = sum(1 for v in line if v == -player)
            if p == count and o == 0:
                threats += 1
        return threats

    def get_small_lines(self, macro_idx):
        mr = (macro_idx // 3) * 3
        mc = (macro_idx % 3) * 3
        lines = []

        for i in range(3):
            lines.append([self.board[mr + i][mc + j] for j in range(3)])
            lines.append([self.board[mr + j][mc + i] for j in range(3)])

        lines.append([self.board[mr + i][mc + i] for i in range(3)])
        lines.append([self.board[mr + i][mc + 2 - i] for i in range(3)])

        return lines

    def analyze_small_board(self, macro_idx, player):
        if self.macro_board[macro_idx] != EMPTY:
            return 0, 0

        lines = self.get_small_lines(macro_idx)
        return (
            self.count_line_threats(lines, player, 2),
            self.count_line_threats(lines, -player, 2),
        )

    def get_critical_macros(self, player):
        critical = set()

        for line in MACRO_LINES:
            vals = [self.macro_board[i] for i in line]
            p = sum(1 for v in vals if v == player)
            o = sum(1 for v in vals if v == -player)
            t = sum(1 for v in vals if v == TIE)

            if p == 2 and o == 0 and t == 0:
                for i in line:
                    if self.macro_board[i] == EMPTY:
                        critical.add(i)

        return critical

    def evaluate(self, player):
        winner = self.check_global_win()
        if winner == player:
            return 1_000_000
        if winner == -player:
            return -1_000_000

        score = 0

        for i, state in enumerate(self.macro_board):
            if state == player:
                score += MACRO_WEIGHTS[i] * 500
            elif state == -player:
                score -= MACRO_WEIGHTS[i] * 500

        macro_line_values = [
            [self.macro_board[i] for i in line]
            for line in MACRO_LINES
        ]

        score += self.count_line_threats(macro_line_values, player, 2) * 1200
        score -= self.count_line_threats(macro_line_values, -player, 2) * 1200
        score += self.count_line_threats(macro_line_values, player, 1) * 150
        score -= self.count_line_threats(macro_line_values, -player, 1) * 150

        my_critical = self.get_critical_macros(player)
        opp_critical = self.get_critical_macros(-player)

        for macro_idx in range(9):
            if self.macro_board[macro_idx] != EMPTY:
                continue

            small_lines = self.get_small_lines(macro_idx)
            weight = MACRO_WEIGHTS[macro_idx]

            my_threats_2 = self.count_line_threats(small_lines, player, 2)
            opp_threats_2 = self.count_line_threats(small_lines, -player, 2)
            my_threats_1 = self.count_line_threats(small_lines, player, 1)
            opp_threats_1 = self.count_line_threats(small_lines, -player, 1)

            score += my_threats_2 * 30 * weight
            score -= opp_threats_2 * 30 * weight
            score += my_threats_1 * 5 * weight
            score -= opp_threats_1 * 5 * weight

            if macro_idx in my_critical:
                score += my_threats_2 * 200
                score += my_threats_1 * 40
            if macro_idx in opp_critical:
                score -= opp_threats_2 * 200
                score -= opp_threats_1 * 40

            mr = (macro_idx // 3) * 3
            mc = (macro_idx % 3) * 3
            for lr in range(3):
                for lc in range(3):
                    cell = self.board[mr + lr][mc + lc]
                    if cell == player:
                        score += CELL_WEIGHTS[lr * 3 + lc] * weight
                    elif cell == -player:
                        score -= CELL_WEIGHTS[lr * 3 + lc] * weight

        if self.next_macro == -1:
            score += 80
        else:
            nm = self.next_macro
            if self.macro_board[nm] != EMPTY:
                score += 200
            else:
                my_t, opp_t = self.analyze_small_board(nm, player)

                opp_danger = opp_t * MACRO_WEIGHTS[nm] * 120
                if nm in opp_critical:
                    opp_danger *= 3

                my_advantage = my_t * MACRO_WEIGHTS[nm] * 80
                if nm in my_critical:
                    my_advantage *= 2

                score += my_advantage - opp_danger
                score -= MACRO_WEIGHTS[nm] * 30

        return score


# ==============================================================
# CLASSE IA
# ==============================================================
class AIPlayer:
    MAX_TIME = 5.5

    def __init__(self, player_symbol):
        self.player = player_symbol
        self.current_time_limit = 3.5
        self.total_time = 0.0
        self.nb_coups = 0

    def compute_base_time(self, game):
        filled = sum(
            1
            for r in range(9)
            for c in range(9)
            if game.board[r][c] != EMPTY
        )
        nb_moves = len(game.get_possible_moves())

        if nb_moves <= 4:
            return 1.0
        if nb_moves <= 8:
            return 1.5

        if filled <= 15:
            return 3.0
        if filled <= 35:
            return 2.5
        if filled <= 55:
            return 2.0
        return 1.5

    def get_immediate_win(self, game, player):
        for r, c in game.get_possible_moves():
            undo = game.make_move(r, c, player)
            win = game.check_global_win()
            game.undo_move(r, c, undo)
            if win == player:
                return r, c
        return None

    def get_immediate_block(self, game, player):
        for r, c in game.get_possible_moves():
            undo = game.make_move(r, c, -player)
            win = game.check_global_win()
            game.undo_move(r, c, undo)
            if win == -player:
                return r, c
        return None

    def order_moves(self, game, moves, maximizing):
        current_player = self.player if maximizing else -self.player
        scored = []

        for r, c in moves:
            undo = game.make_move(r, c, current_player)
            score = game.evaluate(self.player)
            game.undo_move(r, c, undo)
            scored.append((score, r, c))

        scored.sort(reverse=maximizing)
        return [(r, c) for score, r, c in scored]

    def minimax(self, game, depth, alpha, beta, maximizing, start_time):
        if time.time() - start_time > self.current_time_limit:
            raise TimeoutError

        winner = game.check_global_win()
        moves = game.get_possible_moves()

        if winner is not None or depth == 0 or not moves:
            return game.evaluate(self.player)

        ordered_moves = self.order_moves(game, moves, maximizing)
        current_player = self.player if maximizing else -self.player

        if maximizing:
            max_eval = -math.inf
            for r, c in ordered_moves:
                undo = game.make_move(r, c, current_player)
                try:
                    val = self.minimax(game, depth - 1, alpha, beta, False, start_time)
                finally:
                    game.undo_move(r, c, undo)

                max_eval = max(max_eval, val)
                alpha = max(alpha, val)
                if beta <= alpha:
                    break
            return max_eval

        min_eval = math.inf
        for r, c in ordered_moves:
            undo = game.make_move(r, c, current_player)
            try:
                val = self.minimax(game, depth - 1, alpha, beta, True, start_time)
            finally:
                game.undo_move(r, c, undo)

            min_eval = min(min_eval, val)
            beta = min(beta, val)
            if beta <= alpha:
                break
        return min_eval

    def get_best_move(self, game):
        base_time = self.compute_base_time(game)
        self.current_time_limit = base_time
        start_time = time.time()
        moves = game.get_possible_moves()

        if not moves:
            return None

        win = self.get_immediate_win(game, self.player)
        if win:
            return self._finish_move(start_time, win, "victoire immédiate")

        block = self.get_immediate_block(game, self.player)
        if block:
            return self._finish_move(start_time, block, "blocage d'urgence")

        best_move = moves[0]
        best_val = -math.inf
        prev_val = -math.inf
        depth = 1
        completed_depth = 0

        try:
            while True:
                current_best = None
                current_val = -math.inf
                ordered = self.order_moves(game, moves, True)

                for r, c in ordered:
                    undo = game.make_move(r, c, self.player)
                    try:
                        val = self.minimax(
                            game,
                            depth - 1,
                            -math.inf,
                            math.inf,
                            False,
                            start_time,
                        )
                    finally:
                        game.undo_move(r, c, undo)

                    if val > current_val:
                        current_val = val
                        current_best = (r, c)

                if current_best is not None:
                    improved = current_val > prev_val
                    prev_val = current_val
                    best_val = current_val
                    best_move = current_best
                    completed_depth = depth
                else:
                    improved = False

                if best_val >= 900_000:
                    break

                elapsed = time.time() - start_time
                if elapsed >= base_time:
                    if improved and elapsed < self.MAX_TIME:
                        self.current_time_limit = self.MAX_TIME
                    else:
                        break

                depth += 1

        except TimeoutError:
            pass

        elapsed = time.time() - start_time
        self.total_time += elapsed
        self.nb_coups += 1
        print(
            f"  IA -> profondeur {completed_depth} | temps : {elapsed:.2f}s "
            f"(base : {base_time:.1f}s, max : {self.MAX_TIME}s) | "
            f"total : {self.total_time:.1f}s"
        )

        return best_move

    def _finish_move(self, start_time, move, label):
        elapsed = time.time() - start_time
        self.total_time += elapsed
        self.nb_coups += 1
        print(
            f"  IA -> {label} ! temps : {elapsed:.2f}s "
            f"(total : {self.total_time:.1f}s)"
        )
        return move


# Compatibilite avec le nom utilise dans le code original.
AI_Player = AIPlayer


# ==============================================================
# HELPERS
# ==============================================================
def afficher_zone_active(game):
    if game.next_macro == -1:
        print("  >> Zone : LIBRE - toute case vide est jouable")
    else:
        idx = game.next_macro
        col_start = (idx % 3) * 3 + 1
        col_end = col_start + 2
        lig_start = (idx // 3) * 3 + 1
        lig_end = lig_start + 2
        print(
            f"  >> Zone : Morpion [{idx + 1}] - "
            f"Colonnes {col_start} a {col_end} / "
            f"Lignes {lig_start} a {lig_end}"
        )


def afficher_score_manche(manche, score_x, score_o, local_player, nom_local, nom_opp):
    sym_local = "X" if local_player == X else "O"
    sym_opp = "O" if local_player == X else "X"
    sl = score_x if local_player == X else score_o
    so = score_o if local_player == X else score_x

    print(f"\n  => Scores apres manche {manche} :")
    print(f"     {nom_local} ({sym_local}) : {sl} pts")
    print(f"     {nom_opp} ({sym_opp}) : {so} pts")


# ==============================================================
# HUMAIN VS IA
# ==============================================================
def play_game():
    game = UltimateTicTacToe()
    print("--- ULTIMATE TIC TAC TOE ---")

    while True:
        choice = input("Qui commence ? (1: Joueur Humain, 2: IA) : ").strip()
        if choice in ("1", "2"):
            break
        print("Tapez 1 ou 2.")

    human_player = X if choice == "1" else O
    ia_player = AIPlayer(O if choice == "1" else X)
    current_turn = X

    while True:
        game.print_board()
        afficher_zone_active(game)
        winner = game.check_global_win()
        moves = game.get_possible_moves()

        if winner is not None:
            print("Les X remportent la partie !" if winner == X else "Les O remportent la partie !")
            break

        if not moves:
            print("Grille pleine ! Comptage des points...")
            human_points = game.macro_board.count(human_player)
            ia_points = game.macro_board.count(ia_player.player)
            if human_points > ia_points:
                print("Le joueur gagne aux points !")
            elif ia_points > human_points:
                print("L'IA gagne aux points !")
            else:
                print("Egalite parfaite !")
            break

        print(f"C'est au tour des {'X' if current_turn == X else 'O'} de jouer.")

        if current_turn == human_player:
            while True:
                try:
                    coords = input("Entrez votre coup (Colonne Ligne) ex: 5 4 : ").split()
                    if len(coords) != 2:
                        raise ValueError

                    c = int(coords[0]) - 1
                    r = int(coords[1]) - 1

                    if (r, c) in moves:
                        game.make_move(r, c, current_turn)
                        print(f"-> Humain a joue en Colonne {c + 1}, Ligne {r + 1}")
                        break

                    print("Coup invalide ou case hors de la zone autorisee. Reessayez.")
                except ValueError:
                    print("Format incorrect. Entrez deux chiffres separes par un espace.")
        else:
            print("L'IA reflechit...")
            move = ia_player.get_best_move(game)
            if move is None:
                print("Aucun coup possible.")
                break
            r, c = move
            game.make_move(r, c, current_turn)
            print(f"-> IA a joue en Colonne {c + 1}, Ligne {r + 1}")

        current_turn = -current_turn


# ==============================================================
# BAREME OFFICIEL
# ==============================================================
def attribuer_points(winner, macro_board, score_x, score_o):
    if winner == X:
        print("\n-> IA X remporte la manche !")
        score_x += 4
    elif winner == O:
        print("\n-> IA O remporte la manche !")
        score_o += 3
        score_x += 1
    else:
        x_macros = macro_board.count(X)
        o_macros = macro_board.count(O)
        if x_macros > o_macros:
            print(f"\n-> Nul aux points : X gagne ({x_macros} vs {o_macros} morpions)")
            score_x += 1
        elif o_macros > x_macros:
            print(f"\n-> Nul aux points : O gagne ({o_macros} vs {x_macros} morpions)")
        else:
            print(f"\n-> Egalite parfaite ({x_macros} morpions chacun)")
            score_x += 1

    return score_x, score_o


# ==============================================================
# BATTLE EXTERNE - IA VS IA SUR MACHINES DIFFERENTES
# ==============================================================
def saisir_coup_adverse(game, nom_opp):
    moves = game.get_possible_moves()
    nb_erreurs = 0

    while True:
        if game.next_macro != -1:
            afficher_zone_active(game)

        try:
            raw = input(f"  Coup de {nom_opp} (Colonne Ligne) ex: 5 4 : ").strip().split()
            if len(raw) != 2:
                raise ValueError

            c = int(raw[0]) - 1
            r = int(raw[1]) - 1

            if (r, c) not in moves:
                nb_erreurs += 1
                print(
                    f"  /!\\ COUP INVALIDE - Colonne {c + 1}, "
                    f"Ligne {r + 1} n'est pas jouable !"
                )
                if nb_erreurs >= 2:
                    liste = [f"Col {cc + 1} Lig {rr + 1}" for rr, cc in moves]
                    print(f"  Coups valides : {' | '.join(liste)}")
                print("  Verifiez la grille et reessayez.")
                continue

            return r, c

        except ValueError:
            print("  Format incorrect. Tapez deux nombres separes d'un espace : ex. 5 4")


def jouer_manche_externe(manche, local_player, score_x, score_o, nom_local, nom_opp, starter):
    game = UltimateTicTacToe()
    ia = AIPlayer(local_player)
    current = starter

    sym_local = "X" if local_player == X else "O"
    sym_opp = "O" if local_player == X else "X"

    print(f"\n{'=' * 50}")
    print(f"  MANCHE {manche}/2")
    nom_starter = nom_local if current == local_player else nom_opp
    print(f"  {nom_starter} ({'X' if current == X else 'O'}) commence")
    print(f"  {nom_local} = {sym_local}  |  {nom_opp} = {sym_opp}")
    print(f"{'=' * 50}")

    while True:
        game.print_board()

        winner = game.check_global_win()
        moves = game.get_possible_moves()

        if winner is not None or not moves:
            score_x, score_o = attribuer_points(winner, game.macro_board, score_x, score_o)
            afficher_score_manche(manche, score_x, score_o, local_player, nom_local, nom_opp)
            print(f"     Temps IA : {ia.total_time:.1f}s ({ia.nb_coups} coups)")
            break

        if current == local_player:
            if game.next_macro != -1:
                afficher_zone_active(game)

            move = ia.get_best_move(game)
            if move is None:
                break
            r, c = move
            game.make_move(r, c, current)
            print(f"  VOTRE COUP : Colonne {c + 1}, Ligne {r + 1}")
        else:
            r, c = saisir_coup_adverse(game, nom_opp)
            game.make_move(r, c, current)

        current = -current

    return score_x, score_o, ia.total_time, ia.nb_coups


def play_battle_externe():
    print("\n=== BATTLE EXTERNE - IA vs IA (machines differentes) ===")
    print("Votre IA affronte l'IA adverse. Vous retranscrirez")
    print("les coups adverses manuellement.\n")

    nom_local = input("Nom de votre equipe : ").strip() or "Mon IA"
    nom_opp = input("Nom de l'equipe adverse : ").strip() or "IA Adverse"

    while True:
        sym = input("Votre equipe joue les X ou les O ? (X/O) : ").strip().upper()
        if sym in ("X", "O"):
            break
        print("Tapez X ou O.")

    local_player = X if sym == "X" else O
    sym_opp = "O" if sym == "X" else "X"

    print(f"\n  {nom_local} joue les {sym}.")
    print(f"  {nom_opp} joue les {sym_opp}.")

    while True:
        rep = input("  Qui commence la manche 1 ? (X/O) : ").strip().upper()
        if rep in ("X", "O"):
            break
        print("Tapez X ou O.")

    starter_m1 = X if rep == "X" else O
    starter_m2 = -starter_m1

    score_x, score_o = 0, 0
    total_time_ia = 0.0
    total_coups_ia = 0

    score_x, score_o, t1, c1 = jouer_manche_externe(
        1,
        local_player,
        score_x,
        score_o,
        nom_local,
        nom_opp,
        starter_m1,
    )
    total_time_ia += t1
    total_coups_ia += c1

    score_x, score_o, t2, c2 = jouer_manche_externe(
        2,
        local_player,
        score_x,
        score_o,
        nom_local,
        nom_opp,
        starter_m2,
    )
    total_time_ia += t2
    total_coups_ia += c2

    sl = score_x if local_player == X else score_o
    so = score_o if local_player == X else score_x

    print("\n" + "=" * 50)
    print("         RESULTAT FINAL DU BATTLE")
    print("=" * 50)
    print(f"  {nom_local} ({sym}) : {sl} points")
    print(f"  {nom_opp} ({sym_opp}) : {so} points")
    print("-" * 50)

    if sl > so:
        print(f"  => {nom_local} remporte le Battle !")
    elif so > sl:
        print(f"  => {nom_opp} remporte le Battle !")
    else:
        print("  => Egalite dans le Battle !")

    print("-" * 50)
    avg = total_time_ia / total_coups_ia if total_coups_ia > 0 else 0
    print(
        f"  Temps total IA : {total_time_ia:.1f}s "
        f"({total_coups_ia} coups, moy : {avg:.2f}s/coup)"
    )
    print("=" * 50)


# ==============================================================
# MENU PRINCIPAL
# ==============================================================
def menu():
    while True:
        print("\n=== ULTIMATE TIC TAC TOE ===")
        print("1 - Battle externe (contre IA adverse sur autre machine)")
        print("2 - Jouer contre l'IA")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            play_battle_externe()
            break
        if choix == "2":
            play_game()
            break

        print("Tapez 1 ou 2.")


if __name__ == "__main__":
    menu()
