# Grades R-3 maths pictures drawn one by one: the scenes m01 cannot read
# from their slug, and the ones whose read drawing is too busy to pass the
# fit and size checks. Only slugs a pack uses are drawn.
from sk import *
from mkit import *
import content
import lib
from g_shapes import clock_pic, shp
from t04 import sent
from t05 import nline, track
from t06 import pat
from m01 import base_ten, cards, card_of, many, frac, kid, dicef, tutor_with, fill_jar, obj

USED = content.SLUGS


def a(slug, *parts):
    # a drawing made earlier by hand (m10*, the base sets) wins; only a
    # read-from-slug drawing (m01) is replaced
    if slug in USED and (slug not in lib.ALL or slug in lib.READ):
        art(slug, *parts)
        lib.READ.discard(slug)


def dot_groups(groups, col, r=9):
    o = S(100, 186, 90)
    gw = 184 / len(groups)
    for gi, k in enumerate(groups):
        x0 = 8 + gi * gw
        o += R(round(x0 + 3, 1), 40, round(gw - 6, 1), 120, WHITE, rx=12, sw=4)
        cols_ = 2 if k > 2 else 1
        for i in range(k):
            rw, c_ = divmod(i, cols_)
            o += C(round(x0 + gw / 2 + (c_ - (cols_ - 1) / 2) * r * 2.4, 1), round(100 + (rw - (-(-k // cols_) - 1) / 2) * r * 2.4, 1), r, col, 3)
    return o


def bar_graph(vals, icon, col=BLUE):
    m = max(vals) + 1
    o = S(100, 186, 90) + P('M30 20 V164 H186', None, 5)
    w = 150 / len(vals)
    for i, v in enumerate(vals):
        hh = 140 * v / m
        o += R(round(38 + i * w, 1), round(164 - hh, 1), round(w * .7, 1), round(hh, 1), col, rx=3, sw=4)
    o += P(''.join(f'M24 {164 - 140 * j / m:.0f} h6 ' for j in range(1, m)), None, 3)
    return o + thing(icon, 16, 180, .1)


def one_bar(n, icon, col=BLUE, top=8):
    """A single bar in a graph, n high, with the thing it counts below."""
    o = S(100, 186, 90) + P('M40 14 V164 H180', None, 5)
    step = 144 / top
    o += R(78, round(164 - step * n, 1), 50, round(step * n, 1), col, rx=3, sw=4)
    o += texts([(str(j), 26, round(164 - step * j + 5, 1)) for j in range(2, top + 1, 2)], 12)
    return o + thing(icon, 103, 182, .12)


for n in (4, 6, 8):
    a(f'bar_dogs_{n}', one_bar(n, 'dog', BLUE))
for n in (2, 3, 5):
    a(f'bar_mango_{n}', one_bar(n, 'mango', ORANGE, top=6))
a('array_3_by_6', S(100, 170, 90), *[C(26 + c * 30, 62 + r * 36, 11, RED, 3) for r in range(3) for c in range(6)])
a('chairs_4_rows_of_5', S(100, 186, 90), *[R(18 + c * 35, 26 + r * 40, 24, 16, BROWN, rx=3, sw=3) + P(f'M{20 + c * 35} {42 + r * 40} v12 M{40 + c * 35} {42 + r * 40} v12 M{18 + c * 35} {26 + r * 40} v-10', None, 3) for r in range(4) for c in range(5)])
a('bags_unequal_1_3', S(100, 186, 90), thing('bag', 56, 110, .5), thing('bag', 144, 110, .5), C(56, 116, 9, RED, 3), *[C(132 + i * 12, 116, 7, RED, 3) for i in range(3)])
a('groups_unequal_5_4_3', dot_groups([5, 4, 3], RED))
a('beans_thirty_two', S(100, 186, 90), *[E(round(30 + (i % 8) * 20, 1), round(46 + (i // 8) * 34, 1), 8, 5, BROWN, 2.5) for i in range(32)])
a('beans_twelve_tens_three', base_ten(1, 2, 3))
a('bottle_tops_twelve_tens', base_ten(1, 2, 0))
a('marbles_thirteen_ten', base_ten(0, 1, 3))
a('drawing_eight_tens_seven_ones', base_ten(0, 8, 7))
a('tens_rods_30_40', S(100, 186, 90), *[R(14 + i * 18, 40, 12, 120, BLUE, sw=3) for i in range(3)], text('+', 88, 110, 26), *[R(118 + i * 18, 40, 12, 120, BLUE, sw=3) for i in range(4)])
a('tens_rods_60_minus_20', base_ten(0, 6, 0), *[P(f'M{100 - 6 * 1.4 * 14 / 2 + i * 1.4 * 14 + 4:.0f} 40 l14 140', None, 5, f'stroke="{RED}"') for i in range(4, 6)])
a('tens_ones_34_25', cards(['34', '25']))
a('tens_ones_48_35', cards(['48', '35']))
a('tens_ones_break_23_14', S(100, 186, 90), card_of('23 + 14'), texts([('20 + 3', 54, 176), ('10 + 4', 146, 176)], 18))
a('break_down_123_250', S(100, 186, 90), card_of('123 + 250'), texts([('100 + 20 + 3', 100, 166)], 16))
a('bundle_ten_four_sticks', S(100, 186, 90), sticks_pic(1, 4))
a('sticks_eighteen_tens', base_ten(1, 8, 0))
a('sticks_twenty_tens', base_ten(2, 0, 0))
a('place_value_cards_60_7', cards(['60', '7']))
a('hundred_chart_tens', S(100, 186, 90), R(10, 20, 180, 150, WHITE, rx=6), texts([(str(10 * (i + 1)), 28 + (i % 5) * 36, 60 + (i // 5) * 70) for i in range(10)], 11))
a('number_chart_101_180', S(100, 186, 90), R(10, 20, 180, 150, WHITE, rx=6), texts([(str(101 + 10 * i), 46 + (i % 4) * 36 * 1.0, 50 + (i // 4) * 50) for i in range(8)], 14), P('M10 160 H190', None, 3, 'opacity=".3"'))
a('number_chart_to_200', S(100, 186, 90), R(10, 20, 180, 150, WHITE, rx=6), texts([(str(20 * (i + 1)), 28 + (i % 5) * 36, 70 + (i // 5) * 60) for i in range(10)], 11))
a('number_line_340_350', nline([340, '', '', '', '', 345, '', '', '', '', 350]))
a('number_line_980_1000', nline([980, '', '', '', 990, '', '', '', 1000]))
a('number_line_hundreds_1000', nline([0, '', '', '', '', 500, '', '', '', '', 1000]))
a('jump_5', nline(list(range(0, 11)), jumps=[(0, 5)]))
a('frog_on_number_line', nline(list(range(0, 11))), thing('frog', 64, 50, .16))
a('ten_frames_six_full', S(100, 186, 90), *[R(14 + (i % 3) * 60, 36 + (i // 3) * 70, 52, 50, WHITE, rx=4, sw=3) + P(''.join(f'M{14 + (i % 3) * 60 + 10.4 * k:.1f} {36 + (i // 3) * 70} v50 ' for k in range(1, 5)) + f'M{14 + (i % 3) * 60} {61 + (i // 3) * 70} h52', None, 2) +
                                       R(14 + (i % 3) * 60 + 2, 38 + (i // 3) * 70, 48, 46, RED, rx=3, sw=0, extra='opacity=".85"') for i in range(6)])
a('times_2_10_chart', S(100, 186, 90), R(14, 20, 172, 156, WHITE, rx=8), texts([(f'{k} x 2 = {2 * k}', 100, 46 + (k - 1) * 30) for k in range(1, 6)], 14))
a('facts_3_4_tens', cards(['3 + 4', '30 + 40']))
a('facts_to_30', cards(['10 + 20', '15 + 15']))
a('fact_cards_15_20', cards(['15', '20']))
a('card_plus_minus_equals', cards(['+', '-', '=']))
a('card_1_and_half_hours', card_of('1 1/2 h'))
a('card_7_hours', card_of('7 h'))
a('card_question_what_pet', S(100, 186, 90), R(20, 30, 160, 110, WHITE, rx=12), text('?', 100, 118, 70), thing('dog', 46, 160, .2), thing('cat', 154, 160, .2))
a('dot_card_four_line', S(100, 170, 90), R(14, 70, 172, 60, WHITE, rx=10), *[C(40 + i * 40, 100, 11, RED, 0) for i in range(4)])
a('dot_card_two_line', S(100, 170, 90), R(44, 70, 112, 60, WHITE, rx=10), *[C(80 + i * 40, 100, 11, RED, 0) for i in range(2)])
a('coins_r2_seven', S(100, 170, 90), *[coin('r2', 28 + (i % 4) * 48, 80 + (i // 4) * 50, 20) for i in range(7)])
a('note_r10_coin_r5', S(100, 170, 80), note(10, 76, 100, 100), coin('r5', 156, 100, 26))
a('notes_r10_six', S(100, 186, 90), *[note(10, 56 + (i % 2) * 88, 52 + (i // 2) * 48, 76) for i in range(6)])
a('notes_five_200', S(100, 186, 90), *[note(200, 52 + (i % 3) * 48, 70 + (i // 3) * 60, 60) for i in range(5)])
a('money_and_number_line', g(0, -50, 1, note(10, 60, 100, 70), coin('r5', 130, 100, 22)), nline([0, 5, 10, 15], jumps=[(0, 2), (2, 3)], y=140))
a('dice_and_money_box', S(100, 182, 84), dicef(4, 56, 120, 70), R(110, 90, 76, 70, '#E86A8C', rx=10), R(134, 94, 28, 6, INK, rx=3, sw=0))
a('can_340_ml', S(100, 182, 50), R(62, 44, 76, 130, RED, rx=12), E(100, 44, 38, 8, '#C9CED6'), R(62, 90, 76, 40, WHITE, sw=4), text('340 ml', 100, 117, 14))
alias('cooldrink_can_340_ml', 'can_340_ml')
a('milk_bottle_1_litre', S(100, 186, 50), thing('bottle', 100, 110, .8), R(64, 112, 72, 30, WHITE, rx=6, sw=4), text('1 l', 100, 134, 18))
a('bottles_one_litre_two', S(100, 186, 90), thing('bottle', 60, 110, .7), thing('bottle', 140, 110, .7), texts([('1 l', 60, 130), ('1 l', 140, 130)], 14))
a('two_jugs_one_litre', S(100, 186, 90), g(-48, 0, .9, jug(.5)), g(62, 0, .9, jug(.5)))
a('milk_litre_juice_box', S(100, 186, 90), thing('bottle', 56, 110, .7), R(116, 80, 56, 90, ORANGE, rx=6), P('M156 80 L166 56', None, 5))
a('milk_chart_five_families', S(100, 186, 90), R(10, 14, 180, 170, WHITE, rx=10), *[thing('house', 30, 36 + i * 32, .12) + ''.join(R(56 + j * 22, 24 + i * 32, 12, 24, WHITE, rx=3, sw=3) for j in range(1 + (i * 3) % 5)) for i in range(5)])
a('birthday_chart_may_four', S(100, 186, 90), R(20, 20, 160, 150, WHITE, rx=10), R(20, 20, 160, 34, RED, rx=10), text('birthday_chart_may_four'.split('_')[2].capitalize(), 100, 46, 18, col=WHITE),
  *[thing('cake', 46 + i * 36, 110, .14) for i in range(4)])
a('week_calendar_seven_days', S(100, 150, 90), *[R(10 + i * 26, 70, 22, 60, TILES[i % 6], rx=4, sw=3) for i in range(7)])
a('birds_three_on_wire', S(100, 170, 90), P('M0 120 Q100 140 200 116', None, 4), *[thing('bird', 50 + i * 50, 104, .2) for i in range(3)])
a('owl_feet_claws_eight', S(100, 182, 70), thing('owl', 100, 90, .6), *[P(f'M{70 + i * 9} 150 v16', None, 4, f'stroke="{ORANGE}"') for i in range(4)], *[P(f'M{104 + i * 9} 150 v16', None, 4, f'stroke="{ORANGE}"') for i in range(4)])
a('pairs_eyes_ears_hands', S(100, 186, 90), R(10, 20, 54, 150, WHITE, rx=10, sw=4), R(73, 20, 54, 150, WHITE, rx=10, sw=4), R(136, 20, 54, 150, WHITE, rx=10, sw=4),
  C(37, 70, 10, WHITE) + C(37, 120, 10, WHITE) + dot(37, 70, 4) + dot(37, 120, 4), P('M94 60 q16 0 12 20 q-4 14 -12 12 M94 110 q16 0 12 20 q-4 14 -12 12', SKIN2, 4),
  thing('hand', 163, 70, .18), thing('hand', 163, 124, .18))
a('page_bugs_six_right', S(100, 186, 70), R(30, 14, 140, 170, WHITE, rx=8), text('6', 100, 58, 30), *[thing('ladybird', 60 + (i % 3) * 40, 100 + (i // 3) * 44, .14) for i in range(6)], badge_tick(162, 30))
a('page_bugs_six_wrong', S(100, 186, 70), R(30, 14, 140, 170, WHITE, rx=8), text('6', 100, 58, 30), *[thing('ladybird', 60 + (i % 3) * 40, 100 + (i // 3) * 44, .14) for i in range(4)], badge_cross(162, 30))
a('share_three_one', S(100, 186, 90), kid('sipho', 50, 184, .5), kid('zola', 150, 184, .5), *[C(30 + i * 20, 70, 8, ROSE, 3) for i in range(3)], C(150, 70, 8, ROSE, 3))
a('sorted_leaves_six_stones_four', S(100, 186, 90), R(10, 40, 86, 130, G, rx=12, sw=4), R(104, 40, 86, 130, GREY, rx=12, sw=4),
  *[thing('leaf', 32 + (i % 2) * 40, 66 + (i // 2) * 40, .14) for i in range(6)], *[thing('stone', 126 + (i % 2) * 40, 80 + (i // 2) * 44, .16) for i in range(4)])
a('shapes_sorted_circles_squares', S(100, 186, 90), R(10, 40, 86, 130, WHITE, rx=12, sw=4), R(104, 40, 86, 130, WHITE, rx=12, sw=4),
  *[C(32 + (i % 2) * 40, 70 + (i // 2) * 40, 14, BLUE, 3) for i in range(5)], *[R(114 + (i % 2) * 40, 56 + (i // 2) * 40, 28, 28, RED, rx=3, sw=3) for i in range(4)])
a('shapes_2d_set', S(100, 176, 90), shp('circle', 46, 70, 56, face=False), shp('square', 146, 70, 52, face=False), shp('triangle', 46, 140, 56, face=False), shp('rectangle', 150, 146, 44, face=False))
a('triangles_hidden_5', S(100, 182, 70), P('M100 20 L180 160 H20 Z', Y), P('M60 90 H140 M100 20 L100 160 M60 90 L100 160 L140 90', None, 4))
a('ndebele_pattern_six_triangles', S(100, 160, 90), R(10, 60, 180, 80, WHITE), *[P(f'M{10 + i * 30} 140 L{25 + i * 30} 80 L{40 + i * 30} 140 Z', [RED, GOLD, BLUE][i % 3], 4) for i in range(6)])
a('drawn_pattern_triangle_circle', pat([('t', RED), ('c', BLUE)] * 3))
a('nine_symbol_and_word', S(100, 176, 90), text('9', 60, 130, 80, outline=True, fill=BLUE), R(110, 80, 80, 50, WHITE, rx=8), text('nine_symbol_and_word'.split('_')[0], 150, 112, 18))
a('seven_symbol_and_word', S(100, 176, 90), text('7', 60, 130, 80, outline=True, fill=RED), R(110, 80, 80, 50, WHITE, rx=8), text('seven_symbol_and_word'.split('_')[0], 150, 112, 16))
a('shells_eleven', many('shell', 11))
a('shells_fifteen', many('shell', 15))
a('leaves_twelve', many('leaf', 12))
a('leaves_fourteen', many('leaf', 14))
a('oranges_fourteen', S(100, 186, 90), *[C(26 + (i % 7) * 25, 80 + (i // 7) * 40, 11, ORANGE, 3) for i in range(14)])
a('sweets_thirteen', many('sweet', 13))
a('shoes_ten_pairs', many('shoe', 0, groups=[2] * 5))
a('oranges_10_two_halves', dot_groups([5, 5], ORANGE, 11))
a('oranges_16_quarters', dot_groups([4, 4, 4, 4], ORANGE, 8))
a('oranges_21_bags_of_5', S(100, 186, 90), *[thing('bag', 30 + i * 36, 100, .2) for i in range(4)], thing('orange', 176, 104, .14))
a('sweets_20_in_fifths', dot_groups([4, 4, 4, 4, 4], ROSE, 6))
a('jar_marbles_about_100', fill_jar('jar_marbles_about_100', 60, BLUE))
a('dino_toy_blocks_six', S(100, 186, 90), thing('dinosaur', 70, 110, .5), cube_stack(6, 156, 180, s=20))
a('child_in_front_of_dino', S(100, 186, 90), thing('dinosaur', 110, 96, .6), kid('neo', 70, 184, .55))
a('children_row_kagiso_middle', S(100, 186, 90), kid('sipho', 36, 184, .5), kid('kagiso', 100, 184, .5), kid('zola', 164, 184, .5))
a('sun_morning_afternoon_evening', S(100, 170, 90), *[R(8 + i * 64, 50, 56, 90, c, rx=8, sw=4) + C(36 + i * 64, y, 12, GOLD, 3) for i, (c, y) in enumerate(((B, 120), (SKY, 70), ('#F2A65A', 124)))])
a('long_short_time_pictures', S(100, 186, 90), R(10, 40, 86, 120, WHITE, rx=10, sw=4), R(104, 40, 86, 120, WHITE, rx=10, sw=4), thing('tree', 53, 100, .3), thing('clap', 147, 100, .3))
a('path_door_to_bin_five_steps', S(100, 186, 90), thing('door', 30, 100, .4), thing('bin', 170, 130, .3), *[E(56 + i * 20, 170, 7, 5, BROWN, 3) for i in range(5)])
a('map_door_to_mat_four_steps', S(100, 186, 90), R(10, 10, 180, 176, '#FFF3DE', rx=10), R(20, 20, 30, 50, BROWN, sw=4), R(130, 140, 50, 30, RED, rx=4, sw=4), *[E(56 + i * 22, 90 + i * 16, 7, 5, BROWN, 3) for i in range(4)])
a('map_forward_2_left_to_shop', S(100, 186, 90), R(10, 10, 180, 176, G, rx=10), P('M40 170 V60 H160', None, 14, 'stroke="#C9CED6"'), thing('shop', 160, 50, .2), arrow(40, 160, 40, 100), arrow(44, 60, 120, 60), kid('sipho', 40, 180, .2))
a('path_right_at_tree', S(100, 186, 90), P('M100 186 V110 H186', None, 18, 'stroke="#E9B872"'), thing('tree', 60, 80, .4), arrow(100, 150, 100, 116), arrow(104, 110, 170, 110))
a('mat_eight_foot_paces', S(100, 170, 90), R(10, 100, 180, 50, RED, rx=4), *[E(22 + i * 22, 126, 8, 13, '#C68B59', 3) for i in range(8)])
a('tutor_compares_49_94', tutor_with(cards(['49', '94'])))
a('tutor_compares_590_609', tutor_with(cards(['590', '609'])))
a('tutor_counts_50s_wrong', tutor_with(track([50, 100, 150, '?'])))
a('tutor_counts_530', tutor_with(card_of('530')))
a('tutor_reads_106', tutor_with(card_of('106')))
a('tutor_one_more_t4', tutor_with(card_of('4 + 1')))
a('tutor_more_cups_wrong', tutor_with(S(100, 180, 80) + thing('cup', 60, 100, .3) + thing('cup', 140, 100, .3)))
for n, k in (('four', 4), ('five', 5), ('three', 3), ('six', 6)):
    # a family of n people, never n family pictures
    a(f'family_{n}', S(100, 186, 92), *[who_(['man', 'woman', 'jabu', 'zola', 'neo', 'thandi'][i], 100 + (i - (k - 1) / 2) * 172 / k, 184, .6 if i < 2 else .42, face='smile') for i in range(k)]) if k < 5 else a(f'family_{n}', S(100, 186, 92), *[C(100 + (i - (k - 1) / 2) * 34, 90 if i < 2 else 110, 14 if i < 2 else 11, [SKIN1, SKIN2][i % 2], 4) + P(f'M{100 + (i - (k - 1) / 2) * 34 - 14} 180 L{100 + (i - (k - 1) / 2) * 34} {108 if i < 2 else 124} L{100 + (i - (k - 1) / 2) * 34 + 14} 180 Z', TILES[i], 4) for i in range(k)])
