"""
Generates the GRAND 2026 Luxury White-Modern 5-Person Raft Mansion (v2 — Spacious + Smooth Glass/Stucco + Expandable Tree Factory):
- Land: 27x25 (x=0..26, y=0..24 => 675 tiles ≈ 459 pyeong!)
  - Perimeter: 100 shark-proof white reinforced foundations (solid smooth slab)
  - Central 360-degree Cross (+) Collection Nets: 51 adv_net tiles along x=13 and y=13 (100% all-direction auto-farming!)
- House: Spacious 3-Story Smooth White Stucco & Panoramic Glass Residence (solid=True!)
  - 1F: Grand 11x9 Double-Height Glass Atrium Living Room (6x5 open void, grand piano, L-sofa, warm oak floor, floating oak staircase)
        + 10x8 Island Kitchen, 6-Seat Dining & 5-Person Grand Storage/Workshop
  - 2F: Wide 2-tile frameless glass gallery overlooking the living room + 3 generous 5x4 Private Ocean Suites (Rooms 1-3) + cantilevered glass balconies
  - 3F: 2 generous Master Suites (Rooms 4-5) + 7x5 Panoramic Glass Captain's Bridge + Grand West Sky Lounge BBQ Terrace
  - 4F Roof: Smooth white flat expandable roof slab with aligned column grid & open stair core (expandable up to 6F!)
- Expandable Tree Factory (SW Wing, x=1..12, y=14..23):
  - 9 Large Tree Plots (plot_lg, 2x2) in 3x3 modular grid with harvest aisles + 6 wood-storage large chests + OPEN WEST EDGE for infinite 3-tile modular expansion!
- SE Garden Courtyard (x=14..25, y=14..23):
  - Spacious White-Fenced Grass Pasture (22 grass plots + 2 sprinklers)
  - Sunlit Frameless Glass Conservatory Greenhouse (panoramic glass walls + pergola + crops + sprinkler + 4 beehives)
  - 2x2 Advanced Stationary Anchor bay
- Rear North Dock (y=0..1):
  - 6 Engines (unlimited max speed!) + 2 Electric Purifiers + Water/Fuel Tanks + 2 Biofuel Refineries
"""
import json, os, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_FLOORS = 6

floors = [
    {"base": {}, "edge": {}, "attach": {}, "pillar": {}, "objects": [], "occ": {}}
    for _ in range(MAX_FLOORS)
]
uid_counter = 100

def set_base(f, x, y, bid, rot=0, paint="", solid=True):
    rec = {"id": bid, "rot": rot}
    if paint: rec["paint"] = paint
    if solid and bid in ("foundation", "reinforced", "floor", "half_floor"):
        rec["solid"] = True
    floors[f]["base"][f"{x},{y}"] = rec

def set_edge(f, x, y, r, eid, paint="", solid=True):
    rec = {"id": eid, "rot": r}
    if paint: rec["paint"] = paint
    if solid and eid in ("wall", "half_wall", "window", "door", "railing"):
        rec["solid"] = True
    floors[f]["edge"][f"{x},{y},{r}"] = rec

def set_attach(f, x, y, r, aid, paint=""):
    rec = {"id": aid, "rot": r}
    if paint: rec["paint"] = paint
    floors[f]["attach"][f"{x},{y},{r}"] = rec

def set_pillar(f, x, y, pid="pillar", rot=0, paint="", solid=True):
    rec = {"id": pid, "rot": rot}
    if paint: rec["paint"] = paint
    if solid and pid in ("pillar", "half_pillar", "horiz_pillar"):
        rec["solid"] = True
    floors[f]["pillar"][f"{x},{y}"] = rec

def add_obj(f, x, y, oid, rot=0, paint="", solid=False):
    global uid_counter
    if f == 0:
        b = floors[0]["base"].get(f"{x},{y}")
        if b and b["id"] in ("net", "adv_net"):
            raise ValueError(f"Cannot place {oid} on net at ({x},{y})")
    rec = {"uid": uid_counter, "id": oid, "x": x, "y": y, "rot": rot}
    if paint: rec["paint"] = paint
    if solid and oid in ("stair", "half_stair"):
        rec["solid"] = True
    uid_counter += 1
    floors[f]["objects"].append(rec)
    return rec

