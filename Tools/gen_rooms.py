"""Walkable room plan of every deck -> Data/rooms.json (+ optional PNG preview: gen_rooms.py preview.png).
Input coordinates: x = feet aft of the forward perpendicular, y = feet to starboard. Traced from the 1911 Shipbuilder plates."""
import numpy as np
import json, pathlib, sys
from collections import defaultdict, deque
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import gen_ship as G
ROOT, FT, H = G.ROOT, .3048, 99
ORDER = ['TT', 'O', 'G', 'F', 'E', 'D', 'C', 'B', 'A', 'BOAT']
SOLID = {'casing', 'roof', 'hatch', 'machinery_void'}
SMALL = {'cab1', 'cab2', 'cab3', 'suite', 'crew', 'bath', 'lav', 'store', 'office', 'cold_store', 'officer', 'berths', 'engineer', 'hospital', 'linen', 'chart_room', 'navigating_room', 'marconi', 'barber'}
def L(d, *r, n=9): return dict(d=d, r=r, n=n)                     # strip filled with rooms of type d, except the listed ones
DECKS = {k: [] for k in ORDER}
def S(deck, x0, x1, *strips): DECKS[deck].append((x0, x1, strips))
def full(deck, x0, x1, t): S(deck, x0, x1, (-H, H, t))
def sym(o, c, mid, od, mt, ot2=None):                             # outer strips, corridors o..c on both sides, middle
    return [(-H, -o, od), (-o, -c, 'corr'), *mid, (c, o, 'corr'), (c + o - c, H, ot2 or od)]
# ---- boat deck
dk = lambda h, *m: [(-H, -h, 'deck'), *m, (h, H, 'deck')]
full('BOAT', 185, 200, 'bridge'); S('BOAT', 200, 221, *dk(15, (-15, 15, L(None, (200, 211, 'wheelhouse'))), *[(a, b, L(None, (211, 221, t))) for a, b, t in ((-15, -5, 'chart_room'), (-5, 5, 'navigating_room'), (5, 15, 'officer'))]))
S('BOAT', 221, 307, *dk(22, (-22, -13, L('officer', (290, 307, 'marconi'))), (-13, -10, 'corr'), (-10, 10, L('office', (221, 268, 'casing'), (283, 296, 'officers_smoke'), n=15)), (10, 13, 'corr'), (13, 22, L('officer', (221, 246, 'captain')))))
S('BOAT', 307, 340, *dk(28, (-28, 28, 'grand_stair'))); S('BOAT', 340, 387, *dk(28, (-28, -10, 'deck'), (-10, 10, 'casing'), (10, 28, 'gymnasium')))
S('BOAT', 387, 475, *dk(28, (-28, 28, 'roof'))); S('BOAT', 475, 505, *dk(10, (-10, 10, 'casing'))); full('BOAT', 505, 517, 'deck'); S('BOAT', 517, 566, *dk(23, (-23, 23, 'roof')))
full('BOAT', 566, 575, 'deck'); S('BOAT', 575, 641, *dk(28, (-28, 28, 'roof'))); full('BOAT', 641, 644, 'deck'); S('BOAT', 644, 671, *dk(10, (-10, 10, 'hall2'))); full('BOAT', 671, 686, 'deck')
# ---- A
full('A', 190, 200, 'deck')
S('A', 200, 305, *dk(31, (-31, -14.5, L('cab1')), (-14.5, -10.5, 'corr'), (-10.5, 10.5, L('bath', (200, 215, 'cab1'), (230, 272, 'casing'), n=15)), (10.5, 14.5, 'corr'), (14.5, 31, L('cab1'))))
S('A', 305, 344, *dk(28, (-28, 28, 'grand_stair')))
S('A', 344, 391, *dk(28, (-28, -10, L('deck', (377, 391, 'reading_room'), n=40)), (-10, 10, 'casing'), (10, 15, 'corr'), (15, 28, 'deck'))); S('A', 391, 419, *dk(28, (-28, 10, 'reading_room'), (10, 15, 'corr'), (15, 28, 'deck')))
S('A', 419, 478, *dk(28, (-28, 28, 'lounge')))
S('A', 478, 543, *dk(20, (-20, -16, 'deck'), (-16, -10, 'corr'), (-10, 10, 'casing'), (10, 20, L('deck', (478, 521, 'pantry'), n=40))))
S('A', 543, 579, *dk(28, (-28, 28, 'aft_grand_stair'))); S('A', 579, 644, *dk(28, (-28, 28, 'smoking_room')))
S('A', 644, 675, *dk(31, (-31, -10, 'verandah'), (-10, 10, 'hall2'), (10, 31, 'verandah'))); full('A', 675, 696, 'deck')
# ---- B (Titanic arrangement: suites out to the shell, private promenades, enlarged restaurant, Cafe Parisien)
full('B', 0, 127, 'deck'); full('B', 178, 188, 'deck')
S('B', 188, 300, *dk(33, (-33, -14, L('cab1')), (-14, -10, 'corr'), (-10, 10, L('bath', (188, 203, 'cab1'), (230, 272, 'casing'), n=15)), (10, 14, 'corr'), (14, 33, L('cab1'))))
S('B', 300, 341, *dk(28, (-28, 28, 'grand_stair')))
S('B', 341, 391, (-H, -36, 'private_promenade'), (-36, -14, L('suite', n=12)), (-14, -10, 'corr'), (-10, 10, 'casing'), (10, 14, 'corr'), (14, 36, L('suite', n=12)), (36, H, 'private_promenade'))
S('B', 391, 458, (-H, -14, L('suite', n=11)), (-14, -10, 'corr'), (-10, 0, L('cab1')), (0, 10, L('cab1')), (10, 14, 'corr'), (14, H, L('suite', n=11)))
S('B', 458, 543, (-H, -14, L('suite', n=11)), (-14, -10, 'corr'), (-10, 10, 'casing'), (10, 14, 'corr'), (14, H, L('suite', n=11)))
full('B', 543, 570, 'aft_grand_stair'); S('B', 570, 605, (-H, -10, 'galley'), (-10, 10, 'casing'), (10, H, 'restaurant_reception')); S('B', 605, 645, (-H, 33, 'restaurant'), (33, H, 'cafe_parisien'))
S('B', 645, 671, *dk(28, (-28, 28, 'hall2'))); S('B', 671, 706, *dk(31, (-31, 31, 'smoke2'))); S('B', 706, 740, *dk(10, (-10, 10, 'hall2'))); full('B', 774, 882, 'deck')
# ---- C
full('C', 0, 58, 'windlass')
S('C', 58, 127, (-H, -14, L('crew', (70, 93, 'crew_mess'), (93, 112, 'crew_galley'))), (-14, -10, 'corr'), (-10, 10, L('store', (73, 91, 'hatch'), (108, 127, 'hospital'), n=17)), (10, 14, 'corr'), (14, H, L('crew', (70, 118, 'crew_mess'))))
full('C', 127, 178, 'well_deck')
def cdeck(a, b, cas, stbin='cab1', out='cab1', outs=None):
    core = [(-22.5, -10, L('cab1')), (-10, 10, 'casing'), (10, 22.5, stbin if stbin == 'maids_saloon' else L(stbin))] if cas else [(-22.5, 0, L('bath' if b-a < 20 else 'cab1')), (0, 22.5, L('cab1'))]
    S('C', a, b, (-H, -27, L(out, n=10)), (-27, -22.5, 'corr'), *core, (22.5, 27, 'corr'), (27, H, outs or L(out, n=10)))
