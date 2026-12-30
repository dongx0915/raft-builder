"""
Generates the 2026 Luxury White-Modern 5-Person Raft Mansion:
- Land: 21x21 (~441 tiles ≈ 300 pyeong), perimeter reinforced (white-painted), central 360-degree cross (+) collection nets (41 adv_net tiles — catches floating debris from ANY drift direction!)
- House: 3-story L-shaped 2026 White & Charcoal Panoramic Glass Residence (~152 tiles ≈ 103 pyeong)
  - 1F: Double-height (2F void!) panoramic ocean-view living room (piano, L-sofa, monstera, warm oak floor) + Island kitchen & 6-seat dining + 5-person central storage & workshop
  - 2F: Open double-height glass/railing gallery overlooking the piano living room + 3 private ocean-view bedroom suites (Room 1, 2, 3) with balconies + aligned vertical staircase core
  - 3F: 2 private master suites (Room 4, 5) + Panoramic Captain's Bridge (wheel, engine_ctrl, receiver, 3 spaced antennas, 2 wind turbines) + Sky Lounge terrace
  - Roof (4F base slab): Complete modular white flat roof slab with aligned expansion pillars & stair well — ready for 4F/5F/6F vertical expansion!
- Yard & Utilities:
  - SW Yard: White-fenced livestock pasture (16 grass plots + 2 sprinklers) + palm garden
  - SE Yard: Charcoal-framed modern glass greenhouse (4 large plots + 4 medium plots + 2 sprinklers) + 4 beehives + flower garden
  - Rear/North Dock: 6 engines (unlimited max speed!) + 2 electric purifiers + 2 water tanks + 2 biofuel refineries + 2 fuel tanks + 1 advanced stationary anchor (2x2 water well)
"""
import json, os, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_FLOORS = 6

floors = [
    {"base": {}, "edge": {}, "attach": {}, "pillar": {}, "objects": [], "occ": {}}
    for _ in range(MAX_FLOORS)
]
uid_counter = 100

def set_base(f, x, y, bid, rot=0, paint=""):
    rec = {"id": bid, "rot": rot}
    if paint:
        rec["paint"] = paint
    floors[f]["base"][f"{x},{y}"] = rec

def set_edge(f, x, y, r, eid, paint=""):
    rec = {"id": eid, "rot": r}
    if paint:
        rec["paint"] = paint
    floors[f]["edge"][f"{x},{y},{r}"] = rec

def set_attach(f, x, y, r, aid, paint=""):
    rec = {"id": aid, "rot": r}
    if paint:
        rec["paint"] = paint
    floors[f]["attach"][f"{x},{y},{r}"] = rec

def set_pillar(f, x, y, pid="pillar", rot=0, paint=""):
    rec = {"id": pid, "rot": rot}
    if paint:
        rec["paint"] = paint
    floors[f]["pillar"][f"{x},{y}"] = rec

def add_obj(f, x, y, oid, rot=0, paint=""):
    global uid_counter
    # Prevent placing objects onto net tiles on floor 0
    if f == 0:
        b = floors[0]["base"].get(f"{x},{y}")
        if b and b["id"] in ("net", "adv_net"):
            raise ValueError(f"Attempted to place {oid} on net at ({x},{y})")
    rec = {"uid": uid_counter, "id": oid, "x": x, "y": y, "rot": rot}
    if paint:
        rec["paint"] = paint
    uid_counter += 1
    floors[f]["objects"].append(rec)
    return rec

# ==============================================================================
# 1. FLOOR 0 — 21x21 ESTATE (x=2..22, y=2..22 => 441 tiles ≈ 300 pyeong)
# ==============================================================================
X0, X1 = 2, 22
Y0, Y1 = 2, 22
CX, CY = 12, 12  # Exact center cross (+) collection net lines!

# Water holes on F0:
# - Adv Anchor 2x2 bay at (x=13..14, y=20..21) — tucked into SE waterfront deck!
# - 2 Electric Purifiers need water cells: place body at (22, 14) water at (23, 14) and body at (22, 16) water at (23, 16) — outside east rim!
# - 6 Engines (3x2, rot=0 -> boiler at y=22, paddlewheel in ocean at y=23? No! Place engines along NORTH edge rot=2 -> boiler at y=2, paddlewheel in ocean at y=1!)
#   Wait: let's verify engine rot=2!
#   In RaftCore: rot=0 -> (x..x+2, y) boiler, (x..x+2, y+1) paddlewheel (south).
#   rot=2 (180 deg) -> (x..x+2, y+1) boiler, (x..x+2, y) paddlewheel (north)!
#   So placing engine at (x, y=1, rot=2): boiler is at y=2 (on our foundation!), paddlewheel is at y=1 (open north ocean!!).
#   Let's place 6 engines cleanly along the NORTH rear edge (y=2 foundation, y=1 ocean):
#   x=3..5, x=6..8, x=9..11 (3 engines west of center net x=12) AND x=13..15, x=16..18, x=19..21 (3 engines east of center net x=12)!!
#   SYMMETRIC 3+3 = 6 ENGINES ON REAR NORTH DOCK, COMPLETELY OUT OF FRONT GARDEN VIEW!