# ==============================================================================
# 1. FLOOR 0 — GRAND 27x25 ESTATE (x=0..26, y=0..24 => 675 tiles ≈ 459 pyeong)
# ==============================================================================
X0, X1 = 0, 26
Y0, Y1 = 0, 24
CX, CY = 13, 13  # Center cross (+) 360-degree collection net lines (51 adv_net tiles!)

ANCHOR_HOLE = {(15, 22), (16, 22), (15, 23), (16, 23)}

# House 1F Indoor Footprints:
# - West Grand Living Atrium: x=2..12, y=3..11 (11x9 = 99 tiles)
# - East Kitchen/Dining & 5P Workshop: x=14..23, y=3..10 (10x8 = 80 tiles)
for x in range(X0, X1 + 1):
    for y in range(Y0, Y1 + 1):
        if (x, y) in ANCHOR_HOLE:
            continue
        if x == CX or y == CY:
            set_base(0, x, y, "adv_net", 0, "", solid=False)
            continue
        is_rim = (x in (X0, X1) or y in (Y0, Y1))
        in_west = (2 <= x <= 12 and 3 <= y <= 11)
        in_east = (14 <= x <= 23 and 3 <= y <= 10)
        if is_rim:
            set_base(0, x, y, "reinforced", 0, "white", solid=True)
        elif in_west or in_east:
            set_base(0, x, y, "foundation", 0, "", solid=True)      # Smooth Scandinavian light oak indoor floor!
        else:
            set_base(0, x, y, "foundation", 0, "white", solid=True) # Smooth pure white exterior terrace!

# Helper for 2026 Official Vanilla Raft Tier 3 (단단한 나무) Pure White Modern Facade
def wrap_glass_modern(f, x0, x1, y0, y1, doors=None, open_edges=None, solid_corners=True, wall_paint="white", door_paint="sand"):
    doors = doors or set()
    open_edges = open_edges or set()
    for x in range(x0, x1 + 1):
        if (x, y0, 0) not in open_edges:
            if (x, y0, 0) in doors: set_edge(f, x, y0, 0, "door", door_paint, True)
            elif solid_corners and x in (x0, x1): set_edge(f, x, y0, 0, "wall", wall_paint, True)
            else: set_edge(f, x, y0, 0, "window", wall_paint, True)
        if (x, y1, 2) not in open_edges:
            if (x, y1, 2) in doors: set_edge(f, x, y1, 2, "door", door_paint, True)
            elif solid_corners and x in (x0, x1): set_edge(f, x, y1, 2, "wall", wall_paint, True)
            else: set_edge(f, x, y1, 2, "window", wall_paint, True)
    for y in range(y0, y1 + 1):
        if (x0, y, 3) not in open_edges:
            if (x0, y, 3) in doors: set_edge(f, x0, y, 3, "door", door_paint, True)
            elif solid_corners and y in (y0, y1): set_edge(f, x0, y, 3, "wall", wall_paint, True)
            else: set_edge(f, x0, y, 3, "window", wall_paint, True)
        if (x1, y, 1) not in open_edges:
            if (x1, y, 1) in doors: set_edge(f, x1, y, 1, "door", door_paint, True)
            elif solid_corners and y in (y0, y1): set_edge(f, x1, y, 1, "wall", wall_paint, True)
            else: set_edge(f, x1, y, 1, "window", wall_paint, True)