cdeck(178, 226, 0); cdeck(226, 272, 1); cdeck(272, 284, 0)
S('C', 284, 338, (-H, -27, L('cab1', (310, 338, 'cloakroom'))), (-27, 27, 'grand_stair'), (27, H, L('cab1', (310, 324, 'purser'), (324, 338, 'enquiry'))))
cdeck(338, 391, 1); cdeck(391, 458, 0); cdeck(458, 487, 1); cdeck(487, 543, 1, 'maids_saloon'); S('C', 543, 570, (-H, -27, L('cab1')), (-27, 27, 'aft_grand_stair'), (27, H, L('cab1', (543, 558, 'barber'))))
cdeck(570, 612, 1); cdeck(612, 632, 0, outs=L('cab1', (622, 632, 'surgery')))
full('C', 632, 640, 'promenade2'); pr = lambda h, t: [(-H, -h, 'promenade2'), (-h, h, t), (h, H, 'promenade2')]
S('C', 640, 663, *pr(28, 'hall2')); S('C', 663, 707, *pr(30, 'library2')); S('C', 707, 735, *pr(14, 'hall2')); full('C', 735, 774, 'well_deck')
S('C', 774, 828, (-H, -14, 'smoke3'), (-14, 14, 'hall3'), (14, H, 'general3')); full('C', 828, 878, 'steering_gear')
# ---- D
full('D', 0, 30, 'store'); S('D', 30, 78, (-H, 0, 'crew_dorm'), (0, H, 'crew_dorm'))
def spiral(d): S(d, 78, 91, (-H, -12, 'lav'), (-12, 12, 'spiral_hall'), (12, H, 'lav'))
spiral('D'); full('D', 91, 174, 'open_space3')
def ddeck(a, b, cas): S('D', a, b, (-H, -23, L('cab1')), (-23, -18.5, 'corr'), *([(-18.5, -10, L('cab1')), (-10, 10, 'casing'), (10, 18.5, L('cab1'))] if cas else [(-18.5, 0, L('bath' if b-a < 20 else 'cab1')), (0, 18.5, L('cab1'))]), (18.5, 23, 'corr'), (23, H, L('cab1')))
ddeck(174, 213, 0); ddeck(213, 265, 1); ddeck(265, 279, 0)
full('D', 279, 363, 'reception'); full('D', 363, 477, 'dining1'); full('D', 477, 533, 'pantry'); full('D', 533, 580, 'galley')
S('D', 580, 634, (-H, 10, 'pantry2'), (10, 15, 'corr'), (15, H, L('hospital', n=11))); full('D', 634, 703, 'dining2')
S('D', 703, 782, (-H, -14, L('cab2')), (-14, -10, 'corr'), (-10, 10, L('bath', (711, 737, 'hall2'), (737, 749, 'hatch'), (762, 772, 'hatch'), n=13)), (10, 14, 'corr'), (14, H, L('cab2')))
S('D', 782, 812, (-H, -17, 'lav'), (-17, 17, 'hall3'), (17, H, 'lav')); S('D', 812, 849, (-H, -14, L('cab3', n=9)), (-14, -10, 'corr'), (-10, 0, L('cab3', n=9)), (0, 10, L('cab3', n=9)), (10, 14, 'corr'), (14, H, L('cab3', n=9))); full('D', 849, 876, 'store')
# ---- E
full('E', 0, 30, 'store'); S('E', 30, 46, (-H, 0, 'crew_dorm'), (0, H, 'crew_dorm')); S('E', 46, 78, (-H, 0, 'crew_dorm'), (0, H, 'crew_dorm')); spiral('E'); full('E', 91, 115, 'hall3')
S('E', 115, 156, (-H, -14, L('lav', (115, 145, 'crew_dorm'))), (-14, -10, 'corr'), (-10, 10, L('cab3', (123, 143, 'hatch'))), (10, 14, 'corr'), (14, H, L('lav', (115, 128, 'cab3'), n=14))); full('E', 156, 175, 'hall3')
def edeck(a, b, core, stb='cab1', port=None, inner=True):
    mid = [(-9.5, 10, core), (10, 19, L('cab2' if stb == 'cab2' else 'cab1'))] if inner else [(-9.5, 19, core)]
    S('E', a, b, (-H, -17.5, port or L('crew', n=17)), (-17.5, -9.5, 'scotland_road'), *mid, (19, 23, 'corr'), (23, H, L(stb)))
