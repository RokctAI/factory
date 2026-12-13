# Things the Grades R-3 maths packs name that no drawing had yet: fruit,
# tools, measuring things, kitchen things, signs, vehicles, clothes.
# Hand-built in the shared style (flat fills, one ink outline, a soft
# shadow); m01 puts them together into the packs' scenes.
from mkit import *

# fruit and food
art('lemon', S(100, 172, 64), P('M40 110 Q40 60 100 56 Q160 60 160 110 Q160 160 100 164 Q40 160 40 110 Z', '#FFE45C'),
    P('M34 110 L42 110 M158 110 L166 110', None, 8), P('M70 86 Q86 76 104 78', None, 5, 'opacity=".35"'), thing('leaf', 112, 48, .16))
art('cherry', S(100, 178, 60), C(72, 140, 30, RED), C(132, 146, 30, RED), P('M72 110 Q86 60 118 30 M132 116 Q126 70 118 30', None, 6),
    P('M118 30 Q150 20 160 44 Q132 50 118 30 Z', GREEN), P('M60 128 Q66 120 74 122', None, 5, 'opacity=".45" stroke="#FFFFFF"'))
art('pineapple', S(100, 186, 56), P('M100 74 L84 24 L100 44 L104 12 L112 46 L132 22 L118 76 Z', GREEN),
    E(100, 128, 48, 56, GOLD), P('M64 100 L136 164 M56 128 L120 182 M80 80 L144 136 M136 100 L64 164 M144 128 L80 182 M120 80 L56 136', None, 4, 'opacity=".55"'))
art('boerewors', S(100, 176, 76), P('M40 140 Q20 100 60 76 Q100 56 140 76 Q176 96 160 130 Q150 150 128 136 Q136 108 110 96 Q86 86 66 104 Q54 120 66 140 Q56 158 40 140 Z', '#B5532E'),
    P('M60 92 Q100 70 140 90', None, 4, 'opacity=".4"'))
art('vetkoek', S(100, 170, 70), P('M36 120 Q36 70 100 66 Q164 70 164 120 Q164 150 100 152 Q36 150 36 120 Z', '#D9A05B'), P('M60 96 Q100 80 140 96', None, 4, 'opacity=".4"'))
art('cookie', S(100, 170, 60), C(100, 110, 56, '#E3B070'), *[C(x, y, 6, BROWN, 0) for x, y in ((80, 90), (118, 96), (96, 126), (128, 130), (72, 124))])
art('bowl', S(100, 166, 76), P('M28 96 L172 96 Q168 160 100 160 Q32 160 28 96 Z', '#F2A65A'), E(100, 96, 72, 12, '#FFD2B0'))
art('basket', S(100, 178, 74), P('M30 96 L170 96 L152 168 L48 168 Z', TAN), P('M40 118 H160 M44 140 H156 M78 96 L76 168 M122 96 L124 168', None, 4, 'opacity=".55"'),
    P('M44 96 Q100 10 156 96', None, 8))
art('bean', S(100, 160, 50), P('M64 110 Q60 66 104 64 Q140 64 138 92 Q120 96 122 118 Q120 150 92 148 Q66 146 64 110 Z', '#B5532E'))
art('sunflower_seeds', S(100, 176, 80), *[P(f'M{x} {y} Q{x + 10} {y - 18} {x + 20} {y} Q{x + 10} {y + 14} {x} {y} Z', '#3B3B3B') + P(f'M{x + 6} {y - 4} L{x + 14} {y - 4}', None, 3, 'stroke="#FFFFFF"')
                                              for x, y in ((50, 100), (86, 92), (122, 104), (64, 130), (104, 126), (140, 136), (84, 158))])
# measuring
art('ruler', S(100, 150, 90), R(14, 80, 172, 44, GOLD, rx=4), P(''.join(f'M{20 + i * 16} 80 V{96 if i % 2 else 104} ' for i in range(11)), None, 3))
art('tape_measure', S(100, 176, 76), C(78, 110, 52, GOLD), C(78, 110, 18, '#FFF3DE'), R(96, 140, 90, 20, '#FFE45C', rx=2),
    P(''.join(f'M{104 + i * 12} 140 V148 ' for i in range(7)), None, 3))