# ==============================================================================
# 2. FLOOR 0 — 1F GRAND DOUBLE-HEIGHT LIVING ROOM + ISLAND KITCHEN & 5P WORKSHOP
# ==============================================================================
# West Wing (2..12, 3..11):
# - Wide open oceanfront resort colonnade (x=4..9, y=11, south edge) for authentic vanilla Raft panoramic view!
# - Rear North utility door at (12, 3, 0)
# - Open 3-tile wide breezeway crossing central net x=13 to East Wing at (12, 6..8, 1)
wrap_glass_modern(
    0, 2, 12, 3, 11,
    doors={(10, 11, 2), (12, 3, 0)},
    open_edges={
        (12, 6, 1), (12, 7, 1), (12, 8, 1),
        (4, 11, 2), (5, 11, 2), (6, 11, 2), (7, 11, 2), (8, 11, 2), (9, 11, 2)
    }
)

# East Wing (14..23, 3..10):
# - Open 3-tile passage from West Wing at (14, 6..8, 3)
# - South garden patio glass doors at (17, 10, 2) & (18, 10, 2)
# - Rear North utility door at (20, 3, 0)
wrap_glass_modern(
    0, 14, 23, 3, 10,
    doors={(17, 10, 2), (18, 10, 2), (20, 3, 0)},
    open_edges={(14, 6, 3), (14, 7, 3), (14, 8, 3)}
)

# Structural Charcoal Steel Columns (1F -> 2F -> 3F -> 4F vertical expansion grid!)
for px, py in [(2, 3), (7, 3), (12, 3), (14, 3), (19, 3), (23, 3),
               (2, 11), (7, 11), (12, 11), (14, 10), (19, 10), (23, 10)]:
    set_pillar(0, px, py, "pillar", 0, "charcoal", True)

# 1F West Grand Double-Height Living Room (spacious wide aisles around every piece!):
# - Grand Piano facing the West/South panoramic ocean glass at (4, 8) [occupies 4..5, 8..9]
add_obj(0, 4, 8, "piano", 1)
# - Plush L-Shaped 6+ Person Lounge Sofa Group at center of atrium:
add_obj(0, 5, 5, "sofa", 0, "sand")    # (5..6, 5)
add_obj(0, 7, 5, "sofa", 0, "sand")    # (7..8, 5)
add_obj(0, 9, 6, "sofa", 3, "sand")    # (9, 6..7)
add_obj(0, 6, 7, "table", 0, "white")
add_obj(0, 7, 7, "table", 0, "white")
# - Indoor Biophilic Greenery & Minimalist Accents:
add_obj(0, 2, 4, "plant_pot", 0)
add_obj(0, 2, 10, "plant_pot", 0)
add_obj(0, 9, 11, "plant_pot", 0)
add_obj(0, 12, 11, "plant_pot", 0)
add_obj(0, 8, 3, "clock", 0)
add_obj(0, 6, 3, "radio", 0)
# - Sculptural Floating Oak Staircase 1F -> 2F (at x=11, y=4..5, rot=0 climbs south->north!)
add_obj(0, 11, 4, "stair", 0, "", solid=True)

# 1F East Wing — Spacious Island Kitchen, 6-Seat Dining & 5-Person Mega Storage/Craft Hub:
# - White Marble-Style Kitchen Island (y=7) & 6-Seat Dining Area (y=8..9) overlooking garden:
add_obj(0, 16, 7, "table", 0, "white")
add_obj(0, 17, 7, "table", 0, "white")
add_obj(0, 18, 7, "table", 0, "white")
add_obj(0, 16, 9, "table", 0, "white")
add_obj(0, 17, 9, "table", 0, "white")
add_obj(0, 16, 8, "chair", 2)
add_obj(0, 17, 8, "chair", 2)
add_obj(0, 16, 10, "chair", 0)
add_obj(0, 17, 10, "chair", 0)
add_obj(0, 21, 7, "grill_elec", 3)
add_obj(0, 21, 8, "grill_elec", 3)
add_obj(0, 22, 9, "cooking_pot", 3)
add_obj(0, 21, 9, "juicer", 3)
add_obj(0, 23, 7, "cupboard", 3, "white")
add_obj(0, 23, 8, "cupboard", 3, "white")
add_obj(0, 23, 9, "cupboard", 3, "white")
# - 5-Person Mega Storage & Craft Wall (North half y=3..5):
for cx in range(15, 21):
    add_obj(0, cx, 3, "chest_lg", 0)