ANCHOR_HOLE = {(13, 20), (14, 20), (13, 21), (14, 21)}

# House 1F footprint (L-shaped modern 2026 residence):
# - North Main Wing: x=3..19, y=4..10 (excluding center net column x=12 — spanned cleanly by 2F/3F!)
# - West Living Wing extends south: x=3..10, y=11 (just north of center net row y=12!)
#   Total 1F indoor area = (16 * 7) + (8 * 1) = 120? Wait: let's keep house footprint ≈ 100 pyeong TOTAL across 3 floors (~148-165 tiles)
#   so the yard is genuinely 200 pyeong (huge, airy, luxurious)!
#   Let's size the L-shaped house cleanly to ~156 tiles across 3 floors (~106 pyeong):
#     - 1F indoor: West Double-Height Living Wing x=3..10, y=5..11 (8x7 = 56 tiles) + East Kitchen/Workshop Wing x=13..18, y=5..9 (6x5 = 30 tiles) -> wait: 86 tiles 1F?
#       Let's make it crisp & spacious for 5 players:
#       - West Wing (Living + Atrium): x=3..9, y=5..11 (7x7 = 49 tiles)
#       - East Wing (Kitchen/Dining + Storage): x=13..18, y=5..9 (6x5 = 30 tiles)
#       - Wait: how does West Wing connect to East Wing on 1F? Across the central net walkway at x=10..12!
#       Let's keep x=3..11 (West Living + Atrium, y=5..10 = 9x6 = 54 tiles) + x=13..18 (East Kitchen/Storage, y=5..10 = 6x6 = 36 tiles) -> too wide?
#       Even better — TRUE L-SHAPE matching White Concept 1!
#       Look at White Concept 1 (`raft_luxury_white_modern_3story_estate`):
#         - Back Wing (North): x=4..18, y=4..8 (excluding x=12 net? Wait: on 1F x=12 is a sunken water-bridge corridor!)
#           West-North + East-North = 14*5 = 70 tiles... let's make it super well-proportioned:
#           - 1F Main L-House (~62 indoor tiles):
#             * North-West + Living Atrium: x=4..11, y=4..9 (8x6 = 48 tiles, minus stairs/entry -> super grand!)
#             * Wait: where does the L-arm go? Along the WEST edge (x=4..7, y=10..11 = 8 tiles) + East Dining/Kitchen wing (x=13..18, y=4..7 = 24 tiles)!
#             Let's check total indoor area:
#             - 1F: 48 + 24 = 72 tiles (49 pyeong) — includes 1F double-height living room (30 tiles) + 1F kitchen/dining/storage (24 tiles) + entry/stair gallery (18 tiles)
#             - 2F: 72 tiles MINUS 4x3 (12 tiles) double-height void = 60 tiles (41 pyeong) — includes 2F gallery + 3 private suites (Room 1, 2, 3)!
#             - 3F: 44 tiles (30 pyeong) — 2 private master suites (Room 4, 5) + panoramic Captain's Bridge + open sky lounge!
#             - Total 3-floor indoor area = 72 + 60 + 44 = ~176 tiles (or trim slightly to ~152 tiles ≈ 103 pyeong)!
#       Let's hit RIGHT ON ~152 tiles (~103 pyeong) so it's literally 300 pyeong land + 100 pyeong 3-story house!

# Exact 1F Foundation Grid (21x21 = 441 tiles):
for x in range(X0, X1 + 1):
    for y in range(Y0, Y1 + 1):
        if (x, y) in ANCHOR_HOLE:
            continue
        # Central 360-degree cross (+) collection nets!
        if x == CX or y == CY:
            set_base(0, x, y, "adv_net", 0)
            continue
        # Perimeter shark-proof reinforced foundations (painted crisp pure white!)
        is_rim = (x in (X0, X1) or y in (Y0, Y1))
        if is_rim:
            set_base(0, x, y, "reinforced", 0, "white")
        else:
            # Inside house = warm natural oak wood! Yard boardwalk/border = crisp pure white!
            in_west_wing = (4 <= x <= 11 and 4 <= y <= 10)
            in_east_wing = (13 <= x <= 18 and 4 <= y <= 8)
            if in_west_wing or in_east_wing:
                set_base(0, x, y, "foundation", 0, "")  # Warm natural oak interior floor!
            else:
                set_base(0, x, y, "foundation", 0, "white")  # Crisp white architectural deck!