art('scale', S(100, 186, 76), R(36, 120, 128, 60, '#E2E3DE', rx=12), C(100, 150, 22, WHITE, 4), P('M100 150 L112 138', None, 4, f'stroke="{RED}"'),
    R(56, 104, 88, 16, DGREY, rx=4), E(100, 96, 70, 12, '#C9CED6'))
alias('kitchen_scale', 'scale')
art('bathroom_scale', S(100, 176, 80), R(30, 70, 140, 100, '#E2E3DE', rx=22), R(70, 86, 60, 28, WHITE, rx=6, sw=4), P('M84 108 Q100 92 116 108', None, 4, f'stroke="{RED}"'),
    E(68, 140, 18, 22, '#C9CED6', 4), E(132, 140, 18, 22, '#C9CED6', 4))
art('balance_scale', S(100, 186, 70), P('M100 176 V44 M70 180 H130', None, 8), P('M30 64 H170', None, 7), P('M40 64 L24 112 M40 64 L56 112 M160 64 L144 112 M160 64 L176 112', None, 3),
    P('M20 112 H60 Q56 132 40 132 Q24 132 20 112 Z', GOLD), P('M140 112 H180 Q176 132 160 132 Q144 132 140 112 Z', GOLD), C(100, 44, 8, RED))
alias('balance', 'balance_scale')
# kitchen and home
art('egg_cup', S(100, 180, 52), P('M66 100 Q66 140 100 142 Q134 140 134 100 Z', RED), R(86, 142, 28, 14, RED, sw=5), R(70, 156, 60, 14, RED, rx=6),
    P('M70 100 Q70 40 100 38 Q130 40 130 100 Z', '#FFF3DE'))
art('bathtub', S(100, 182, 88), P('M20 96 H180 V120 Q180 160 140 160 H60 Q20 160 20 120 Z', WHITE), P('M60 160 L52 176 M140 160 L148 176', None, 8),
    P('M160 96 V44 Q160 30 146 30 Q134 30 134 44', None, 7), E(100, 96, 76, 8, B))
art('tub', S(100, 180, 70), P('M36 80 H164 L152 168 H48 Z', '#5B8DEF'), E(100, 80, 64, 12, '#B8E6FF'), P('M30 92 Q20 110 36 112 M170 92 Q180 110 164 112', None, 6))
art('water_tank', S(100, 186, 66), R(40, 40, 120, 136, '#3E9B4F', rx=16), E(100, 40, 60, 12, '#6CC46C'), P('M40 74 H160 M40 110 H160 M40 146 H160', None, 4, 'opacity=".5"'),
    R(150, 150, 30, 10, DGREY, rx=4))
art('glass_jar', S(100, 182, 50), R(62, 34, 76, 18, DGREY, rx=4), P('M56 52 L144 52 Q154 52 154 66 L154 164 Q154 178 140 178 L60 178 Q46 178 46 164 L46 66 Q46 52 56 52 Z', '#DDF2FF'),
    P('M64 72 V150', None, 5, 'stroke="#FFFFFF"'))
art('paintbrush', S(100, 180, 60), P('M150 30 L170 50 L96 124 L76 104 Z', '#E9B872'), R(60, 104, 34, 26, DGREY, rx=4, extra='transform="rotate(45 77 117)"'),
    P('M58 124 Q30 150 34 176 Q60 172 84 146 Z', RED))
art('hammer', S(100, 182, 60), R(92, 70, 20, 112, '#E9B872', rx=8), P('M52 40 H148 Q160 40 160 52 V70 H40 V52 Q40 40 52 40 Z', DGREY), P('M40 56 L24 66 L40 70', '#C9CED6'))
art('stamp', S(100, 180, 60), R(56, 120, 88, 40, RED, rx=8), R(84, 60, 32, 60, BROWN, rx=6), E(100, 52, 30, 16, BROWN), R(48, 160, 104, 12, INK, rx=4, sw=0))
art('wheelbarrow', S(100, 182, 86), P('M30 80 H150 L130 136 H50 Z', GREEN), C(150, 150, 24, DGREY), C(150, 150, 8, WHITE, 4),
    P('M50 136 L40 176 M130 136 L148 132 M30 80 L10 66', None, 7))