for cx in range(15, 19):
    add_obj(0, cx, 4, "chest_lg", 2)
add_obj(0, 22, 3, "smelter_elec", 0)
add_obj(0, 23, 3, "smelter_elec", 0)
add_obj(0, 23, 4, "smelter_elec", 3)
add_obj(0, 22, 5, "recycler", 3)
add_obj(0, 20, 5, "research", 0)
add_obj(0, 21, 5, "charger", 0)
add_obj(0, 19, 5, "paint_mill", 0)

# Warm architectural wall lanterns on 1F:
set_attach(0, 4, 3, 0, "lantern")
set_attach(0, 9, 3, 0, "lantern")
set_attach(0, 16, 3, 0, "lantern")
set_attach(0, 21, 3, 0, "lantern")

# ==============================================================================
# 3. FLOOR 0 — EXPANDABLE TREE FACTORY (SW) + GARDEN/GREENHOUSE/PASTURE (SE) + 6-ENGINE DOCK (N)
# ==============================================================================
# A. Rear North 6-Engine & Utility Dock (y=0 foundation, y=-1 open north ocean!)
for ex in (2, 5, 8, 15, 18, 21):
    add_obj(0, ex, -1, "engine", 2)
add_obj(0, 4, 1, "biofuel", 0)
add_obj(0, 5, 1, "fuel_tank", 0)
add_obj(0, 16, 1, "biofuel", 0)
add_obj(0, 17, 1, "fuel_tank", 0)
add_obj(0, 20, 1, "water_tank", 0)
add_obj(0, 21, 1, "water_tank", 0)
add_obj(0, 26, 5, "purifier_elec", 0)
add_obj(0, 26, 8, "purifier_elec", 0)
add_obj(0, 15, 22, "adv_anchor", 0)

# B. EXPANDABLE TREE FACTORY (나무 공장 — SW Wing x=1..12, y=14..23!)
#    - 9 Large Tree Plots (plot_lg 2x2) in a super-clean 3x3 modular grid with 1-tile harvest corridors!
#    - Dedicated 6 Wood-Storage Large Chests along East side (x=11, y=15..20)!
#    - ZERO blocking railings along the West outer edge (x=0, y=14..23) -> simply snap 3 tiles westward to add +3 trees anytime!
for tx in (2, 5, 8):
    for ty in (15, 18, 21):
        add_obj(0, tx, ty, "plot_lg", 0)
for cy in range(15, 21):
    add_obj(0, 11, cy, "chest_lg", 3)
add_obj(0, 11, 22, "sprinkler", 0)

# C. SE Luxury Garden — White-Fenced Livestock Pasture (x=14..19, y=15..19) & Glass Conservatory Greenhouse (x=21..25, y=15..19)!
#    - Pasture (6x5): 22 grass plots + 2 sprinklers + clean white solid railings (gate open north at x=16)
for gx in range(14, 20):
    for gy in range(15, 20):
        if (gx, gy) in ((16, 17), (18, 17)):
            add_obj(0, gx, gy, "sprinkler", 0)
        else:
            add_obj(0, gx, gy, "grass_plot", 0)
for x in range(14, 20):
    if x != 16: set_edge(0, x, 15, 0, "railing", "white", True)
    set_edge(0, x, 19, 2, "railing", "white", True)
for y in range(15, 20):
    set_edge(0, 14, y, 3, "railing", "white", True)
    set_edge(0, 19, y, 1, "railing", "white", True)

#    - Sunlit Frameless Glass Conservatory Greenhouse (x=21..25, y=15..19): 100% panoramic glass curtain walls + charcoal pergola beams!
wrap_glass_modern(0, 21, 25, 15, 19, doors={(21, 17, 3)}, solid_corners=False)
for px, py in [(21, 15), (25, 15), (21, 19), (25, 19)]:
    set_pillar(0, px, py, "pillar", 0, "charcoal", True)