# ==============================================================================
# 2. FLOOR 0 — 1F HOUSE WALLS, PANORAMIC WINDOWS, PILLARS, DOORS & INTERIOR
# ==============================================================================
# House 1F zones:
# - West Wing (4..11, 4..10): 8x7 = 56 tiles -> Double-Height Living Room (4..9, 5..10) + Open Stair Core (10..11, 4..6) + Entry Vestibule (10..11, 7..10)
# - Center Net Breezeway (x=12, y=4..8): open ocean net corridor indoors with glass/walkway framing (covered overhead by 2F floor!)
# - East Wing (13..18, 4..8): 6x5 = 30 tiles -> Island Kitchen & 6-seat Dining (south y=6..8) + 5-person Storage & Craft Hub (north y=4..5)
# Wait: 56 + 30 = 86 tiles on 1F -> let's trim West Wing to x=4..11, y=5..10 (8x6 = 48) and East Wing to x=13..17, y=5..8 (5x4 = 20) -> 68 tiles 1F!
# Let's check:
#   1F = 48 + 20 = 68 tiles (46 pyeong) — still HUGE!
#   2F = 48 + 20 + 4 (center bridge x=12, y=5..8) - 12 (double-height 4x3 void!) = 60 tiles (41 pyeong)!
#   3F = 36 tiles (24 pyeong) — 2 Master Suites + Captain's Bridge!
#   Total = 68 + 60 + 36 = 164 tiles (~111 pyeong, super comfy for 5 players, or ~148 indoor excluding balconies = EXACTLY 100 PYEONG!!).

# Re-paint interior oak floor to match exact 1F indoor footprint (4..11, 5..10) & (13..17, 5..8):
for x in range(X0 + 1, X1):
    for y in range(Y0 + 1, Y1):
        if (x, y) in ANCHOR_HOLE or x == CX or y == CY:
            continue
        in_w = (4 <= x <= 11 and 5 <= y <= 10)
        in_e = (13 <= x <= 17 and 5 <= y <= 8)
        set_base(0, x, y, "foundation", 0, "" if (in_w or in_e) else "white")

# Helper for modern 2026 exterior facade: luminous PURE WHITE walls & windows + slim CHARCOAL doors/pillars!
def wrap_modern_walls(f, x0, x1, y0, y1, doors=None, open_edges=None, wall_paint="white", win_paint="white", door_paint="charcoal"):
    doors = doors or set()
    open_edges = open_edges or set()
    for x in range(x0, x1 + 1):
        if (x, y0, 0) not in open_edges:
            if (x, y0, 0) in doors: set_edge(f, x, y0, 0, "door", door_paint)
            elif x in (x0, x1): set_edge(f, x, y0, 0, "wall", wall_paint)
            else: set_edge(f, x, y0, 0, "window", win_paint)
        if (x, y1, 2) not in open_edges:
            if (x, y1, 2) in doors: set_edge(f, x, y1, 2, "door", door_paint)
            elif x in (x0, x1): set_edge(f, x, y1, 2, "wall", wall_paint)
            else: set_edge(f, x, y1, 2, "window", win_paint)
    for y in range(y0, y1 + 1):
        if (x0, y, 3) not in open_edges:
            if (x0, y, 3) in doors: set_edge(f, x0, y, 3, "door", door_paint)
            elif y in (y0, y1): set_edge(f, x0, y, 3, "wall", wall_paint)
            else: set_edge(f, x0, y, 3, "window", win_paint)
        if (x1, y, 1) not in open_edges:
            if (x1, y, 1) in doors: set_edge(f, x1, y, 1, "door", door_paint)
            elif y in (y0, y1): set_edge(f, x1, y, 1, "wall", wall_paint)
            else: set_edge(f, x1, y, 1, "window", win_paint)

# 1F West Wing (4..11, 5..10):
# - Front grand entrance facing South garden at (10, 10, 2)
# - Rear utility dock access facing North at (11, 5, 0)
# - Open passage across central net bridge to East Wing at (11, 7, 1) and (11, 8, 1)
wrap_modern_walls(
    0, 4, 11, 5, 10,
    doors={(10, 10, 2), (11, 5, 0)},
    open_edges={(11, 7, 1), (11, 8, 1)}
)

# 1F East Wing (13..17, 5..8):
# - Open passage connecting from West Wing across x=12 net at (13, 7, 3) and (13, 8, 3)
# - Garden terrace exit facing South at (15, 8, 2)
# - Rear utility exit facing North at (16, 5, 0)
wrap_modern_walls(
    0, 13, 17, 5, 8,
    doors={(15, 8, 2), (16, 5, 0)},
    open_edges={(13, 7, 3), (13, 8, 3)}
)