art('plank', S(100, 160, 90), R(14, 96, 172, 36, '#D9A05B', rx=4), P('M30 110 Q80 104 120 112 Q150 118 170 110', None, 3, 'opacity=".45"'), C(52, 122, 4, BROWN, 0))
art('wood_planks', S(100, 180, 90), R(14, 70, 172, 30, '#D9A05B', rx=4), R(14, 104, 172, 30, '#C98B4E', rx=4), R(14, 138, 172, 30, '#D9A05B', rx=4))
art('stone', S(100, 162, 60), P('M44 140 Q30 100 64 82 Q100 62 136 80 Q170 98 158 136 Q150 156 100 156 Q56 156 44 140 Z', '#B7B9BE'), P('M80 96 Q96 88 110 92', None, 4, 'opacity=".4"'))
art('peg', S(100, 180, 40), R(84, 36, 32, 132, RED, rx=12), P('M100 50 V160', None, 4, 'opacity=".4"'), C(100, 104, 5, INK, 0))
art('sock', S(100, 180, 60), P('M76 26 H124 V112 L158 136 Q176 152 158 170 Q148 180 130 170 L84 142 Q76 136 76 124 Z', '#5B8DEF'),
    R(76, 26, 48, 18, WHITE, rx=4), P('M136 152 Q148 146 156 152', None, 4))
art('takkie', S(100, 166, 82), P('M24 146 V112 Q24 92 46 92 Q76 92 88 76 L120 92 Q160 104 176 130 V146 Z', WHITE), R(20, 144, 160, 16, RED, rx=6),
    P('M70 98 L82 110 M86 90 L98 102', None, 4))
alias('takkies', 'takkie')
art('glove', S(100, 180, 56), P('M60 176 V100 Q56 72 66 66 Q74 64 76 84 V44 Q76 32 86 32 Q96 32 96 44 V80 V36 Q96 26 106 26 Q116 26 116 36 V82 V44 Q116 34 126 34 Q136 34 136 46 V110 Q150 92 160 96 Q166 102 154 124 L136 160 V176 Z', '#E86A8C'))
art('belt', S(100, 150, 90), R(14, 92, 172, 28, BROWN, rx=6), R(128, 84, 40, 44, None, rx=6, sw=7, extra=f'stroke="{GOLD}"'), P('M148 106 H176', None, 5))
art('pants', S(100, 186, 56), P('M56 26 H144 L152 178 H110 L100 92 L90 178 H48 Z', '#5B8DEF'), R(56, 26, 88, 16, NIGHT, rx=2))
art('necklace', S(100, 176, 70), P('M40 40 Q40 150 100 150 Q160 150 160 40', None, 3), *[C(100 + 60 * math.cos(math.radians(a)), 95 + 55 * math.sin(math.radians(a)), 9, [RED, GOLD, BLUE, GREEN][i % 4], 3) for i, a in enumerate(range(10, 180, 17))])
alias('beadwork_necklace', 'necklace')
art('bead', S(100, 170, 56), C(100, 104, 50, RED), C(100, 104, 12, WHITE, 4))
art('tile', S(100, 172, 80), R(36, 46, 128, 116, '#F4EEDF', rx=6), P('M100 46 V162 M36 104 H164', None, 4, 'opacity=".35"'))
# signs, vehicles, places
art('sign_stop_octagon', S(100, 190, 40), P('M100 120 V186', None, 8), P(' '.join(('M' if i == 0 else 'L') + f'{100 + 58 * math.cos(math.radians(22.5 + 45 * i)):.1f} {66 + 58 * math.sin(math.radians(22.5 + 45 * i)):.1f}' for i in range(8)) + ' Z', RED),
    P(' '.join(('M' if i == 0 else 'L') + f'{100 + 46 * math.cos(math.radians(22.5 + 45 * i)):.1f} {66 + 46 * math.sin(math.radians(22.5 + 45 * i)):.1f}' for i in range(8)) + ' Z', None, 4, 'stroke="#FFFFFF"'))