edeck(175, 213, L('cab3')); edeck(213, 272, 'casing'); edeck(272, 293, L('bath')); edeck(293, 335, 'grand_stair', inner=False); edeck(335, 391, 'casing'); edeck(391, 408, L('lav'), 'cab2'); edeck(408, 437, 'hall3', 'cab2'); edeck(437, 458, L('lav'), 'cab2')
edeck(458, 514, 'casing', 'cab2'); edeck(514, 583, 'machinery_void', 'cab2', L('crew', (540, 565, 'engineers_mess'), n=14), False); edeck(583, 612, 'casing', 'cab2'); edeck(612, 640, L('lav'), 'cab2'); full('E', 640, 665, 'hall2')
aft = lambda d, a, b, core, p, s: S(d, a, b, (-H, -14, L(p)), (-14, -10, 'corr'), (-10, 10, core), (10, 14, 'corr'), (14, H, L(s)))
aft('E', 665, 703, L('lav', n=12), 'cab3', 'cab2'); aft('E', 703, 757, L('lav', (711, 737, 'hall2'), (737, 749, 'hatch')), 'cab3', 'cab2'); aft('E', 757, 782, L('store', (762, 772, 'hatch')), 'cab3', 'cab3'); full('E', 782, 814, 'hall3'); S('E', 814, 840, (-H, -9.5, L('cab3', n=8)), (-9.5, -6, 'corr'), (-6, 6, L('cab3', n=9)), (6, 9.5, 'corr'), (9.5, H, L('cab3', n=8))); full('E', 840, 850, 'store')
# ---- F
full('F', 0, 46, 'store'); full('F', 46, 78, 'crew_dorm'); spiral('F'); full('F', 91, 115, 'hall3')
fw = lambda a, b, core: S('F', a, b, (-H, -12, L('cab3')), (-12, -8, 'corr'), (-8, 8, core), (8, 12, 'corr'), (12, H, L('cab3')))
fw(115, 142, 'hatch'); S('F', 142, 154, (-H, -13.5, L('cab3', n=12)), (-13.5, -9, 'corr'), (-9, 9, L('cab3', n=12)), (9, 13.5, 'corr'), (13.5, H, L('cab3', n=12))); S('F', 154, 175, (-H, -10, 'hall3'), (-10, 10, L(None, (154, 163, 'squash_gallery'))), (10, H, 'hall3'))   # the racquet court on G deck is two decks high, seen from the gallery
S('F', 175, 193, (-H, -15, L('cab3', n=10)), (-15, -10, 'corr'), (10, 15, 'corr'), (15, H, L('cab3', n=10)))
fm = lambda a, b, p, s, core='casing': S('F', a, b, (-H, -20, p), (-20, -16, 'corr'), (-16, 16, core), (16, 20, 'corr'), (20, H, s))
fm(193, 247, L('cab3'), L('cab3')); fm(247, 304, L('linen', n=28), 'swimming_bath'); fm(304, 320, 'linen', 'turkish_shampoo', 'hall_baths'); fm(320, 361, L('crew', n=20), L('turkish_bath', (320, 345, 'turkish_cooling')))
full('F', 361, 418, 'dining3'); full('F', 418, 478, 'dining3'); full('F', 478, 514, 'galley3')
S('F', 514, 583, (-H, -28, L('engineer')), (-28, -24, 'corr'), (-24, 24, 'machinery_void'), (24, 28, 'corr'), (28, H, L('engineer'))); S('F', 583, 640, (-H, -28, L('cab2', (583, 594, 'store'))), (-28, -24, 'corr'), (-24, 24, 'casing'), (24, 28, 'corr'), (28, H, L('cab2')))
full('F', 640, 665, 'hall2'); aft('F', 665, 703, L('lav', n=12), 'cab2', 'cab2'); aft('F', 703, 757, L('lav', (711, 737, 'hall2'), (737, 749, 'hatch')), 'cab2', 'cab2')
aft('F', 757, 785, L('store', (762, 772, 'hatch')), 'cab3', 'cab3'); full('F', 785, 814, 'hall3'); S('F', 814, 835, (-H, -3, L('cab3', n=7)), (-3, 3, 'corr'), (3, H, L('cab3', n=7))); full('F', 835, 848, 'store')
# ---- G
full('G', 0, 46, 'store'); full('G', 46, 78, 'crew_dorm'); spiral('G'); full('G', 91, 142, 'berths3')
S('G', 142, 156, (-H, H, 'baggage')); S('G', 156, 193, (-H, -10, 'berths3'), (-10, 10, L('store', (163, 193, 'squash_court'))), (10, H, 'post_office'))
S('G', 514, 583, (-H, -24, 'engine_stores'), (-24, 24, 'machinery_void'), (24, H, 'workshop')); S('G', 583, 640, (-H, -24, 'engine_stores'), (-24, 24, 'machinery_void'), (24, H, 'engine_stores'))
full('G', 640, 665, 'hall2'); aft('G', 665, 703, L('cold_store', n=13), 'cold_store', 'cold_store'); aft('G', 703, 757, L('lav', (711, 737, 'hall2'), (737, 749, 'hatch'), (749, 757, 'store')), 'cab2', 'cab2'); aft('G', 757, 785, L('store', (762, 772, 'hatch')), 'cab3', 'cab3'); full('G', 785, 814, 'hall3')
S('G', 814, 830, (-H, -2, L('cab3', n=8)), (-2, 2, 'corr'), (2, H, L('cab3', n=8)))
# ---- orlop, tank top
full('O', 46, 91, 'cargo'); full('O', 91, 142, 'cargo'); S('O', 142, 193, (-H, 0, 'baggage'), (0, H, 'mail_room')); full('O', 640, 703, 'cold_cargo'); full('O', 703, 757, 'cargo'); full('O', 757, 814, 'cargo')
full('TT', 46, 78, 'cargo'); S('TT', 78, 91, (-H, -8.5, 'cargo'), (-8.5, 8.5, 'spiral_hall'), (8.5, H, 'cargo'))
for a, b in ((91, 142), (142, 193)): S('TT', a, b, (-H, -4, 'cargo'), (-4, 4, 'firemens_tunnel'), (4, H, 'cargo'))
for n, a, b in ((6, 193, 247), (5, 247, 304), (4, 304, 361), (3, 361, 418), (2, 418, 478), (1, 478, 514)): full('TT', a, b, f'boiler_room_{n}')
full('TT', 514, 583, 'reciprocating_engine_room'); full('TT', 583, 640, 'turbine_room'); full('TT', 640, 703, 'electric_engine_room'); full('TT', 703, 757, 'shaft_tunnel'); full('TT', 757, 814, 'shaft_tunnel')
# rooms taller than one deck: type -> deck whose floor is their ceiling
TALL = {**{f'boiler_room_{i}': 'F' for i in range(1, 7)}, 'reciprocating_engine_room': 'D', 'turbine_room': 'E', 'electric_engine_room': 'O', 'squash_court': 'E'}
# name, x0, x1, y0, y1, decks, kind
STAIRS = [('grand_fwd', 308, 328, -9, 9, ['E', 'D', 'C', 'B', 'A', 'BOAT'], 'grand'), ('lifts_fwd', 300, 306.5, -9, 9, ['E', 'D', 'C', 'B'], 'lift'), ('grand_aft', 545.5, 563, -9, 9, ['C', 'B', 'A'], 'grand'),
    ('second_fwd', 645.5, 657.5, -6, 6, ['G', 'F', 'E', 'D', 'C', 'B', 'A', 'BOAT'], 'stair'), ('second_aft', 713, 727, -6, 6, ['G', 'F', 'E', 'D', 'C', 'B'], 'stair'), ('third_aft', 787, 800, -7, 7, ['G', 'F', 'E', 'D', 'C'], 'stair'),
    ('third_dining', 419.5, 431, -5.5, 5.5, ['F', 'E'], 'stair'), ('baths', 305, 315, 11, 15, ['F', 'E'], 'stair'), *[(f'third_fwd1_{s}', 98, 108, y, y+4, ['G', 'F', 'E', 'D'], 'stair') for s, y in (('p', -18), ('s', 14))],
    *[(f'third_fwd2_{s}', 159.5, 169.5, y, y+4, ['G', 'F', 'E', 'D'] if s == 'p' else ['F', 'E', 'D'], 'stair') for s, y in (('p', -18), ('s', 14))], ('firemen_p', 79.5, 86.5, -7.7, -.7, ['TT', 'G', 'F', 'E', 'D'], 'spiral'), ('firemen_s', 79.5, 86.5, .7, 7.7, ['TT', 'G', 'F', 'E', 'D'], 'spiral'),
    ('forepeak', 36, 39, .8, 3, ['G', 'F', 'E', 'D'], 'ladder'), ('mail', 176, 184, 14, 18, ['O', 'G'], 'stair'), ('crew_fc', 84, 87, 14.6, 17.3, ['D', 'C'], 'ladder'), ('dorm_ladder', 68, 71, 3, 6, ['G', 'F'], 'ladder'), *[(f'well_{s}', 158, 168, y, y+4, ['D', 'C'], 'stair') for s, y in (('p', -28), ('s', 24))],
    *[(f'{n}_{s}', a, b, *sorted((g*u, g*(u+4.2))), ['C', 'B'], k) for s, g in (('p', -1), ('s', 1)) for n, a, b, u, k in (('fc_steps', 127, 136, 15.5, 'edge_f'), ('bridge_steps', 169, 178, 14, 'edge_a'), ('aft_steps', 740, 749, 11, 'edge_f'), ('poop_steps', 765, 774, 11, 'edge_a'))],
    ('stewards', 502, 513, 14, 18, ['D', 'C'], 'stair'), ('a_boat_fwd', 208, 218, -36.6, -33.2, ['B', 'A', 'BOAT'], 'stair_out'), ('a_boat_aft', 660, 670, 36, 40, ['B', 'A', 'BOAT'], 'stair_out'),
    *[(f'escape_br{n}', x, x+3, -15, -12, ['TT', 'E'], 'ladder') for n, x in ((6, 235), (5, 293), (4, 350), (3, 409), (2, 466), (1, 509.5))], ('engine_ladder', 576.5, 580.5, -11.4, -9.65, ['TT', 'E'], 'ladder'), ('turbine_ladder', 586, 590, -32.5, -29.5, ['TT', 'G', 'F'], 'ladder'),
    ('electric_ladder', 641, 645, 10, 13, ['TT', 'O', 'G'], 'ladder'), ('tunnel_escape', 750.5, 754.5, -6, -3, ['TT', 'O', 'G'], 'ladder'), *[(f'hold_{i}', x, x+3, y, y+(2 if i == 6 else 3), d, 'ladder') for i, x, y, d in ((1, 60, -3, ['TT', 'O', 'G']), (2, 96, 6, ['TT', 'O', 'G']), (3, 146, 6, ['TT', 'O', 'G']), (4, 146, -9, ['TT', 'O']), (5, 96, -9, ['TT', 'O']), (6, 775, -12.1, ['O', 'G']))]]