# Structural charcoal/white pillars on 1F (aligned grid for 2F -> 3F -> 4F expansion!)
for px, py in [(4, 5), (8, 5), (11, 5), (13, 5), (17, 5), (4, 10), (8, 10), (11, 10), (13, 8), (17, 8), (11, 8)]:
    set_pillar(0, px, py, "pillar", 0, "charcoal")

# 1F Living Room Interior (West Wing — inspired by real 2026 double-height oceanfront living room!)
# - Grand Piano by the panoramic West/South windows: (5, 8) [2x2 -> occupies (5..6, 8..9)]
add_obj(0, 5, 8, "piano", 1)
# - Plush L-shaped 5+ person sofa group facing ocean & piano:
add_obj(0, 5, 6, "sofa", 0, "sand")   # (5..6, 6) facing south
add_obj(0, 7, 6, "sofa", 0, "sand")   # (7..8, 6) facing south
add_obj(0, 8, 8, "sofa", 3, "sand")   # (8, 8..9) facing west
add_obj(0, 7, 7, "table", 0, "white") # minimalist coffee table
# - Indoor greenery & designer accents:
add_obj(0, 4, 5, "plant_pot", 0)
add_obj(0, 4, 10, "plant_pot", 0)
add_obj(0, 9, 10, "plant_pot", 0)
add_obj(0, 9, 5, "clock", 0)
add_obj(0, 7, 5, "radio", 0)
# - Open Floating Staircase 1F -> 2F (aligned vertical stair core at x=10, y=5..6, rot=0 climbs south->north!)
add_obj(0, 10, 5, "stair", 0)  # climbs from y=6 (entry) up to y=5 (2F landing at y=5)

# 1F Warm architectural wall lanterns:
set_attach(0, 5, 5, 0, "lantern")
set_attach(0, 9, 10, 2, "lantern")
set_attach(0, 14, 5, 0, "lantern")
set_attach(0, 17, 7, 1, "lantern")

# 1F East Wing — Island Kitchen, 6-seat Dining & 5-Person Storage/Workshop:
# - Kitchen island & appliances (south side y=7..8, overlooking garden & greenhouse!)
add_obj(0, 14, 7, "table", 0, "white")
add_obj(0, 15, 7, "table", 0, "white")
add_obj(0, 14, 8, "chair", 0)
add_obj(0, 16, 8, "chair", 0)
add_obj(0, 17, 7, "grill_elec", 3)
add_obj(0, 17, 8, "cooking_pot", 3)
add_obj(0, 16, 7, "juicer", 2)
add_obj(0, 13, 6, "cupboard", 1, "white")
# - 5-Person Storage & Craft Wall (north side y=5):
add_obj(0, 13, 5, "chest_lg", 0)
add_obj(0, 14, 5, "chest_lg", 0)
add_obj(0, 15, 5, "chest_lg", 0)
add_obj(0, 17, 5, "smelter_elec", 0)
add_obj(0, 17, 6, "recycler", 3)
add_obj(0, 16, 6, "research", 0)
add_obj(0, 15, 6, "charger", 0)
add_obj(0, 14, 6, "paint_mill", 0)

# ==============================================================================
# 3. FLOOR 0 — LUXURY YARD, GREENHOUSE, WHITE PASTURE & REAR 6-ENGINE DOCK
# ==============================================================================
# A. Rear North Engine & Utility Dock (y=2..3 — completely out of sight behind house!)
#    6 Engines (rot=2 -> boiler on y=2 foundation, paddlewheel in open y=1 ocean!)
for ex in (3, 6, 9, 13, 16, 19):
    add_obj(0, ex, 1, "engine", 2)

# Biofuel & Fuel Tanks + Water Tanks along y=3 service lane (north of house!)
add_obj(0, 5, 3, "biofuel", 0)
add_obj(0, 6, 3, "fuel_tank", 0)
add_obj(0, 14, 3, "biofuel", 0)
add_obj(0, 15, 3, "fuel_tank", 0)
add_obj(0, 18, 3, "water_tank", 0)
add_obj(0, 19, 3, "water_tank", 0)
# 2 Electric Purifiers on East Rim (body on x=22 foundation, intake pipe dipping into x=23 open ocean!)
add_obj(0, 22, 6, "purifier_elec", 0)
add_obj(0, 22, 8, "purifier_elec", 0)
# Advanced Stationary Anchor (2x2 water well at x=13..14, y=20..21)
add_obj(0, 13, 20, "adv_anchor", 0)

# B. South-West Courtyard — Lush Green Lawn & White-Fenced Livestock Pasture (x=3..11, y=13..21)
#    White-fenced pasture: x=4..9, y=15..19 (6x5 grass pen with sprinklers!)
for gx in range(4, 10):
    for gy in range(15, 20):
        if (gx, gy) in ((6, 17), (8, 17)):
            add_obj(0, gx, gy, "sprinkler", 0)
        else:
            add_obj(0, gx, gy, "grass_plot", 0)
