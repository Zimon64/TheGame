import itertools

from settings import FIRST_HAND_POS_X, HAND_UPPER_PLAYER_POS_Y, CARD_WIDTH

class BOT:
    def __init__(self, game):
        self.game = game
        self.matrix = []
        self.opt_moves_calc = False
        self.planed_moves = []

    def simple_move(self):
        pc_cards = self.game.player_2_hand_cards

        if not self.opt_moves_calc:
            self.planed_moves = self.automated_smartest_move_light(pc_cards, self.game.piles.get_all_piles())
            self.opt_moves_calc = True

        if self.planed_moves:
            next_move = self.planed_moves.pop(0)
            card = next_move['card_obj']
            pile_group = next_move['pile_obj']

            top_card = pile_group.sprites()[-1] if len(pile_group.sprites()) > 0 else list(pile_group)[0]

            self.execute_move(card, top_card, pile_group)
            print(f"current laid card: {card.value}")
            return True

        return False

    def automated_smartest_move_light(self, pc_cards, pile_sets):
        final_two_moves = []
        used_card_indices = set()
        cards_list = list(pc_cards)

        delta_ten_in_pc_hand = self.find_delta_ten_pc(pc_cards)

        current_pile_values = [p.sprites()[-1].value for p in pile_sets]

        for move_num in range(2):
            best_move = None
            best_score = float('inf')

            for row, card in enumerate(cards_list):
                if row in used_card_indices:
                    continue

                for col, pile in enumerate(pile_sets):
                    top_val = current_pile_values[col]
                    pos_val = card.value - top_val
                    abs_val = abs(pos_val)

                    is_special = False
                    is_valid = False

                    # pile 0 & 1: 100er (downwards)
                    if col in (0, 1):
                        if pos_val == 10:
                            is_special = True
                        elif pos_val < 0:
                            is_valid = True

                    # pile 2 & 3: 1er (upwards)
                    elif col in (2, 3):
                        if pos_val == -10:
                            is_special = True
                        elif pos_val > 0:
                            is_valid = True

                    if is_special or is_valid:
                        score = -1000 if is_special else abs_val

                        if score < best_score:
                            best_score = score
                            best_move = {
                                'abs_dist': abs_val,
                                'card_idx': row,
                                'pile_idx': col,
                                'card_obj': card,
                                'pile_obj': pile
                            }

            if best_move:
                final_two_moves.append(best_move)
                used_card_indices.add(best_move['card_idx'])
                current_pile_values[best_move['pile_idx']] = best_move['card_obj'].value
            else:
                break

        if delta_ten_in_pc_hand:
            for delta_ten in delta_ten_in_pc_hand:
                print(delta_ten)
                if delta_ten in final_two_moves:
                    final_two_moves = delta_ten
                    print('\n\n\nused delta 10!!!\n\n\n')

        # print(f"Found moves for PC: {len(final_two_moves)}")
        # for m in final_two_moves:
        #     print(m)
        #     print(f"-> Card Index {m['card_idx']} on pile {m['pile_idx']} (distance: {m['abs_dist']}) \ncard value: {m['card_obj'].value}")

        return final_two_moves

    def find_delta_ten_pc(self, pc_cards):
        delta_ten_pc = []
        cards_list = list(pc_cards)
        print([card.value for card in pc_cards])

        for i, card_1 in enumerate(cards_list):
            for j, card_2 in enumerate(cards_list):
                if i == j:
                    continue
                delta = card_1.value - card_2.value
                if abs(delta) == 10:
                    delta_ten_pc.append((card_1, card_2))

        return delta_ten_pc if delta_ten_pc else False

    def execute_move(self, card_to_play, target_pile_card, target_group):
        self.game.selected_card = card_to_play
        self.game.piles.move_card_to_pile(target_pile_card, target_group)

    def move_remaining_cards(self, cards_to_sort, y_pos=HAND_UPPER_PLAYER_POS_Y):
        x_pos = FIRST_HAND_POS_X
        for card in cards_to_sort:
            card.x = x_pos
            card.move_to(x_pos, y_pos)
            x_pos += CARD_WIDTH