BULK = {k: 425-v for k, v in json.loads((ROOT/'Data/bulkheads.json').read_text())['ft_from_amidships'].items()}
hull = json.loads((ROOT/'Data/hull.json').read_text())
def half(xft, zm):                                                 # feet
    x = (425-xft)*FT; X, Z, Y = hull['x'], hull['z'], hull['half_breadth']; import bisect
    if not X[0] <= x <= X[-1]: return 0
    i = min(max(bisect.bisect(X, x), 1), len(X)-1); j = min(max(bisect.bisect(Z, zm), 1), len(Z)-1); t = (x-X[i-1])/(X[i]-X[i-1]); s = min(1, (zm-Z[j-1])/(Z[j]-Z[j-1]))
    return ((1-t)*((1-s)*Y[i-1][j-1]+s*Y[i-1][j]) + t*((1-s)*Y[i][j-1]+s*Y[i][j]))/FT
def zfloor(d): return (5.25 if d == 'TT' else G.DECK[d])*FT
def deep(d, a, b, y0, y1, t, rooms):
    """Deep cabin blocks at the ship's side as in the 1911 plans: short passages to the shell with an outer and an inner cabin on each side."""
    if t not in ('cab1', 'cab2', 'cab3', 'suite') or (y0 > -H) == (y1 < H) or b-a < 9.5 or (d, t) == ('C', 'cab1'): return False
    s = -1 if y0 <= -H else 1; lo = min(abs(y0), abs(y1)); w = lambda x: half(x, zfloor(d)+G.sheer((425-x)*FT)+1.0); hw = w((a+b)/2); dep = hw-lo
    if dep < (20.5 if t != 'suite' else 27): return False
    out = lo+(dep*.46 if t != 'suite' else 11); n = max(1, round((b-a)/(20 if t != 'cab3' else 18))); u = (b-a)/n; P = 3.1
    def add(t, x0, x1, p, q):
        e = q > 90; h = min(q, max(min(w(x0), w(x1)), max(w(x0), w(x1))*.5)); p, q = (round(p, 2), round(h, 2)); y = (p, q) if s > 0 else (-q, -p)
        rooms.append(dict(id=len(rooms), deck=d, type=t, x0=x0, x1=x1, y0=y[0], y1=y[1], hullP=e and s < 0, hullS=e and s > 0))
    for k in range(n):
        x = a+k*u; c = (u-P)/2 if u > 13.5 else 0; add('corr', x+c, x+c+P, lo, 99); inner = t if t != 'suite' else 'bath' if k % 3 else 'cab1'
        for p, q, i in ((x, x+c, 0), (x+c+P, x+u, 1)):
            if q-p > 4: add(t, p, q, out, 99); add(inner if i or t != 'suite' else 'cab1', p, q, lo, out)
    return True