for x in range(21, 26):
    set_pillar(1, x, 15, "horiz_pillar", 1, "charcoal", True)
    set_pillar(1, x, 17, "horiz_pillar", 1, "charcoal", True)
    set_pillar(1, x, 19, "horiz_pillar", 1, "charcoal", True)
add_obj(0, 22, 15, "plot_lg", 0)  # (22..23, 15..16)
add_obj(0, 22, 18, "plot_lg", 0)  # (22..23, 18..19)
add_obj(0, 23, 17, "sprinkler", 0)
add_obj(0, 25, 16, "plot_md", 0)
add_obj(0, 25, 18, "plot_md", 0)
#    - Beehives, Scarecrow & Outdoor Patio Lounge:
for bx in (21, 22, 23, 24):
    add_obj(0, bx, 21, "beehive", 0)
add_obj(0, 21, 22, "plot_sm", 0)
add_obj(0, 22, 22, "plot_sm", 0)
add_obj(0, 20, 15, "scarecrow", 0)
add_obj(0, 18, 22, "table", 0, "white")
add_obj(0, 17, 22, "chair", 1)
add_obj(0, 19, 22, "chair", 3)
add_obj(0, 25, 22, "bird_nest", 0)
add_obj(0, 25, 23, "bird_nest", 0)

# Perimeter frameless glass railings on South & East waterfront (West y=14..24 kept OPEN for Tree Factory expansion!)
for x in range(X0, X1 + 1):
    if x != CX:
        set_edge(0, x, Y1, 2, "railing", "charcoal", True)
for y in range(Y0 + 2, Y1 + 1):
    if y != CY and y not in (5, 8):  # clear east purifier bays
        set_edge(0, X1, y, 1, "railing", "charcoal", True)

# ==============================================================================
# 4. FLOOR 1 (2F) — WIDE DOUBLE-HEIGHT GLASS GALLERY + 3 SPACIOUS 5x4 PRIVATE SUITES (ROOMS 1-3)
# ==============================================================================
# Huge 6x5 Double-Height Void over 1F Grand Piano Living Room: x=4..9, y=5..9!
VOID_2F = {(x, y) for x in range(4, 10) for y in range(5, 10)}

# West Atrium Gallery (2..12, 3..11 minus 6x5 void — 2-tile wide walkways everywhere!)
for x in range(2, 13):
    for y in range(3, 12):
        if (x, y) in VOID_2F:
            continue
        set_base(1, x, y, "floor", 0, "", True)
# Cantilevered 2F South Glass Balcony (x=2..12, y=12):
for x in range(2, 13):
    set_base(1, x, 12, "floor", 0, "white", True)
    set_edge(1, x, 12, 2, "railing", "charcoal", True)
set_edge(1, 2, 12, 3, "railing", "charcoal", True)
set_edge(1, 12, 12, 1, "railing", "charcoal", True)

# Center Glass Bridge (x=13, y=3..10) + East Wing (x=14..23, y=3..10) + East Ocean Balcony (x=24, y=3..10):
for x in range(13, 25):
    for y in range(3, 11):
        set_base(1, x, y, "floor", 0, "white" if x == 24 else "", True)
for y in range(3, 11):
    set_edge(1, 24, y, 1, "railing", "charcoal", True)
set_edge(1, 24, 3, 0, "railing", "charcoal", True)
set_edge(1, 24, 10, 2, "railing", "charcoal", True)

# Frameless Glass Guard Railings around the 6x5 Double-Height Atrium Void:
for x in range(4, 10):
    set_edge(1, x, 4, 2, "railing", "charcoal", True)
    set_edge(1, x, 10, 0, "railing", "charcoal", True)
for y in range(5, 10):
    set_edge(1, 3, y, 1, "railing", "charcoal", True)
    set_edge(1, 10, y, 3, "railing", "charcoal", True)