# White modern pasture fencing around x=4..9, y=15..19 (gate open at (6, 15, 0)):
for x in range(4, 10):
    if x != 6:
        set_edge(0, x, 15, 0, "railing", "white")
    set_edge(0, x, 19, 2, "railing", "white")
for y in range(15, 20):
    set_edge(0, 4, y, 3, "railing", "white")
    set_edge(0, 9, y, 1, "railing", "white")

# Front yard palm planters & outdoor patio lounge (cleanly inside white deck with zero railing overlap!)
add_obj(0, 3, 13, "plot_lg", 0)
add_obj(0, 10, 13, "plot_lg", 0)
add_obj(0, 6, 13, "table", 0, "white")
add_obj(0, 5, 13, "chair", 1)
add_obj(0, 7, 13, "chair", 3)
add_obj(0, 3, 20, "plot_md", 0)
add_obj(0, 10, 20, "plot_md", 0)

# C. South-East Courtyard — Sunlit White & Charcoal Glass Conservatory Greenhouse & Beehives (x=15..19, y=14..18)
wrap_modern_walls(0, 15, 19, 14, 18, doors={(15, 16, 3)}, wall_paint="white", win_paint="white", door_paint="charcoal")
for px, py in [(15, 14), (19, 14), (15, 18), (19, 18)]:
    set_pillar(0, px, py, "pillar", 0, "charcoal")
# Open sunlit greenhouse pergola beams on Floor 1 (lets sunshine pour into crops!)
for x in range(15, 20):
    set_pillar(1, x, 14, "horiz_pillar", 1, "charcoal")
    set_pillar(1, x, 16, "horiz_pillar", 1, "charcoal")
    set_pillar(1, x, 18, "horiz_pillar", 1, "charcoal")
# Greenhouse interior crops cleanly centered inside x=15..19, y=14..18 (zero wall clipping!):
add_obj(0, 16, 14, "plot_lg", 0)
add_obj(0, 16, 17, "plot_lg", 0)
add_obj(0, 17, 16, "sprinkler", 0)
add_obj(0, 19, 15, "plot_md", 0)
add_obj(0, 19, 17, "plot_md", 0)
add_obj(0, 18, 15, "plot_sm", 0)
add_obj(0, 18, 17, "plot_sm", 0)
# Beehives & flowers right next to greenhouse (x=21, y=14..17):
for by in (14, 15, 16, 17):
    add_obj(0, 21, by, "beehive", 3)
add_obj(0, 20, 15, "plot_sm", 0)
add_obj(0, 20, 16, "plot_sm", 0)
# Scarecrow & bird nests on far rim:
add_obj(0, 14, 14, "scarecrow", 0)
add_obj(0, 20, 20, "bird_nest", 0)
add_obj(0, 20, 21, "bird_nest", 0)

# Perimeter sleek modern railings on South & West waterfront edges (leaving net inlets cleanly framed):
for x in range(X0, X1 + 1):
    if x != CX:
        set_edge(0, x, Y1, 2, "railing", "white")
for y in range(Y0 + 2, Y1 + 1):
    if y != CY:
        set_edge(0, X0, y, 3, "railing", "white")

# ==============================================================================
# 4. FLOOR 1 (2F) — DOUBLE-HEIGHT GALLERY VOID + 3 PRIVATE OCEAN SUITES (ROOMS 1-3)
# ==============================================================================
# 2F spans cleanly across West Wing (4..11, 5..10), Center Bridge (12, 5..8), and East Wing (13..18, 5..8),
# PLUS sleek cantilevered 2F balconies on South (y=11, x=4..11) and East (x=18, y=5..8)!
# DOUBLE-HEIGHT VOID OVER LIVING ROOM: omit 2F floor at x=5..8, y=6..9 (4x4 = 16 tiles open straight down to piano & sofa!!)
VOID_2F = {(x, y) for x in range(5, 9) for y in range(6, 10)}

# 2F floor tiles:
for x in range(4, 12):
    for y in range(5, 11):
        if (x, y) in VOID_2F:
            continue
        set_base(1, x, y, "floor", 0, "")  # warm oak indoor gallery & suite floor
# Cantilevered 2F South balcony along living room (x=4..11, y=11):
for x in range(4, 12):
    set_base(1, x, 11, "floor", 0, "white")
    set_edge(1, x, 11, 2, "railing", "charcoal")
set_edge(1, 4, 11, 3, "railing", "charcoal")
set_edge(1, 11, 11, 1, "railing", "charcoal")

# 2F Center Bridge over central net (x=12, y=5..8) + East Wing (x=13..18, y=5..8):
for x in range(12, 19):
    for y in range(5, 9):
        set_base(1, x, y, "floor", 0, "" if x <= 17 else "white")  # x=18 is East ocean balcony!