def build():
    rooms = []
    for d in ORDER:
        for x0, x1, strips in DECKS[d]:
            for y0, y1, c in strips:
                items = []
                if isinstance(c, str): items = [(x0, x1, c)]
                else:
                    cur = x0
                    for a, b, t in sorted(c['r'])+[(x1, x1, None)]:
                        a, b = max(a, x0), min(b, x1)
                        if a-cur > .5 and deep(d, cur, a, y0, y1, c['d'], rooms): cur = a
                        if a-cur > .5: k = max(1, round((a-cur)/c['n'])); items += [(cur+(a-cur)*i/k, cur+(a-cur)*(i+1)/k, c['d']) for i in range(k)]
                        if t: items.append((a, b, t))
                        cur = max(cur, b)
                for a, b, t in items:
                    if t is None: continue                        # open to the room below
                    zm = zfloor(d)+G.sheer((425-(a+b)/2)*FT)+1.0; hw = min(half(a, zm), half(b, zm)) if d not in ('BOAT', 'A') else 46.25
                    hw = max(hw, max(half(a, zm), half(b, zm))*.5)
                    p, q = max(y0, -hw), min(y1, hw)
                    if q-p < 3: continue                          # squeezed out by the shell
                    rooms.append(dict(id=len(rooms), deck=d, type=t, x0=a, x1=b, y0=round(p, 2), y1=round(q, 2), hullP=y0 <= -H, hullS=y1 >= H))
    return rooms