art('sign_yield_triangle', S(100, 190, 40), P('M100 126 V186', None, 8), P('M30 30 H170 L100 140 Z', WHITE), P('M46 40 H154 L100 124 Z', None, 10, f'stroke="{RED}"'))
art('road_sign_triangle', S(100, 190, 40), P('M100 140 V186', None, 8), P('M100 20 L170 140 H30 Z', WHITE), P('M100 38 L156 132 H44 Z', None, 10, f'stroke="{RED}"'))
art('sign_round', S(100, 190, 40), P('M100 128 V186', None, 8), C(100, 72, 58, WHITE), C(100, 72, 48, None, 10, f'stroke="{RED}"'))
art('minibus_taxi', S(100, 172, 84), P('M20 150 V90 Q20 64 46 64 H150 Q172 64 180 100 V150 Z', WHITE), R(20, 120, 160, 14, '#E8574A', sw=0),
    *[R(32 + i * 34, 76, 26, 30, B, rx=4, sw=4) for i in range(4)], C(56, 152, 16, INK, 0), C(146, 152, 16, INK, 0), C(56, 152, 6, '#C9CED6', 0), C(146, 152, 6, '#C9CED6', 0))
art('racing_car', S(100, 164, 86), P('M14 140 V120 L60 108 L84 84 H120 L140 108 L186 118 V140 Z', RED), R(92, 92, 22, 16, B, rx=4, sw=4),
    C(52, 142, 18, INK, 0), C(150, 142, 18, INK, 0), text('1', 160, 132, 16, sw=4))
art('police_car', S(100, 164, 86), P('M14 140 V114 Q14 100 30 98 L56 96 L76 72 H130 L152 96 L172 98 Q186 100 186 114 V140 Z', WHITE), R(14, 118, 172, 10, BLUE, sw=0),
    R(88, 60, 24, 12, BLUE, rx=3), R(80, 78, 22, 18, B, rx=3, sw=4), R(108, 78, 22, 18, B, rx=3, sw=4), C(54, 142, 16, INK, 0), C(148, 142, 16, INK, 0))
art('spaza', S(100, 186, 92), R(20, 70, 160, 110, '#F2A65A'), P('M12 70 H188 L176 46 H24 Z', RED), R(36, 92, 60, 44, '#FFF3DE', sw=4), R(118, 110, 40, 70, BROWN, sw=4),
    *[R(42 + i * 18, 112, 12, 22, [RED, BLUE, GOLD][i], rx=2, sw=3) for i in range(3)])
art('bakery', S(100, 186, 92), R(20, 70, 160, 110, '#FFF3DE'), P('M12 70 H188 L176 40 H24 Z', '#E86A8C'), R(118, 110, 40, 70, BROWN, sw=4), R(36, 92, 64, 44, B, sw=4),
    E(68, 118, 22, 10, '#D9A05B', 4))
alias('building_bakery', 'bakery')
art('bush', S(100, 176, 80), P('M28 170 Q14 130 46 120 Q44 84 84 90 Q100 64 128 86 Q164 80 162 118 Q190 130 172 170 Z', GREEN))
art('branch', S(100, 140, 90), P('M10 120 Q100 96 190 110', None, 12, f'stroke="{BROWN}"'), P('M120 104 L150 80', None, 8, f'stroke="{BROWN}"'), thing('leaf', 158, 72, .16), thing('leaf', 60, 100, .14))
art('domino', S(100, 186, 50), R(60, 14, 80, 166, WHITE, rx=12), P('M66 97 H134', None, 4))
art('cone', S(100, 182, 64), P('M100 26 L150 166 Q100 186 50 166 Z', '#F2A65A'), E(100, 166, 50, 12, '#F2A65A'))
art('sphere', S(100, 176, 64), C(100, 104, 64, '#9B7BE0'), E(100, 104, 64, 18, None, 4, 'opacity=".4"'), C(76, 80, 10, WHITE, 0, 'opacity=".6"'))
alias('sphere_ball', 'sphere')
art('clap', S(100, 180, 60), P('M64 170 L52 90 Q50 70 64 70 L74 120 L74 44 Q76 32 88 34 Q98 36 96 50 L98 112', '#C68B59'),
    P('M136 170 L148 90 Q150 70 136 70 L126 120 L126 44 Q124 32 112 34 Q102 36 104 50 L102 112', '#8D5A3B'), P('M40 40 L54 54 M160 40 L146 54 M100 14 V30', None, 5))
alias('hands_clap', 'clap')
alias('clap_icon', 'clap')
alias('school_bag', 'bag')