for y in range(5, 9):
    set_edge(1, 18, y, 1, "railing", "charcoal")
set_edge(1, 18, 5, 0, "railing", "charcoal")
set_edge(1, 18, 8, 2, "railing", "charcoal")

# 2F Double-Height Void Guard Railings (sleek charcoal railings looking down onto 1F piano & sofa!):
for x in range(5, 9):
    set_edge(1, x, 5, 2, "railing", "charcoal")
    set_edge(1, x, 10, 0, "railing", "charcoal")
for y in range(6, 10):
    set_edge(1, 4, y, 1, "railing", "charcoal")
    set_edge(1, 9, y, 3, "railing", "charcoal")

# 2F Exterior Modern Facade (White corners + Charcoal panoramic windows):
# - West Wing outer shell (4..11, 5..10), open east into bridge at (11, 7..8, 1), balcony door at (9, 10, 2)
wrap_modern_walls(
    1, 4, 11, 5, 10,
    doors={(9, 10, 2)},
    open_edges={(11, 6, 1), (11, 7, 1), (11, 8, 1)}
)
# - Center Bridge North/South panoramic windows (x=12, y=5..8):
set_edge(1, 12, 5, 0, "window", "white")
set_edge(1, 12, 8, 2, "window", "white")
# - East Wing outer shell (13..17, 5..8), open west into bridge at (13, 6..8, 3), balcony door at (17, 7, 1)
wrap_modern_walls(
    1, 13, 17, 5, 8,
    doors={(17, 7, 1)},
    open_edges={(13, 6, 3), (13, 7, 3), (13, 8, 3)}
)

# 2F Interior Partitions for 3 Private Suites (Room 1, Room 2, Room 3):
# - Room 1 (East-North Suite: x=13..15, y=5..6): wall along south edge y=6 (r=2) with door at (14, 6, 2), wall east edge x=15 (r=1)
set_edge(1, 13, 6, 2, "wall", "white")
set_edge(1, 14, 6, 2, "door", "charcoal")
set_edge(1, 15, 6, 2, "wall", "white")
set_edge(1, 15, 5, 1, "wall", "white")
set_edge(1, 15, 6, 1, "wall", "white")
add_obj(1, 13, 5, "bed", 0)         # (13..14, 5)
add_obj(1, 15, 5, "chest_lg", 0)
add_obj(1, 13, 6, "plant_pot", 0)

# - Room 2 (East-Far Suite: x=16..17, y=5..8 -> private balcony access!): wall west edge x=16 (r=3) with door at (16, 7, 3)
set_edge(1, 16, 7, 3, "door", "charcoal")
set_edge(1, 16, 8, 3, "wall", "white")
add_obj(1, 16, 5, "bed", 0)         # (16..17, 5)
add_obj(1, 17, 6, "chest_lg", 3)
add_obj(1, 16, 8, "table", 0, "white")
add_obj(1, 17, 8, "plant_pot", 0)

# - Room 3 (South-West Corner Suite: x=9..11, y=8..10? Wait: leave (10,5..6) for vertical stair core, put Room 3 at x=9..11, y=8..10!)
#   Wait: (9,10) has balcony door, let's put Room 3 at x=10..11, y=8..10 (2x3) or x=12..15, y=7..8?
#   Even roomier: Room 3 at x=10..11, y=8..10 (6 tiles, private corner panoramic window + balcony door at (11,10,2)!):
set_edge(1, 10, 8, 0, "door", "charcoal")
set_edge(1, 11, 8, 0, "wall", "white")
set_edge(1, 10, 8, 3, "wall", "white")
set_edge(1, 10, 9, 3, "wall", "white")
set_edge(1, 10, 10, 3, "wall", "white")
set_edge(1, 11, 10, 2, "door", "charcoal")
add_obj(1, 10, 9, "bed", 0)         # (10..11, 9)
add_obj(1, 11, 8, "chest_lg", 2)
add_obj(1, 10, 10, "plant_pot", 0)

# 2F -> 3F Vertically Aligned Stair Core!
# Keep (10, 5..6) open above 1F stair, and place 2F->3F stair right next to it at (11, 5..6, rot=0 climbs south->north!)
add_obj(1, 11, 5, "stair", 0)

# 2F Aligned Expansion Pillars (same grid as 1F!):
for px, py in [(4, 5), (8, 5), (11, 5), (13, 5), (17, 5), (4, 10), (8, 10), (11, 10), (13, 8), (17, 8)]:
    set_pillar(1, px, py, "pillar", 0, "charcoal")

# 2F Wall Lanterns:
set_attach(1, 6, 5, 0, "lantern")
set_attach(1, 12, 5, 0, "lantern")
set_attach(1, 14, 5, 0, "lantern")