def bulk_at(x, d):
    for k, v in BULK.items():
        if abs(v-x) < .6 and (ORDER.index(d) < ORDER.index('E') or (d == 'E' and k in 'ABKLMNOP')): return k
def doors(rooms):
    out, by = [], defaultdict(list)
    for r in rooms: by[r['deck']].append(r)
    rank = lambda t: 0 if t in ('corr', 'scotland_road') else 1 if 'hall' in t or 'stair' in t else 2 if t in ('deck', 'promenade2') else 3
    for d, rs in by.items():
        adj = defaultdict(list)
        for i, a in enumerate(rs):
            for b in rs[i+1:]:
                if a['type'] in SOLID or b['type'] in SOLID: continue
                for p, q in ((a, b), (b, a)):
                    ov = lambda u, v: (max(p[u], q[u]), min(p[v], q[v]))
                    if abs(p['x1']-q['x0']) < .05: lo, hi = ov('y0', 'y1'); ax = 'x'; at = p['x1']
                    elif abs(p['y1']-q['y0']) < .05: lo, hi = ov('x0', 'x1'); ax = 'y'; at = p['y1']
                    else: continue
                    if hi-lo >= 2.7: adj[a['id']].append((b, ax, at, lo, hi)); adj[b['id']].append((a, ax, at, lo, hi))
                    break
        done = set()
        def add(a, b, ax, at, lo, hi):
            key = (min(a['id'], b['id']), max(a['id'], b['id']))
            if key in done: return
            bk = bulk_at(at, d) if ax == 'x' else None
            if bk and 'firemens_tunnel' not in (a['type'], b['type']) and (bk in 'AB' or {a['type'], b['type']} & {'cargo', 'mail_room', 'baggage'}): return   # solid bulkhead: A, B and the holds had no doors
            if bk and 'firemens_tunnel' in (a['type'], b['type']) and 'cargo' in (a['type'], b['type']): return
            done.add(key); small = a['type'] in SMALL or b['type'] in SMALL; n = 1 if small or hi-lo < 24 else 2
            for k in range(n):
                c = lo+(hi-lo)*(k+.5)/n if not bk else 0 if bk == 'E' and d == 'TT' else min(max(8, lo+1.6), hi-1.6)
                w = 2.4 if small else 3.2 if hi-lo < 8 or bk else 5.0; same = a['type'] == b['type'] and not small and not bk or {a['type'], b['type']} <= {'corr', 'scotland_road'} and not bk
                out.append(dict(a=a['id'], b=b['id'], deck=d, axis=ax, x=at if ax == 'x' else c, y=c if ax == 'x' else at, w=round(min(w, hi-lo-.4) if not same else hi-lo-.4, 2), kind='wtd' if bk else 'open' if same else 'door', bulkhead=bk))
                if bk or same: break
        for r in rs:
            if r['type'] in SMALL:
                c = [n for n in adj[r['id']] if n[0]['type'] not in SMALL and n[0]['type'] != 'private_promenade'] or adj[r['id']]
                if r['type'] == 'chart_room': [add(r, *n) for n in c if n[0]['type'] == 'corr']
                if c: add(r, *min(c, key=lambda n: (-1 if n[0]['type'] == 'wheelhouse' and r['type'].endswith('_room') else rank(n[0]['type']), bulk_at(n[2], d) is not None and n[1] == 'x', -(n[4]-n[3]))))
            else:
                for n in adj[r['id']]:
                    if n[0]['type'] not in SMALL: add(r, *n)
                if r['type'] == 'private_promenade':
                    for n in adj[r['id']]: add(r, *n)
    return out