# 2F Exterior Pure White Tier 3 Walls + Open South Gallery Bay onto Balcony:
wrap_glass_modern(
    1, 2, 12, 3, 11,
    doors={(10, 11, 2)},
    open_edges={
        (12, 5, 1), (12, 6, 1), (12, 7, 1), (12, 8, 1), (12, 9, 1),
        (4, 11, 2), (5, 11, 2), (6, 11, 2), (7, 11, 2), (8, 11, 2), (9, 11, 2)
    }
)
set_edge(1, 13, 3, 0, "window", "white", True)
set_edge(1, 13, 10, 2, "window", "white", True)
wrap_glass_modern(
    1, 14, 23, 3, 10,
    doors={(23, 5, 1), (23, 9, 1)},
    open_edges={(14, 5, 3), (14, 6, 3), (14, 7, 3), (14, 8, 3), (14, 9, 3)}
)

# 2F — 3 SPACIOUS 5x4 PRIVATE SUITES (20 tiles = ~14 pyeong EACH!!):
# - Room 1 (East-North Suite: x=14..18, y=3..6):
for x in range(14, 19):
    set_edge(1, x, 6, 2, "door" if x == 16 else "wall", "charcoal" if x == 16 else "white", True)
for y in range(3, 7):
    set_edge(1, 18, y, 1, "wall", "white", True)
add_obj(1, 15, 3, "bed", 0)         # (15..16, 3)
add_obj(1, 17, 3, "chest_lg", 0)
add_obj(1, 18, 3, "chest_lg", 0)
add_obj(1, 14, 5, "table", 0, "white")
add_obj(1, 15, 5, "chair", 3)
add_obj(1, 18, 5, "plant_pot", 0)

# - Room 2 (East-Far-North Suite: x=19..23, y=3..6, private East balcony door at (23,5,1)!):
for x in range(19, 24):
    set_edge(1, x, 6, 2, "wall", "white", True)
set_edge(1, 19, 6, 2, "door", "charcoal", True)  # entry from central hallway
add_obj(1, 20, 3, "bed", 0)
add_obj(1, 22, 3, "chest_lg", 0)
add_obj(1, 23, 3, "chest_lg", 0)
add_obj(1, 20, 5, "table", 0, "white")
add_obj(1, 21, 5, "chair", 3)
add_obj(1, 23, 4, "plant_pot", 0)

# - Room 3 (East-Far-South Suite: x=19..23, y=7..10, private East balcony door at (23,9,1)!):
for y in range(7, 11):
    set_edge(1, 19, y, 3, "door" if y == 8 else "wall", "charcoal" if y == 8 else "white", True)
add_obj(1, 20, 9, "bed", 0)
add_obj(1, 22, 10, "chest_lg", 2)
add_obj(1, 23, 10, "chest_lg", 2)
add_obj(1, 21, 7, "sofa", 0, "sand")
add_obj(1, 20, 10, "plant_pot", 0)

# - 2F Spacious Hallway Lounge (x=14..18, y=7..10):
add_obj(1, 15, 9, "sofa", 2, "white")
add_obj(1, 14, 10, "plant_pot", 0)

# - 2F -> 3F Floating Oak Staircase (at x=12, y=4..5, rot=0 climbs south->north right beside 1F->2F stair!)
add_obj(1, 12, 4, "stair", 0, "", solid=True)

# 2F Aligned Expansion Columns:
for px, py in [(2, 3), (7, 3), (12, 3), (14, 3), (19, 3), (23, 3),
               (2, 11), (7, 11), (12, 11), (14, 10), (19, 10), (23, 10)]:
    set_pillar(1, px, py, "pillar", 0, "charcoal", True)