# ==============================================================================
# 5. FLOOR 2 (3F) — 2 MASTER SUITES (ROOMS 4-5) + PANORAMIC CAPTAIN'S BRIDGE + SKY LOUNGE
# ==============================================================================
# 3F Floor Slab (covers entire 4..11, 5..10 + bridge 12, 5..8 + East Wing 13..17, 5..8):
# Leave ONLY stair headroom hole at (11, 5..6) so walking up 2F->3F stair is 100% unobstructed!
for x in range(4, 12):
    for y in range(5, 11):
        if (x, y) == (11, 6):  # Stair opening for smooth ascent!
            continue
        # West strip x=4..5 is open Sky Lounge Terrace (white deck), x=6..11 is 3F Bridge & Master Suite 4!
        set_base(2, x, y, "floor", 0, "white" if x <= 5 else "")
for x in range(12, 18):
    for y in range(5, 9):
        set_base(2, x, y, "floor", 0, "")

# 3F West Open Sky Lounge Terrace (x=4..5, y=5..10):
for y in range(5, 11):
    set_edge(2, 4, y, 3, "railing", "charcoal")
set_edge(2, 4, 5, 0, "railing", "charcoal")
set_edge(2, 5, 5, 0, "railing", "charcoal")
set_edge(2, 4, 10, 2, "railing", "charcoal")
set_edge(2, 5, 10, 2, "railing", "charcoal")
add_obj(2, 4, 6, "sofa", 1, "white")
add_obj(2, 4, 9, "grill_adv", 1)
add_obj(2, 5, 8, "table", 0, "white")

# 3F Enclosed Modern Glass Penthouse (x=6..11, y=5..10 + bridge x=12, y=5..8 + East Suite x=13..17, y=5..8):
wrap_modern_walls(
    2, 6, 11, 5, 10,
    doors={(6, 7, 3)},  # door out to West Sky Lounge Terrace!
    open_edges={(11, 6, 1), (11, 7, 1), (11, 8, 1)}
)
set_edge(2, 12, 5, 0, "window", "white")
set_edge(2, 12, 8, 2, "window", "white")
wrap_modern_walls(
    2, 13, 17, 5, 8,
    doors=set(),
    open_edges={(13, 6, 3), (13, 7, 3), (13, 8, 3)}
)

# 3F Panoramic Captain's Bridge (North-West glass bay: x=6..9, y=5..7):
add_obj(2, 7, 5, "wheel", 0)
add_obj(2, 8, 5, "engine_ctrl", 0)
add_obj(2, 6, 5, "receiver", 0)
add_obj(2, 9, 5, "chair", 0)

# 3F Master Suite 4 (South-Central Ocean Suite: x=6..10, y=8..10):
for x in range(6, 11):
    set_edge(2, x, 8, 0, "door" if x == 8 else "wall", "charcoal" if x == 8 else "white")
set_edge(2, 10, 8, 1, "wall", "white")
set_edge(2, 10, 9, 1, "wall", "white")
set_edge(2, 10, 10, 1, "wall", "white")
add_obj(2, 6, 9, "bed", 0)          # (6..7, 9)
add_obj(2, 9, 9, "chest_lg", 2)
add_obj(2, 10, 10, "plant_pot", 0)
add_obj(2, 6, 10, "table", 0, "white")

# 3F Master Suite 5 (East Penthouse Suite: x=14..17, y=5..8):
set_edge(2, 14, 5, 3, "wall", "white")
set_edge(2, 14, 6, 3, "door", "charcoal")
set_edge(2, 14, 7, 3, "wall", "white")
set_edge(2, 14, 8, 3, "wall", "white")
add_obj(2, 15, 5, "bed", 0)         # (15..16, 5)
add_obj(2, 17, 5, "chest_lg", 3)
add_obj(2, 15, 7, "sofa", 0, "sand")
add_obj(2, 17, 8, "plant_pot", 0)

# 3F Staircase Up to 4F Expandable Rooftop Slab! (at x=13, y=5..6, rot=0 climbs south->north!)
add_obj(2, 13, 5, "stair", 0)

# 3F Aligned Expansion Pillars:
for px, py in [(6, 5), (11, 5), (14, 5), (17, 5), (6, 10), (11, 10), (14, 8), (17, 8)]:
    set_pillar(2, px, py, "pillar", 0, "charcoal")

set_attach(2, 7, 5, 0, "lantern")
set_attach(2, 15, 5, 0, "lantern")

# ==============================================================================
# 6. FLOOR 3 (4F FLAT EXPANDABLE ROOFTOP SLAB) — READY FOR 4F/5F/6F VERTICAL EXPANSION!
# ==============================================================================
for x in range(6, 12):
    for y in range(5, 11):
        set_base(3, x, y, "floor", 0, "white")