def clear_doors(out, q):
    """Slides doors that open onto the side of a staircase along their wall; drops them where no free place exists and the way round stays open."""
    od = ['TT', 'O', 'G', 'F', 'E', 'D', 'C', 'B', 'A', 'BOAT']; moved = 0; drop = []
    def hit(e, c, w):
        n, o = (.7 if w <= 1.2 else 1.35), w/2+.05                    # room for the leaves of double doors as well
        bx = (e['x']-n, c-o, e['x']+n, c+o) if e['axis'] == 'x' else (c-o, e['y']-n, c+o, e['y']+n)
        return any(od.index(s['lo']) <= od.index(e['deck']) <= od.index(s['hi']) and bx[0] < s['x1'] and bx[2] > s['x0'] and bx[1] < s['y1'] and bx[3] > s['y0'] for s in out['stairs'])
    for e in out['doors']:
        v = 'y' if e['axis'] == 'x' else 'x'; w = min(e['w'], .8)
        if e['kind'] == 'open' and any(not hit(e, e[v]+t*(e['w']-.8)/2, .8) for t in np.linspace(-1, 1, 9)): continue
        if not hit(e, e[v], e['w']): continue
        a, b = q[e['a']], q[e['b']]; lo, hi = max(a[v+'0'], b[v+'0'])+e['w']/2+.15, min(a[v+'1'], b[v+'1'])-e['w']/2-.15
        same = [f for f in out['doors'] if f is not e and f['deck'] == e['deck'] and f['axis'] == e['axis'] and abs(f['x' if v == 'y' else 'y']-e['x' if v == 'y' else 'y']) < .1]
        C = [c for c in np.arange(lo, hi, .1) if not hit(e, c, e['w']) and all(abs(f[v]-c) > (f['w']+e['w'])/2+.15 for f in same)]
        if not C and e['w'] > .8:                          # a narrower door may fit beside the stairs
            lo, hi = max(a[v+'0'], b[v+'0'])+.5, min(a[v+'1'], b[v+'1'])-.5; C = [c for c in np.arange(lo, hi, .1) if not hit(e, c, .8) and all(abs(f[v]-c) > (f['w']+.8)/2+.15 for f in same)]
            if C: e['w'] = .8
        if C: e[v] = round(float(min(C, key=lambda c: abs(c-e[v]))), 3); moved += 1
        else: drop.append(e)
    def parts(D):
        up = {}
        def f(i):
            while up.setdefault(i, i) != i: i = up[i]
            return i
        for x in D+out['stairs']: up[f(x['a'])] = f(x['b'])
        return len({f(i) for i in list(up)}), len(up)
    apart = 0                                                          # two doors around one corner: leaves would swing into each other
    for e in out['doors']:
        for f in out['doors']:
            if f is e or f['deck'] != e['deck'] or f['axis'] == e['axis'] or e['kind'] == 'open' or f['kind'] == 'open' or np.hypot(e['x']-f['x'], e['y']-f['y']) > (e['w']+f['w'])/2+.35: continue
            v = 'y' if e['axis'] == 'x' else 'x'; a, b = q[e['a']], q[e['b']]; lo, hi = max(a[v+'0'], b[v+'0'])+e['w']/2+.15, min(a[v+'1'], b[v+'1'])-e['w']/2-.15; u = 'x' if v == 'y' else 'y'
            C = [c for c in np.arange(lo, hi, .1) if not hit(e, c, e['w']) and all(g is e or g['deck'] != e['deck'] or np.hypot(g[v]-c, g[u]-e[u]) > (g['w']+e['w'])/2+.36 for g in out['doors'])]
            if C: e[v] = round(float(min(C, key=lambda c: abs(c-e[v]))), 3); apart += 1
            elif e not in drop and f not in drop: drop.append(min((e, f), key=lambda k: k['w']))
    print('doors moved apart', apart)
    kept = []
    for e in drop:
        rest = [f for f in out['doors'] if f is not e]
        if parts(rest) == parts(out['doors']): out['doors'] = rest
        else: kept.append((e['deck'], q[e['a']]['type'], q[e['b']]['type'], e['x'], e['y']))
    print('doors at stairs: moved', moved, 'dropped', len(drop)-len(kept), 'still blocked', kept)
def host(rooms, d, x, y): return next((r for r in rooms if r['deck'] == d and r['x0'] <= x <= r['x1'] and r['y0'] <= y <= r['y1']), None)
def stairs(rooms):
    res, bad = [], []
    for n, x0, x1, y0, y1, ds, k in STAIRS:
        for lo, hi in zip(ds, ds[1:]):
            h = []
            for d in (lo, hi):
                r = host(rooms, d, (x0+x1)/2 if not k.startswith('edge') or d == lo else x0-1 if k == 'edge_f' else x1+1, (y0+y1)/2)
                if r is None or r['type'] in SOLID: bad.append(f"{n}@{d}: {r['type'] if r else 'no room'}"); r = None
                elif 'out' not in k and 'edge' not in k and (x0 < r['x0']-.1 or x1 > r['x1']+.1 or y0 < r['y0']-.1 or y1 > r['y1']+.1): bad.append(f"{n}@{d} sticks out of {r['type']} {r['x0']:.0f}-{r['x1']:.0f} y {r['y0']}..{r['y1']}")
                h.append(r)
            if all(h): res.append(dict(name=n, kind=k, x0=x0, x1=x1, y0=y0, y1=y1, lo=lo, hi=hi, a=h[0]['id'], b=h[1]['id']))
    return res, bad
def simnode(r, names):
    x = (425-(r['x0']+r['x1'])/2)*FT; d = {'TT': 'L', 'O': 'L'}.get(r['deck'], r['deck']); best = None
    if r['deck'] in ('BOAT', 'A') or r['type'] in ('deck', 'well_deck', 'bridge', 'roof', 'promenade2'): return 'SEA'
    for (n, a, b) in names:
        if n.endswith('_'+d) and a <= x <= b: best = n
    if best is None and d == 'G': best = next((n for n, a, b in names if n.endswith('_L') and a <= x <= b), None)
    return best