# ==============================================================================
# 5. FLOOR 2 (3F) — 2 MASTER SUITES (ROOMS 4-5) + PANORAMIC GLASS BRIDGE + GRAND SKY TERRACE
# ==============================================================================
for x in range(2, 13):
    for y in range(3, 12):
        if (x, y) == (12, 5):  # Stair opening above 2F->3F stair
            continue
        # West strip x=2..5 = Grand Open Sky Lounge Terrace (white smooth deck), x=6..12 = Bridge & Master Suite 4
        set_base(2, x, y, "floor", 0, "white" if x <= 5 else "", True)
for x in range(13, 24):
    for y in range(3, 11):
        set_base(2, x, y, "floor", 0, "", True)

# 3F West Grand Open Sky Lounge & BBQ Terrace (x=2..5, y=3..11):
for y in range(3, 12):
    set_edge(2, 2, y, 3, "railing", "charcoal", True)
for x in range(2, 6):
    set_edge(2, x, 3, 0, "railing", "charcoal", True)
    set_edge(2, x, 11, 2, "railing", "charcoal", True)
add_obj(2, 3, 5, "sofa", 1, "white")
add_obj(2, 3, 8, "sofa", 1, "white")
add_obj(2, 4, 7, "table", 0, "white")
add_obj(2, 3, 10, "grill_adv", 1)
add_obj(2, 2, 4, "plant_pot", 0)
add_obj(2, 2, 11, "plant_pot", 0)

# 3F Panoramic Glass Penthouse Envelope:
wrap_glass_modern(
    2, 6, 12, 3, 11,
    doors={(6, 6, 3), (6, 9, 3)},  # Terrace doors from Bridge & Master Suite 4!
    open_edges={(12, 5, 1), (12, 6, 1), (12, 7, 1), (12, 8, 1)}
)
set_edge(2, 13, 3, 0, "window", "white", True)
set_edge(2, 13, 10, 2, "window", "white", True)
wrap_glass_modern(
    2, 14, 23, 3, 10,
    doors=set(),
    open_edges={(14, 5, 3), (14, 6, 3), (14, 7, 3), (14, 8, 3)}
)

# 3F Panoramic Captain's Bridge (North-West glass bay: x=6..11, y=3..6):
add_obj(2, 8, 3, "wheel", 0)
add_obj(2, 9, 3, "engine_ctrl", 0)
add_obj(2, 7, 3, "receiver", 0)
add_obj(2, 10, 3, "chair", 0)
add_obj(2, 6, 4, "plant_pot", 0)

# 3F Room 4 (South-West Master Suite: x=6..12, y=8..11 = 7x4 = 28 tiles!!):
for x in range(6, 13):
    set_edge(2, x, 8, 0, "door" if x == 10 else "wall", "charcoal" if x == 10 else "white", True)
add_obj(2, 7, 10, "bed", 0)
add_obj(2, 11, 10, "chest_lg", 2)
add_obj(2, 12, 10, "chest_lg", 2)
add_obj(2, 8, 9, "table", 0, "white")
add_obj(2, 11, 8, "sofa", 0, "sand")
add_obj(2, 12, 11, "plant_pot", 0)

# 3F Room 5 (East Grand Penthouse Master Suite: x=18..23, y=3..10 = 6x8 = 48 tiles!!):
for y in range(3, 11):
    set_edge(2, 18, y, 3, "door" if y == 6 else "wall", "charcoal" if y == 6 else "white", True)
add_obj(2, 20, 4, "bed", 0)
add_obj(2, 22, 3, "chest_lg", 0)
add_obj(2, 23, 3, "chest_lg", 0)
add_obj(2, 20, 8, "sofa", 2, "sand")
add_obj(2, 20, 6, "table", 0, "white")
add_obj(2, 23, 9, "plant_pot", 0)
add_obj(2, 19, 10, "plant_pot", 0)

# 3F -> 4F Floating Oak Staircase Up to Expandable Flat Rooftop! (at x=15, y=4..5)
add_obj(2, 15, 4, "stair", 0, "", solid=True)

# 3F Aligned Expansion Columns:
for px, py in [(6, 3), (12, 3), (14, 3), (18, 3), (23, 3),
               (6, 11), (12, 11), (14, 10), (18, 10), (23, 10)]:
    set_pillar(2, px, py, "pillar", 0, "charcoal", True)