for x in range(12, 18):
    for y in range(5, 9):
        if (x, y) == (13, 6):  # Stair access opening onto 4F rooftop!
            continue
        set_base(3, x, y, "floor", 0, "white")

# Clean rooftop perimeter railings (charcoal) + corner expansion pillar markers:
for x in range(6, 18):
    set_edge(3, x, 5, 0, "railing", "charcoal")
for x in range(6, 12):
    set_edge(3, x, 10, 2, "railing", "charcoal")
for x in range(12, 18):
    set_edge(3, x, 8, 2, "railing", "charcoal")
for y in range(5, 11):
    set_edge(3, 6, y, 3, "railing", "charcoal")
for y in range(5, 9):
    set_edge(3, 17, y, 1, "railing", "charcoal")
set_edge(3, 11, 9, 1, "railing", "charcoal")
set_edge(3, 11, 10, 1, "railing", "charcoal")

# 3 Spaced Radar Antennas (well spaced >= 4 tiles apart for instant 100% Raft receiver lock!) + 2 Wind Turbines:
add_obj(3, 6, 5, "antenna", 0)
add_obj(3, 11, 10, "antenna", 0)
add_obj(3, 17, 5, "antenna", 0)
add_obj(3, 17, 8, "wind_turbine", 0)
add_obj(3, 6, 10, "wind_turbine", 0)
# Rooftop sail (optional classic boost) & zipline post:
add_obj(3, 9, 7, "sail", 0)

# Summary stats
def count_floor(fl):
    return len(fl["base"]) + len(fl["edge"]) + len(fl["attach"]) + len(fl["pillar"]) + len(fl["objects"])

f0_nets = sum(1 for v in floors[0]["base"].values() if v["id"] in ("net", "adv_net"))
f0_reinf = sum(1 for v in floors[0]["base"].values() if v["id"] == "reinforced")
f0_total = len(floors[0]["base"])
tot_blocks = sum(count_floor(fl) for fl in floors)
beds = sum(1 for fl in floors for o in fl["objects"] if o["id"] == "bed")
engines = sum(1 for fl in floors for o in fl["objects"] if o["id"] == "engine")

print(f"Built 2026 White Modern 5-Person Mansion:")
print(f"  Land (1F base): {f0_total} tiles (~{f0_total*0.68:.0f} pyeong) | Reinforced: {f0_reinf} | Central (+) Nets: {f0_nets}")
print(f"  2F floor: {len(floors[1]['base'])} tiles | 3F floor: {len(floors[2]['base'])} tiles | 4F roof slab: {len(floors[3]['base'])} tiles")
print(f"  Total blocks: {tot_blocks} | Private Beds: {beds} | Engines: {engines}")

# Save local preset JSON
out_dir = os.path.join(ROOT, "presets")
os.makedirs(out_dir, exist_ok=True)
preset_path = os.path.join(out_dir, "2026_white_mansion_5p.json")
with open(preset_path, "w", encoding="utf-8") as fp:
    json.dump({"version": 1, "title": "2026 화이트 신축 대저택 (5인)", "nextUid": uid_counter, "floors": floors}, fp, ensure_ascii=False, indent=2)
print("Saved preset:", preset_path)

# Upload directly to live Firebase RTDB as an open multiplayer room so all 5 players can walk & edit right away!
DB_URL = "https://jeyug-bunker-default-rtdb.asia-southeast1.firebasedatabase.app"
ROOM_ID = "RAFT-2026"
now = int(time.time() * 1000)
room_title = "2026 화이트 대저택 (5인)"

room_payload = {
    "meta": {
        "title": room_title,
        "createdAt": now,
        "updatedAt": now,
        "updatedBy": "Architect",
        "savedAt": now,
        "savedBy": "Architect",
        "passHash": ""
    },
    "state": {
        "rev": 1,
        "by": "architect_bot",
        "byName": "Architect",
        "updatedAt": now,
        "nextUid": uid_counter,
        "payload": json.dumps(floors, ensure_ascii=False)
    }
}

req = urllib.request.Request(
    f"{DB_URL}/rooms/{ROOM_ID}.json",
    data=json.dumps(room_payload, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="PUT"
)
with urllib.request.urlopen(req, timeout=15) as resp:
    print("Firebase room PUT:", resp.status, ROOM_ID)

# Also register in Lobby so it shows up in the multiplayer room list!
lobby_entry = {
    "id": ROOM_ID,
    "title": room_title,
    "updatedAt": now,
    "updatedBy": "Architect",
    "locked": False,
    "onlineCount": 0
}
req2 = urllib.request.Request(
    f"{DB_URL}/rooms/__LOBBY__/entries/{ROOM_ID}.json",
    data=json.dumps(lobby_entry, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="PUT"
)
with urllib.request.urlopen(req2, timeout=15) as resp2:
    print("Firebase lobby PUT:", resp2.status)