if __name__ == '__main__':
    R = build(); D = doors(R); g_, c_ = (next(r for r in R if r['type'] == t) for t in ('squash_gallery', 'squash_court')); D.append(dict(a=g_['id'], b=c_['id'], deck='F', axis='x', x=163, y=0, w=19., kind='open', bulkhead=None)); TY = {r['id']: r['type'] for r in R}
    for e in D:                                                        # the outer way from the bridge to the boats passes clear of the foremost davits
        if {TY[e['a']], TY[e['b']]} == {'bridge', 'deck'} and abs(e['y']) > 34: e['y'] = float(np.sign(e['y'])*31.)
    T, bad = stairs(R); err = list(bad); area = 0
    for i, a in enumerate(R):
        for b in R[i+1:]:
            if a['deck'] == b['deck'] and min(a['x1'], b['x1'])-max(a['x0'], b['x0']) > .1 and min(a['y1'], b['y1'])-max(a['y0'], b['y0']) > .1: err.append(f"overlap {a['deck']} {a['type']}/{b['type']} at {a['x0']:.0f}")
    g = defaultdict(set)
    for e in D+T: g[e['a']].add(e['b']); g[e['b']].add(e['a'])
    start = next(r['id'] for r in R if r['deck'] == 'BOAT' and r['type'] == 'deck'); seen, q = {start}, deque([start])
    while q:
        for v in g[q.popleft()]-seen: seen.add(v); q.append(v)
    lost = [r for r in R if r['id'] not in seen and r['type'] not in SOLID]
    names = [(p[1], float(p[2]), float(p[3])) for p in (l.split() for l in (ROOT/'Data/ship.txt').read_text().splitlines()) if p[0] == 'node']
    m = lambda x: round((425-x)*FT, 3)
    for r in R: r['node'] = simnode(r, names)
    nonode = [r for r in R if r['node'] is None and r['type'] not in SOLID]
    out = dict(units='m, x forward from amidships, y starboard, z from keel', decks={d: round(zfloor(d), 3) for d in ORDER},
        rooms=[dict(id=r['id'], deck=r['deck'], type=r['type'], node=r['node'], x0=m(r['x1']), x1=m(r['x0']), y0=round(r['y0']*FT, 3), y1=round(r['y1']*FT, 3), hullP=r['hullP'], hullS=r['hullS'], ceil=TALL.get(r['type']) or (ORDER[ORDER.index(r['deck'])+1] if r['deck'] != 'BOAT' else None)) for r in R],
        doors=[dict(a=e['a'], b=e['b'], deck=e['deck'], axis=e['axis'], x=m(e['x']), y=round(e['y']*FT, 3), w=round(e['w']*FT, 3), kind=e['kind'], bulkhead=e['bulkhead']) for e in D],
        stairs=[dict(name=s['name'], kind=s['kind'], lo=s['lo'], hi=s['hi'], a=s['a'], b=s['b'], x0=m(s['x1']), x1=m(s['x0']), y0=round(s['y0']*FT, 3), y1=round(s['y1']*FT, 3)) for s in T])
    q = {r['id']: r for r in out['rooms']}                              # leave .75 m of standing room before the first and behind the last step, same for a whole stack
    for n in {s['name'] for s in out['stairs'] if s['kind'] in ('stair', 'grand', 'stair_out', 'spiral')}:
        K = [s for s in out['stairs'] if s['name'] == n]; x0, x1 = K[0]['x0'], K[0]['x1']; straight = K[0]['kind'] == 'stair_out' or (K[0]['kind'] == 'stair' and K[0]['y1']-K[0]['y0'] <= 1.7)
        a = max([x0]+[q[s[e]]['x0']+.75 for s in K for e in (('a',) if straight else ('a', 'b'))]); b = min([x1]+([q[s['b']]['x1']-.75 for s in K] if straight else []))
        if (a, b) != (x0, x1): print(f'stair {n}: {x0:.2f}..{x1:.2f} -> {a:.2f}..{b:.2f}')
        for s in K: s['x0'], s['x1'] = round(a, 3), round(b, 3)
    clear_doors(out, q)
    (ROOT/'Data/rooms.json').write_text(json.dumps(out, separators=(',', ':')))
    cnt = defaultdict(int)
    for r in R: cnt[r['type']] += 1
    print(len(R), 'rooms', len(D), 'doors', len(T), 'stair flights;', {k: cnt[k] for k in ('cab1', 'suite', 'cab2', 'cab3')})
    print('errors', len(err), *err[:25], sep='\n  '); print('unreachable', len(lost), *[f"{r['deck']} {r['type']} {r['x0']:.0f}-{r['x1']:.0f} y{r['y0']:.0f}..{r['y1']:.0f}" for r in lost[:25]], sep='\n  '); print('without sim node', len(nonode), sorted({(r['deck'], r['type']) for r in nonode})[:12])
    if len(sys.argv) > 1:
        from PIL import Image, ImageDraw
        s, rowh = 2.2, 215; im = Image.new('RGB', (int(900*s), rowh*len(ORDER)), 'white'); dr = ImageDraw.Draw(im); col = {'corr': '#ffd', 'scotland_road': '#fd8', 'casing': '#555', 'machinery_void': '#777', 'roof': '#999', 'hatch': '#a96', 'deck': '#cba', 'well_deck': '#cba', 'cab1': '#cfe0ff', 'suite': '#9bf', 'cab2': '#cfc', 'cab3': '#fcc', 'crew': '#ddd'}
        X = lambda x: (885-x)*s
        for i, d in enumerate(reversed(ORDER)):
            Yc = rowh*i+rowh/2; Yf = lambda y: Yc+y*s; dr.text((4, rowh*i+4), d, fill='black')
            for r in R:
                if r['deck'] == d: dr.rectangle([X(r['x1']), Yf(r['y0']), X(r['x0']), Yf(r['y1'])], fill=col.get(r['type'], '#eef'), outline='black'); (r['x1']-r['x0'] > 30 and r['y1']-r['y0'] > 12) and dr.text((X(r['x1'])+3, Yf(r['y0'])+2), r['type'][:16], fill='black')
            for e in D:
                if e['deck'] == d: x, y = X(e['x']), Yf(e['y']); c = 'red' if e['kind'] == 'wtd' else 'green'; dr.ellipse([x-2, y-2, x+2, y+2], fill=c)
            for t in T:
                if d in (t['lo'], t['hi']): dr.rectangle([X(t['x1']), Yf(t['y0']), X(t['x0']), Yf(t['y1'])], outline='blue', width=2)
        im.save(sys.argv[1])
    sys.exit(1 if err or lost or nonode else 0)