# ==============================================================================
# 6. FLOOR 3 (4F SMOOTH WHITE EXPANDABLE FLAT ROOF SLAB) — READY FOR 4F/5F/6F EXPANSION!
# ==============================================================================
for x in range(6, 13):
    for y in range(3, 12):
        set_base(3, x, y, "floor", 0, "white", True)
for x in range(13, 24):
    for y in range(3, 11):
        if (x, y) == (15, 5):  # Open stair landing onto 4F rooftop!
            continue
        set_base(3, x, y, "floor", 0, "white", True)

# Frameless Glass Rooftop Perimeter Railings:
for x in range(6, 24):
    set_edge(3, x, 3, 0, "railing", "charcoal", True)
for x in range(6, 13):
    set_edge(3, x, 11, 2, "railing", "charcoal", True)
for x in range(13, 24):
    set_edge(3, x, 10, 2, "railing", "charcoal", True)
for y in range(3, 12):
    set_edge(3, 6, y, 3, "railing", "charcoal", True)
for y in range(3, 11):
    set_edge(3, 23, y, 1, "railing", "charcoal", True)
set_edge(3, 12, 11, 1, "railing", "charcoal", True)

# 3 Spaced Radar Antennas (>= 7 tiles apart!) + 2 Wind Turbines + Sail:
add_obj(3, 7, 4, "antenna", 0)
add_obj(3, 12, 10, "antenna", 0)
add_obj(3, 22, 4, "antenna", 0)
add_obj(3, 22, 9, "wind_turbine", 0)
add_obj(3, 7, 10, "wind_turbine", 0)
add_obj(3, 14, 7, "sail", 0)

# Summary stats
def count_floor(fl):
    return len(fl["base"]) + len(fl["edge"]) + len(fl["attach"]) + len(fl["pillar"]) + len(fl["objects"])

f0_nets = sum(1 for v in floors[0]["base"].values() if v["id"] in ("net", "adv_net"))
f0_reinf = sum(1 for v in floors[0]["base"].values() if v["id"] == "reinforced")
f0_total = len(floors[0]["base"])
tot_blocks = sum(count_floor(fl) for fl in floors)
beds = sum(1 for fl in floors for o in fl["objects"] if o["id"] == "bed")
engines = sum(1 for fl in floors for o in fl["objects"] if o["id"] == "engine")
trees = sum(1 for o in floors[0]["objects"] if o["id"] == "plot_lg" and o["x"] <= 11 and o["y"] >= 14)

print(f"Built GRAND 2026 Smooth White Glass 5-Person Mansion (v2):")
print(f"  Land (1F base): {f0_total} tiles (~{f0_total*0.68:.0f} pyeong) | Reinforced: {f0_reinf} | Central (+) Nets: {f0_nets}")
print(f"  2F floor: {len(floors[1]['base'])} tiles | 3F floor: {len(floors[2]['base'])} tiles | 4F roof: {len(floors[3]['base'])} tiles")
print(f"  Total blocks: {tot_blocks} | Private Beds: {beds} | Engines: {engines} | Expandable Tree Factory plots: {trees}")

out_dir = os.path.join(ROOT, "presets")
os.makedirs(out_dir, exist_ok=True)
preset_path = os.path.join(out_dir, "2026_white_mansion_5p.json")
with open(preset_path, "w", encoding="utf-8") as fp:
    json.dump({"version": 2, "title": "2026 화이트 신축 대저택 (5인·확장형)", "nextUid": uid_counter, "floors": floors}, fp, ensure_ascii=False, indent=2)
print("Saved preset:", preset_path)

DB_URL = "https://jeyug-bunker-default-rtdb.asia-southeast1.firebasedatabase.app"
ROOM_ID = "RAFT-2026"
now = int(time.time() * 1000)
room_title = "2026 화이트 대저택 (5인·확장형)"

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
        "rev": 3,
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
