"""
Generates the TRUE CIRCULAR ATTACK ON TITAN — WALL MARIA + 4 PROTRUDING DISTRICTS + WALL ROSE + WALL SINA + MITRAS CITADEL
(진격의 거인 월 마리아 원형 삼중 방벽 완전 재현 — 동·서·남·북 4방향 돌출구 + 월 로제 + 월 시나 + 미트라스 왕도)

100% AUTHENTIC VANILLA RAFT FINAL CHAPTER (1.0) — ZERO non-vanilla blocks!
Uses official vanilla Raft Tier 3 (단단한 나무) + Paint Mill colors (sand / white / charcoal / red / sage).

True Circular Geometry centered at (12, 12) on the 88x88 grid:
- Wall Maria Outer Circle: R = 22.5 (diameter 46 tiles)
- 4 Symmetrical Semicircular Protruding Districts (r = 6.2) at N/E/S/W extending to +-28 (57x57 total diameter!):
  - South: Shiganshina District (시간시나 구)
  - North: Northern District (북부 돌출구)
  - East: Eastern District (동부 돌출구)
  - West: Western District (서부 돌출구)
- Wall Rose Middle Concentric Circle: R = 14.2 (diameter 29 tiles)
- Wall Sina Innermost Concentric Circle: R = 6.8 (diameter 14 tiles)
- True 50-Meter Scale Contrast:
  - Wall Maria towers FULL 6 STORIES (f=0..4 sheer monolithic sandstone walls + f=5 walkable rampart & battlements!)
  - Wall Rose & Wall Sina rise 5 STORIES (f=0..3 sheer walls + f=4 walkable rampart!)
  - European medieval townhouses inside all 4 districts & Wall Rose are compact 1F + steep terracotta RED pitched roofs -> Wall Maria looms 4x taller than the town rooftops!
- 16 Aligned 3-Story Cardinal Fortress Gates (N/E/S/W across all rings) with dark charcoal iron portcullis headers
- 4 Radiating Paradis Canals (adv_net) along x=12 & y=12 for 100% 360-degree auto-farming
- Full 5-Person Endgame Base: Mitras Royal Citadel (5 beds, kitchen, 10 large chests, smelters, workshop, command bridge), Giant Forest Tree Factory (10 plot_lg), Pasture, 2x2 Anchor bay, 6 Engines, 2 Electric Purifiers, 3 Antennas, 2 Wind Turbines, 100% shark-proof reinforced outer rim!
"""
import json, math, os, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_FLOORS = 14  # 1F..14F (allows high-resolution 13-story anatomical Colossal Titan towering over 6F Wall Maria!)

floors = [
    {"base": {}, "edge": {}, "attach": {}, "pillar": {}, "objects": [], "occ": {}}
    for _ in range(MAX_FLOORS)
]
uid_counter = 100

TIER3_BASE = ("foundation", "tri_foundation", "reinforced", "floor", "tri_floor", "half_floor")
TIER3_EDGE = ("wall", "half_wall", "window", "half_window", "door", "railing", "slope_wall", "ladder")
TIER3_PILLAR = ("pillar", "half_pillar", "horiz_pillar")
TIER3_OBJ = ("stair", "half_stair", "roof", "roof_corner", "roof_pyramid")

def set_base(f, x, y, bid, rot=0, paint="", solid=True):
    rec = {"id": bid, "rot": rot}
    if paint: rec["paint"] = paint
    if solid and bid in TIER3_BASE: rec["solid"] = True
    floors[f]["base"][f"{x},{y}"] = rec

def set_edge(f, x, y, r, eid, paint="", solid=True, upper_half=False):
    rec = {"id": eid, "rot": r}
    if paint: rec["paint"] = paint
    if solid and eid in TIER3_EDGE: rec["solid"] = True
    if upper_half: rec["upperHalf"] = True
    floors[f]["edge"][f"{x},{y},{r}"] = rec

def set_attach(f, x, y, r, aid, paint=""):
    rec = {"id": aid, "rot": r}
    if paint: rec["paint"] = paint
    floors[f]["attach"][f"{x},{y},{r}"] = rec

def set_pillar(f, x, y, pid="pillar", rot=0, paint="", solid=True):
    rec = {"id": pid, "rot": rot}
    if paint: rec["paint"] = paint
    if solid and pid in TIER3_PILLAR: rec["solid"] = True
    floors[f]["pillar"][f"{x},{y}"] = rec

def add_obj(f, x, y, oid, rot=0, paint="", solid=False, fy=None):
    global uid_counter
    if f == 0:
        b = floors[0]["base"].get(f"{x},{y}")
        if b and b["id"] in ("net", "adv_net"):
            raise ValueError(f"Cannot place {oid} on net at ({x},{y})")
    rec = {"uid": uid_counter, "id": oid, "x": x, "y": y, "rot": rot}
    if paint: rec["paint"] = paint
    if solid and oid in TIER3_OBJ: rec["solid"] = True
    if fy is not None: rec["fy"] = fy
    uid_counter += 1
    floors[f]["objects"].append(rec)
    return rec

def add_hipped_roof(f, x0, x1, y0, y1, paint="red", solid=True):
    """Watertight multi-tier medieval hipped roof using official Raft roof + roof_corner + roof_pyramid."""
    layer_y = 0.0
    lx0, lx1, ly0, ly1 = x0, x1, y0, y1
    while lx0 <= lx1 and ly0 <= ly1:
        w = lx1 - lx0 + 1
        h = ly1 - ly0 + 1
        fy_val = round(layer_y, 2) if layer_y > 0 else None
        if w == 1 or h == 1:
            for x in range(lx0, lx1 + 1):
                for y in range(ly0, ly1 + 1):
                    add_obj(f, x, y, "roof_pyramid", 0, paint, solid=solid, fy=fy_val)
            break
        add_obj(f, lx1, ly1, "roof_corner", 0, paint, solid=solid, fy=fy_val)
        add_obj(f, lx0, ly1, "roof_corner", 1, paint, solid=solid, fy=fy_val)
        add_obj(f, lx0, ly0, "roof_corner", 2, paint, solid=solid, fy=fy_val)
        add_obj(f, lx1, ly0, "roof_corner", 3, paint, solid=solid, fy=fy_val)
        for x in range(lx0 + 1, lx1):
            add_obj(f, x, ly1, "roof", 0, paint, solid=solid, fy=fy_val)
            add_obj(f, x, ly0, "roof", 2, paint, solid=solid, fy=fy_val)
        for y in range(ly0 + 1, ly1):
            add_obj(f, lx0, y, "roof", 1, paint, solid=solid, fy=fy_val)
            add_obj(f, lx1, y, "roof", 3, paint, solid=solid, fy=fy_val)
        lx0 += 1; lx1 -= 1; ly0 += 1; ly1 -= 1
        layer_y += 0.8

# ==============================================================================
# 1. TRUE MATHEMATICAL CONCENTRIC CIRCLES + 4 SEMICIRCULAR PROTRUDING DISTRICTS
# ==============================================================================
CX, CY = 12, 12  # Exact center of 88x88 buildable grid (-32..55)!
R_SINA = 6.8
R_ROSE = 14.2
R_MARIA = 22.4
R_DIST = 6.1     # Radius of each of the 4 semicircular protruding districts (N/E/S/W)
DIST_OFF = 22.0  # Distance from center to each district's semicircle center

DIST_CENTERS = {
    "S": (CX, CY + DIST_OFF),  # Shiganshina District (시간시나 구)
    "N": (CX, CY - DIST_OFF),  # Northern District (북부 돌출구)
    "E": (CX + DIST_OFF, CY),  # Eastern District (동부 돌출구)
    "W": (CX - DIST_OFF, CY),  # Western District (서부 돌출구)
}

SINA_CELLS = set()
ROSE_CELLS = set()
MARIA_CORE = set()
DIST_CELLS = {k: set() for k in DIST_CENTERS}

for x in range(CX - 30, CX + 31):
    for y in range(CY - 30, CY + 31):
        d = math.hypot(x - CX, y - CY)
        if d <= R_SINA:
            SINA_CELLS.add((x, y))
        if d <= R_ROSE:
            ROSE_CELLS.add((x, y))
        if d <= R_MARIA:
            MARIA_CORE.add((x, y))
        else:
            for dk, (dcx, dcy) in DIST_CENTERS.items():
                if math.hypot(x - dcx, y - dcy) <= R_DIST:
                    DIST_CELLS[dk].add((x, y))

ALL_DIST = set().union(*DIST_CELLS.values())
ALL_LAND = MARIA_CORE | ALL_DIST

# Anchor 2x2 bay in SE Wall Maria outer green ring (x=25..26, y=22..23)
ANCHOR_HOLE = {(25, 22), (26, 22), (25, 23), (26, 23)}
# Mitras Royal Palace footprint at exact center (x=10..14, y=10..14 -> 5x5 grand citadel)
PALACE_CELLS = {(x, y) for x in range(CX - 2, CX + 3) for y in range(CY - 2, CY + 3)}

DIRS = [(0, 0, -1), (1, 1, 0), (2, 0, 1), (3, -1, 0)]  # (rot, dx, dy)

# 1F Base Foundations:
# - Perimeter: 100% shark-proof reinforced foundations (sand)
# - Cross Rivers (x=CX & y=CY outside palace): adv_net (360-degree auto-farming Paradis Rivers!)
# - Wall Sina interior: pure white marble plaza
# - Wall Rose ring: warm sandstone medieval city streets
# - Wall Maria outer ring: lush sage-green farmland & Giant Forest!
# - 4 Protruding Districts (Shiganshina etc.): warm sandstone cobblestone plaza
for (x, y) in ALL_LAND:
    if (x, y) in ANCHOR_HOLE:
        continue
    is_outer = any((x + dx, y + dy) not in ALL_LAND for _, dx, dy in DIRS)
    # 4 Radiating Paradis Rivers along exact cardinal axes (stops cleanly outside Mitras Palace!)
    is_river = ((x == CX or y == CY) and (x, y) not in PALACE_CELLS and not is_outer)
    if is_river:
        set_base(0, x, y, "adv_net", 0, "", solid=False)
        continue
    if is_outer:
        set_base(0, x, y, "reinforced", 0, "sand", solid=True)
    elif (x, y) in SINA_CELLS:
        set_base(0, x, y, "foundation", 0, "white", solid=True)
    elif (x, y) in ROSE_CELLS:
        set_base(0, x, y, "foundation", 0, "sand", solid=True)
    elif (x, y) in MARIA_CORE:
        set_base(0, x, y, "foundation", 0, "sage", solid=True)
    else:
        set_base(0, x, y, "foundation", 0, "sand", solid=True)

# ==============================================================================
# 2. CONCENTRIC MONOLITHIC WALLS (WALL MARIA 6F, WALL ROSE 5F, WALL SINA 5F)
# ==============================================================================
def boundary_edges(cell_set, exclude_set=None):
    """Returns all directed edges (x, y, rot) of cell_set facing outside cell_set (optionally only into exclude_set)."""
    edges = []
    for (x, y) in cell_set:
        for r, dx, dy in DIRS:
            nb = (x + dx, y + dy)
            if nb not in cell_set:
                if exclude_set is None or nb in exclude_set:
                    edges.append((x, y, r))
    return edges

def is_cardinal_gate(x, y, r):
    """3-tile-wide cardinal gate portal aligned along exact N/E/S/W axes."""
    if r in (0, 2) and abs(x - CX) <= 1:
        return True
    if r in (1, 3) and abs(y - CY) <= 1:
        return True
    return False

def build_ring_wall(edges, sheer_floors, paint="sand", has_rampart=True, inner_cell_set=None):
    """Builds a towering monolithic circular wall with 3-story open cardinal gates + iron portcullis + top battlements."""
    rampart_floor = sheer_floors  # e.g., sheer_floors=5 -> f=0..4 walls, f=5 walkable rampart!
    rampart_cells = set()
    for (x, y, r) in edges:
        rampart_cells.add((x, y))
        gate = is_cardinal_gate(x, y, r)
        for f in range(sheer_floors):
            if gate and f < 3:
                if f == 2:
                    # Charcoal iron portcullis gate header across top of 3-story gate arch!
                    set_edge(f, x, y, r, "half_wall", "charcoal", True, upper_half=True)
                continue
            set_edge(f, x, y, r, "wall", paint, True)
        # Gate jamb torches on ground level
        if gate and (abs(x - CX) == 1 or abs(y - CY) == 1):
            set_attach(0, x, y, r, "lantern")
            set_attach(1, x, y, r, "lantern")

    if has_rampart and rampart_floor < MAX_FLOORS:
        for (x, y) in rampart_cells:
            set_base(rampart_floor, x, y, "floor", 0, paint, True)
        # Outer crenellated battlements (성가퀴) on rampart top!
        for (x, y, r) in edges:
            if (x + y) % 2 == 0:
                set_edge(rampart_floor, x, y, r, "half_wall", paint, True)
            else:
                set_edge(rampart_floor, x, y, r, "railing", "charcoal", True)
            if is_cardinal_gate(x, y, r) and (x == CX or y == CY):
                set_attach(rampart_floor, x, y, r, "lantern")
        # Inner safety railing along courtyard edge of rampart
        if inner_cell_set is not None:
            for (x, y) in rampart_cells:
                for r, dx, dy in DIRS:
                    nb = (x + dx, y + dy)
                    if nb in inner_cell_set and nb not in rampart_cells:
                        set_edge(rampart_floor, x, y, r, "railing", "charcoal", True)
    return rampart_cells

# 1) WALL MARIA OUTER RING (Main Circle + ALL 4 Semicircular Protruding Districts!) — FULL 6 STORIES (f=0..4 sheer + f=5 battlements!)
MARIA_OUTER_EDGES = boundary_edges(ALL_LAND)
MARIA_RAMPART = build_ring_wall(MARIA_OUTER_EDGES, sheer_floors=5, paint="sand", has_rampart=True, inner_cell_set=ALL_LAND)

# 2) WALL MARIA INNER DIVIDER (separating the 4 Protruding Districts from Wall Maria Main Ring!) — FULL 6 STORIES!
MARIA_DIVIDER_EDGES = boundary_edges(MARIA_CORE, exclude_set=ALL_DIST)
MARIA_DIV_RAMPART = build_ring_wall(MARIA_DIVIDER_EDGES, sheer_floors=5, paint="sand", has_rampart=True, inner_cell_set=MARIA_CORE)

# 3) WALL ROSE MIDDLE CONCENTRIC RING — 5 STORIES (f=0..3 sheer + f=4 battlements!)
ROSE_EDGES = boundary_edges(ROSE_CELLS)
ROSE_RAMPART = build_ring_wall(ROSE_EDGES, sheer_floors=4, paint="sand", has_rampart=True, inner_cell_set=ROSE_CELLS)

# 4) WALL SINA INNERMOST ROYAL RING — 5 STORIES (f=0..3 sheer pure WHITE royal stone + f=4 battlements!)
SINA_EDGES = boundary_edges(SINA_CELLS)
SINA_RAMPART = build_ring_wall(SINA_EDGES, sheer_floors=4, paint="white", has_rampart=True, inner_cell_set=SINA_CELLS)

# ==============================================================================
# 3. COMPACT 1F MEDIEVAL RED-ROOFED TOWNHOUSES IN ALL 4 PROTRUDING DISTRICTS!
#    (1F white plaster + steep terracotta RED pitched roof -> Wall Maria towers 4x higher!)
# ==============================================================================
def build_cottage(x0, x1, y0, y1, door_side="E", roof_paint="red", furn=True):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            set_base(0, x, y, "foundation", 0, "", solid=True)
            set_base(1, x, y, "floor", 0, "", solid=True)
    mx, my = (x0 + x1) // 2, (y0 + y1) // 2
    for x in range(x0, x1 + 1):
        set_edge(0, x, y0, 0, "door" if (door_side == "N" and x == mx) else ("window" if x == mx else "wall"), "" if (door_side == "N" and x == mx) else "white", True)
        set_edge(0, x, y1, 2, "door" if (door_side == "S" and x == mx) else ("window" if x == mx else "wall"), "" if (door_side == "S" and x == mx) else "white", True)
    for y in range(y0, y1 + 1):
        set_edge(0, x0, y, 3, "door" if (door_side == "W" and y == my) else ("window" if y == my else "wall"), "" if (door_side == "W" and y == my) else "white", True)
        set_edge(0, x1, y, 1, "door" if (door_side == "E" and y == my) else ("window" if y == my else "wall"), "" if (door_side == "E" and y == my) else "white", True)
    for px, py in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
        set_pillar(0, px, py, "pillar", 0, "charcoal", True)
    add_hipped_roof(1, x0, x1, y0, y1, paint=roof_paint, solid=True)
    if furn:
        add_obj(0, mx, my, "table", 0, "")

# Helper to verify a cottage footprint sits strictly inside a given cell set (with 0 wall overlap!)
def place_safe_cottage(x0, x1, y0, y1, allowed_cells, door_side="E", roof_paint="red", furn=True):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if (x, y) not in allowed_cells or x == CX or y == CY:
                return False
            # Keep 1-tile alley inside outer wall AND away from inner Wall Maria divider!
            if any((x + dx, y + dy) not in ALL_LAND for _, dx, dy in DIRS):
                return False
    build_cottage(x0, x1, y0, y1, door_side=door_side, roof_paint=roof_paint, furn=furn)
    return True

# 1) SHIGANSHINA DISTRICT (South Bulge, y=35..40) — Red-roofed medieval cottages flanking the Shiganshina Canal!
SHIG_SAFE = DIST_CELLS["S"]
place_safe_cottage(9, 10, 36, 37, SHIG_SAFE, door_side="E", roof_paint="red")   # Yeager House (West)
place_safe_cottage(14, 15, 36, 37, SHIG_SAFE, door_side="W", roof_paint="red")  # Garrison Tavern (East)
add_obj(0, 11, 36, "plant_pot", 0)
add_obj(0, 13, 36, "plant_pot", 0)

# 2) NORTHERN DISTRICT (North Bulge, y=-16..-11):
place_safe_cottage(9, 10, -13, -12, DIST_CELLS["N"], door_side="E", roof_paint="red")
place_safe_cottage(14, 15, -13, -12, DIST_CELLS["N"], door_side="W", roof_paint="red")

# 3) EASTERN DISTRICT (East Bulge, x=35..40):
place_safe_cottage(36, 37, 9, 10, DIST_CELLS["E"], door_side="S", roof_paint="red")
place_safe_cottage(36, 37, 14, 15, DIST_CELLS["E"], door_side="N", roof_paint="red")

# 4) WESTERN DISTRICT (West Bulge, x=-16..-11):
place_safe_cottage(-13, -12, 9, 10, DIST_CELLS["W"], door_side="S", roof_paint="red")
place_safe_cottage(-13, -12, 14, 15, DIST_CELLS["W"], door_side="N", roof_paint="red")

# 5) WALL ROSE INNER RING MEDIEVAL DISTRICTS (4 red-roofed urban blocks in NW/NE/SW/SE between Wall Rose & Wall Sina!):
ROSE_RING = ROSE_CELLS - SINA_CELLS
place_safe_cottage(3, 5, 3, 5, ROSE_RING, door_side="S", roof_paint="red")     # NW Wall Rose Town
place_safe_cottage(19, 21, 3, 5, ROSE_RING, door_side="S", roof_paint="red")   # NE Wall Rose Town
place_safe_cottage(3, 5, 19, 21, ROSE_RING, door_side="N", roof_paint="red")   # SW Wall Rose Town
place_safe_cottage(19, 21, 19, 21, ROSE_RING, door_side="N", roof_paint="red") # SE Wall Rose Town (Trost side!)

# ==============================================================================
# 4. WALL SINA CENTER — MITRAS ROYAL CITADEL & 5-PERSON ENDGAME BASE (x=10..14, y=10..14)
# ==============================================================================
# 3-Story Royal Palace rising proudly at the exact center of all 3 concentric rings!
for x in range(10, 15):
    for y in range(10, 15):
        set_base(0, x, y, "foundation", 0, "white", solid=True)
        if not (x == 14 and y == 11):
            set_base(1, x, y, "floor", 0, "", solid=True)
        if not (x == 14 and y == 13):
            set_base(2, x, y, "floor", 0, "white", solid=True)
        set_base(3, x, y, "floor", 0, "white", solid=True)
for f in (0, 1, 2):
    for x in range(10, 15):
        is_d_n = (f == 0 and x == 12)
        is_d_s = (f == 0 and x == 12)
        set_edge(f, x, 10, 0, "door" if is_d_n else ("window" if x in (11, 13) else "wall"), "charcoal" if is_d_n else "white", True)
        set_edge(f, x, 14, 2, "door" if is_d_s else ("window" if x in (11, 13) else "wall"), "charcoal" if is_d_s else "white", True)
    for y in range(10, 15):
        is_d_w = (f == 0 and y == 12)
        is_d_e = (f == 0 and y == 12)
        set_edge(f, 10, y, 3, "door" if is_d_w else ("window" if y in (11, 13) else "wall"), "charcoal" if is_d_w else "white", True)
        set_edge(f, 14, y, 1, "door" if is_d_e else ("window" if y in (11, 13) else "wall"), "charcoal" if is_d_e else "white", True)
    for px, py in [(10, 10), (14, 10), (10, 14), (14, 14)]:
        set_pillar(f, px, py, "pillar", 0, "sand", True)

# Grand Royal Palace Roof Spire on f=3 (tall royal red/charcoal tiered crown visible over Wall Sina!):
add_hipped_roof(3, 10, 14, 10, 14, paint="red", solid=True)
# Royal Palace 1F — 5-Person Storage, Workshop & Banquet Kitchen:
add_obj(0, 14, 10, "stair", 2, "", solid=True)  # 1F -> 2F
add_obj(1, 14, 12, "stair", 2, "", solid=True)  # 2F -> 3F Command Hall
for cx in (10, 11, 13):
    add_obj(0, cx, 10, "chest_lg", 0)
    add_obj(0, cx, 14, "chest_lg", 2)
add_obj(0, 10, 11, "smelter_elec", 1)
add_obj(0, 10, 13, "smelter_elec", 1)
add_obj(0, 11, 11, "recycler", 0)
add_obj(0, 11, 13, "charger", 0)
add_obj(0, 13, 11, "grill_elec", 3)
add_obj(0, 13, 13, "cooking_pot", 3)
add_obj(0, 12, 12, "table", 0, "white")
add_obj(0, 12, 11, "research", 0)
add_obj(0, 12, 13, "paint_mill", 2)

# Royal Palace 2F — 5-Person Royal Barracks (5 Beds + Piano):
add_obj(1, 10, 10, "bed", 0)
add_obj(1, 12, 10, "bed", 0)
add_obj(1, 10, 12, "bed", 0)
add_obj(1, 10, 14, "bed", 2)
add_obj(1, 12, 14, "bed", 2)
add_obj(1, 12, 12, "piano", 0)

# Royal Palace 3F — Supreme Command Bridge (Wheel, Engine Control, Receiver!):
add_obj(2, 12, 10, "wheel", 0)
add_obj(2, 13, 10, "engine_ctrl", 0)
add_obj(2, 11, 10, "receiver", 0)
add_obj(2, 12, 11, "chair", 0)
add_obj(2, 11, 13, "chest_lg", 2)
add_obj(2, 12, 13, "chest_lg", 2)

# ==============================================================================
# 5. WALL MARIA OUTER GREEN RING (4 LUSH QUADRANTS: GIANT FOREST, PASTURE, FARMS, GARRISON)
# ==============================================================================
# A. NE QUADRANT — GIANT TREE FOREST / TREE FACTORY (거대 나무의 숲):
for tx, ty in [(18, -5), (21, -5), (24, -2), (27, 1), (24, 2), (27, 5), (21, -2), (27, 8)]:
    add_obj(0, tx, ty, "plot_lg", 0)
for cy in (2, 3, 4, 5):
    add_obj(0, 29, cy, "chest_lg", 3)
add_obj(0, 28, 3, "sprinkler", 0)

# B. NW QUADRANT — WALL MARIA LIVESTOCK PASTURE (가축 목장):
for gx in range(-4, 2):
    for gy in range(-4, 0):
        if (gx, gy) in ((-3, -2), (0, -2)):
            add_obj(0, gx, gy, "sprinkler", 0)
        else:
            add_obj(0, gx, gy, "grass_plot", 0)
for x in range(-4, 2):
    if x != -1: set_edge(0, x, -4, 0, "railing", "white", True)
    set_edge(0, x, -1, 2, "railing", "white", True)
for y in range(-4, 0):
    set_edge(0, -4, y, 3, "railing", "white", True)
    set_edge(0, 1, y, 1, "railing", "white", True)
for bx in (-4, -3, -2, -1):
    add_obj(0, bx, 2, "beehive", 0)
add_obj(0, -5, -2, "scarecrow", 0)

# C. SW QUADRANT — WALL MARIA FARMLANDS & COUNTRY COTTAGES:
MARIA_RING = MARIA_CORE - ROSE_CELLS
place_safe_cottage(-3, -1, 22, 24, MARIA_RING, door_side="E", roof_paint="red")
add_obj(0, 2, 25, "plot_md", 0)
add_obj(0, 4, 25, "plot_md", 0)
add_obj(0, 3, 27, "sprinkler", 0)
add_obj(0, 2, 27, "plot_sm", 0)
add_obj(0, 4, 27, "plot_sm", 0)

# D. SE QUADRANT — ADVANCED ANCHOR BAY + GARRISON STAIRWELL UP TO 6F WALL MARIA RAMPART!
add_obj(0, 25, 22, "adv_anchor", 0)  # 2x2 ocean hole at (25..26, 22..23)
add_obj(0, 22, 26, "bird_nest", 0)
add_obj(0, 23, 26, "bird_nest", 0)

# Switchback Stairwell Tower climbing 1F -> 6F Wall Maria Rampart (at x=16..17, y=31..32 right inside South Wall Maria!):
for f in range(1, 5):
    for sx in (16, 17):
        for sy in (31, 32):
            if (f % 2 == 1 and sx == 16 and sy == 32) or (f % 2 == 0 and sx == 17 and sy == 32):
                continue
            set_base(f, sx, sy, "floor", 0, "sand", True)
add_obj(0, 16, 31, "stair", 2, "", solid=True)
add_obj(1, 17, 31, "stair", 2, "", solid=True)
add_obj(2, 16, 31, "stair", 2, "", solid=True)
add_obj(3, 17, 31, "stair", 2, "", solid=True)
add_obj(4, 16, 31, "stair", 2, "", solid=True)  # Emerges cleanly onto f=5 Wall Maria Rampart!

# ==============================================================================
# 6. WALL-TOP INFRASTRUCTURE (ANTENNAS, WIND TURBINES, SAIL) + 6 SYMMETRICAL ENGINES
# ==============================================================================
# Place 3 spaced Radar Antennas & 2 Wind Turbines & Sail on top of Wall Rose (f=4) & Wall Maria (f=5):
add_obj(4, 12, -2, "antenna", 0)     # North Wall Rose rampart
add_obj(4, -2, 12, "antenna", 0)     # West Wall Rose rampart
add_obj(4, 26, 12, "antenna", 0)     # East Wall Rose rampart
add_obj(4, 12, 26, "sail", 0)        # South Wall Rose rampart (facing Shiganshina!)
add_obj(4, 19, 12, "wind_turbine", 0)  # East Wall Sina rampart
add_obj(4, 5, 12, "wind_turbine", 0)   # West Wall Sina rampart

# Find 6 guaranteed-legal symmetrical outer-rim water spots for our 6 Engines (unlimited max speed!)
# Engine rot=2: foundation at (x..x+2, y+1), empty ocean at (x..x+2, y)
# Engine rot=0: foundation at (x..x+2, y), empty ocean at (x..x+2, y+1)
# Engine rot=3: foundation at (x, y..y+2), empty ocean at (x+1, y..y+2)
# Engine rot=1: foundation at (x+1, y..y+2), empty ocean at (x, y..y+2)
def place_rim_engines():
    placed = []
    # Check candidate flat 3-tile exterior segments on North, South, East, West arcs (away from cardinal gates!)
    candidates = [
        # (rot, x, y, found_cells, water_cells)
        (2, 2, -10,  [(2,-9),(3,-9),(4,-9)],    [(2,-10),(3,-10),(4,-10)]),
        (2, 20, -10, [(20,-9),(21,-9),(22,-9)], [(20,-10),(21,-10),(22,-10)]),
        (0, 2, 33,   [(2,33),(3,33),(4,33)],    [(2,34),(3,34),(4,34)]),
        (0, 20, 33,  [(20,33),(21,33),(22,33)], [(20,34),(21,34),(22,34)]),
        (3, 33, 2,   [(33,2),(33,3),(33,4)],    [(34,2),(34,3),(34,4)]),
        (1, -10, 2,  [(-9,2),(-9,3),(-9,4)],    [(-10,2),(-10,3),(-10,4)]),
    ]
    # Dynamically scan North/South/East/West exterior chords so every engine is 100% flush with ocean!
    def find_best(rot):
        hits = []
        for x in range(CX - 28, CX + 27):
            for y in range(CY - 28, CY + 27):
                if abs(x - CX) <= 3 or abs(y - CY) <= 3:
                    continue
                if rot == 2:
                    fc = [(x+i, y+1) for i in range(3)]
                    wc = [(x+i, y) for i in range(3)]
                elif rot == 0:
                    fc = [(x+i, y) for i in range(3)]
                    wc = [(x+i, y+1) for i in range(3)]
                elif rot == 3:
                    fc = [(x, y+i) for i in range(3)]
                    wc = [(x+1, y+i) for i in range(3)]
                else:
                    fc = [(x+1, y+i) for i in range(3)]
                    wc = [(x, y+i) for i in range(3)]
                if all(c in ALL_LAND and floors[0]["base"].get(f"{c[0]},{c[1]}", {}).get("id") in ("foundation", "reinforced") for c in fc) and all(c not in ALL_LAND for c in wc):
                    # Ensure no overlap with already placed engines
                    if all(all(abs(c[0]-px) + abs(c[1]-py) > 4 for px, py in placed) for c in fc):
                        hits.append((x, y, fc))
        return hits

    # Place 6 engines evenly around the North-West, North-East, West, East outer chords of Wall Maria:
    for rot in (2, 2, 0, 0, 3, 1):
        hits = find_best(rot)
        # Prefer opposite side of CX/CY for visual symmetry
        if rot in (2, 0) and len(placed) % 2 == 1:
            hits = [h for h in hits if h[0] > CX] or hits
        elif rot in (2, 0):
            hits = [h for h in hits if h[0] < CX] or hits
        if hits:
            ex, ey, fc = hits[0]
            add_obj(0, ex, ey, "engine", rot)
            placed.extend(fc)
    return len(placed) // 3

eng_cnt = place_rim_engines()

# Utility fuel & water tanks tucked cleanly inside Wall Maria North-West & North-East bays:
add_obj(0, 15, -7, "biofuel", 0)
add_obj(0, 16, -7, "fuel_tank", 0)
add_obj(0, 8, -7, "biofuel", 0)
add_obj(0, 9, -7, "fuel_tank", 0)
add_obj(0, 15, -5, "water_tank", 0)
add_obj(0, 9, -5, "water_tank", 0)

# ==============================================================================
# 7. ANIME SCENE #1 — ULTRA-DETAILED 13-STORY ANATOMICAL COLOSSAL TITAN!
#    (100% Vanilla Raft Tier 3 Solid Wood + Official Paint Mill red / crimson / white / charcoal!)
#    - High-resolution 9-wide x 6-story sculpted oval skull with true 3D Z-depth relief:
#      protruding brow ridge, menacing almond eye slits, glowing recessed eyeballs, hollow
#      skeletal nose cavity, protruding zygomatic cheekbones, double-row exposed white teeth,
#      masseter jaw muscles, tapered chin, muscular tendon neck, sloping trapezius shoulders,
#      exposed white ribcage/clavicles, and two 4-fingered hands gripping the top of Wall Maria!
# ==============================================================================
def build_colossal_titan():
    # 1) Massive Muscular Legs rising out of the sea (f=0..2, y=42..45, 3-tone crimson/red/white striations):
    for lx_range in (range(7, 11), range(14, 18)):
        for x in lx_range:
            for y in range(42, 46):
                is_rim = (x in (lx_range.start, lx_range.stop - 1) or y in (42, 45))
                set_base(0, x, y, "reinforced" if is_rim else "foundation", 0, "crimson", True)
                for f in range(3):
                    if y == 42:
                        p = "white" if x in (8, 16) else ("crimson" if x in (7, 17) else "red")
                        set_edge(f, x, y, 0, "wall", p, True)
                    if y == 45: set_edge(f, x, y, 2, "wall", "crimson", True)
                    if x == lx_range.start: set_edge(f, x, y, 3, "wall", "crimson", True)
                    if x == lx_range.stop - 1: set_edge(f, x, y, 1, "wall", "crimson", True)

    # 2) Broad V-Taper Anatomical Torso, Ribcage & 15-Wide Shoulders (f=3..5, y=42..45):
    for f, (tx0, tx1) in ((3, (7, 17)), (4, (6, 18)), (5, (5, 19))):
        for x in range(tx0, tx1 + 1):
            for y in range(42, 46):
                set_base(f, x, y, "floor", 0, "crimson", True)
        for x in range(tx0, tx1 + 1):
            # 3-tone flayed chest: white sternum (x=12), crimson deep valleys, red muscle bellies!
            if x == 12:
                chest_p = "white"
            elif x in (9, 15) and f in (3, 4):
                chest_p = "crimson"
            elif x in (tx0, tx1):
                chest_p = "crimson"
            else:
                chest_p = "red"
            set_edge(f, x, 42, 0, "wall", chest_p, True)
            # Back anatomy: exposed white spinal column (x=12) + white scapulae (x=8,16) + crimson lats!
            back_p = "white" if (x == 12 or (f == 4 and x in (8, 16))) else ("red" if abs(x - 12) <= 3 else "crimson")
            set_edge(f, x, 45, 2, "wall", back_p, True)
        for y in range(42, 46):
            set_edge(f, tx0, y, 3, "wall", "crimson", True)
            set_edge(f, tx1, y, 1, "wall", "crimson", True)
        # Horizontal white ribcage bones & clavicles (horiz_pillar!) projecting in 3D relief!
        for rx in (8, 10, 14, 16):
            if tx0 < rx < tx1:
                set_pillar(f, rx, 42, "horiz_pillar", 0, "white", True)

    # 3) Sculpted Sloping Trapezius & Rounded Deltoid Shoulders (f=6, x=5..19, y=42..45):
    for x in range(5, 20):
        for y in range(42, 46):
            set_base(6, x, y, "floor", 0, "red" if 8 <= x <= 16 else "crimson", True)
    # Sloping outer deltoids (flush at fy=0 so zero floating bevels!):
    for y in range(42, 46):
        add_obj(6, 5, y, "roof", 1, "crimson", solid=True)
        add_obj(6, 19, y, "roof", 3, "crimson", solid=True)
    # Sloping trapezius muscles connecting shoulders seamlessly up into the neck:
    for y in range(42, 45):
        add_obj(6, 9, y, "roof", 1, "red", solid=True)
        add_obj(6, 15, y, "roof", 3, "red", solid=True)

    # 4) TWO MASSIVE MUSCULAR ARMS & 4-FINGERED HANDS GRIPPING THE TOP OF SHIGANSHINA WALL (y=39..41, f=5..6)!
    #    Left Hand (x=5..8) & Right Hand (x=16..19) reaching over the 6F battlements!
    for hx0, hx1 in ((5, 8), (16, 19)):
        for x in range(hx0, hx1 + 1):
            for y in (40, 41):
                set_base(5, x, y, "floor", 0, "crimson", True)
                set_base(6, x, y, "floor", 0, "red", True)
            # Muscular forearm sides:
            set_edge(5, hx0, 41, 3, "wall", "crimson", True)
            set_edge(5, hx1, 41, 1, "wall", "crimson", True)
            # Sculpted curved red hand knuckles gripping top of Wall Maria (y=40, f=6):
            add_obj(6, x, 40, "roof", 2, "red" if (x % 2 == 0) else "crimson", solid=True)
            # Exposed white bony knuckle joints & tendon ridges:
            set_edge(6, x, 40, 0, "half_wall", "white", True)
            set_pillar(5, x, 40, "pillar", 0, "white", True)
            # Thick crimson fingers hanging down inside Shiganshina's outer wall (y=40 & y=39)!
            set_edge(5, x, 40, 0, "wall", "red" if (x % 2 == 0) else "crimson", True)
            set_edge(5, x, 39, 2, "half_wall", "crimson" if x in (hx0, hx1) else "red", True, upper_half=True)

    # 5) SCULPTED ANATOMICAL NECK WITH STERNOCLEIDOMASTOID TENDONS (f=6, x=10..14, y=42..44):
    for x in range(10, 15):
        for y in range(42, 45):
            set_base(6, x, y, "floor", 0, "crimson", True)
        # Front throat: deep crimson center throat (x=12) flanked by bold white neck tendons (x=11, 13)!
        nk_p = "white" if x in (11, 13) else ("crimson" if x == 12 else "red")
        set_edge(6, x, 42, 0, "wall", nk_p, True)
        set_edge(6, x, 44, 2, "wall", "white" if x == 12 else "crimson", True)
        if x in (11, 13):
            set_pillar(6, x, 42, "pillar", 0, "white", True)
    for y in range(42, 45):
        set_edge(6, 10, y, 3, "wall", "crimson", True)
        set_edge(6, 14, y, 1, "wall", "crimson", True)

    # 6) HIGH-RESOLUTION 9-WIDE x 6-STORY 3D ANATOMICAL COLOSSAL TITAN HEAD (f=7..12, x=8..16, y=40..45)!
    #    Tapered oval jaw -> protruding cheekbones -> sunken scowling eyes -> overhanging brow -> curved cranium!

    # A) f=7 — TAPERED LOWER JAW & CHIN (5-wide x=10..14, y=41..44 — smooth oval jaw taper!):
    for x in range(10, 15):
        for y in range(41, 45):
            set_base(7, x, y, "floor", 0, "charcoal" if (11 <= x <= 13 and y == 41) else "crimson", True)
        set_edge(7, x, 44, 2, "wall", "white" if x == 12 else "crimson", True)
    for y in range(41, 45):
        set_edge(7, 10, y, 3, "wall", "crimson", True)
        set_edge(7, 14, y, 1, "wall", "crimson", True)
    # Tapered jaw front: crimson chin corners (10,14) + ivory lower jawbone & lower white teeth (11..13)!
    set_edge(7, 10, 41, 0, "wall", "crimson", True)
    set_edge(7, 14, 41, 0, "wall", "crimson", True)
    for x in (11, 12, 13):
        set_edge(7, x, 42, 0, "wall", "charcoal", True)             # Dark inner throat/mouth!
        set_edge(7, x, 41, 0, "half_wall", "white", True)           # Ivory lower chin bone!
        set_edge(7, x, 41, 0, "railing", "white", True)             # Exposed lower teeth!
        set_pillar(7, x, 41, "pillar", 0, "white", True)
    # Angled bevels under the expanding jawline (x=9 & x=15):
    for y in (41, 42, 43):
        set_edge(7, 9, y, 3, "half_wall", "crimson", True, upper_half=True)
        set_edge(7, 15, y, 1, "half_wall", "crimson", True, upper_half=True)

    # B) f=8 — EXPOSED UPPER TEETH, GAPING MAW & MASSETER JAW MUSCLES (7-wide x=9..15, y=41..44):
    for x in range(9, 16):
        for y in range(41, 45):
            set_base(8, x, y, "floor", 0, "charcoal" if (10 <= x <= 14 and y == 41) else "crimson", True)
        set_edge(8, x, 44, 2, "wall", "white" if x == 12 else "crimson", True)
    for y in range(41, 45):
        set_edge(8, 9, y, 3, "wall", "red" if y == 42 else "crimson", True)
        set_edge(8, 15, y, 1, "wall", "red" if y == 42 else "crimson", True)
    # Flayed masseter jaw muscles stretching down on x=9 & x=15:
    set_edge(8, 9, 41, 0, "wall", "red", True)
    set_edge(8, 15, 41, 0, "wall", "red", True)
    set_pillar(8, 9, 41, "pillar", 0, "white", True)
    set_pillar(8, 15, 41, "pillar", 0, "white", True)
    # 5-TILE WIDE EXPOSED UPPER SKELETAL TEETH & MAXILLA (x=10..14) over pitch-black maw (y=42)!
    for x in range(10, 15):
        set_edge(8, x, 42, 0, "wall", "charcoal", True)
        set_edge(8, x, 41, 0, "railing", "white", True)
        set_edge(8, x, 41, 0, "half_wall", "white", True, upper_half=True)  # Exposed upper maxilla gum bone!
        set_pillar(8, x, 41, "pillar", 0, "white", True)

    # C) f=9 — PROTRUDING CHEEKBONES (광대뼈), SUNKEN CHEEKS & HOLLOW SKELETAL NOSE (9-wide x=8..16, y=40..44):
    for x in range(8, 17):
        for y in range(41, 45):
            set_base(9, x, y, "floor", 0, "crimson", True)
        set_edge(9, x, 44, 2, "wall", "white" if x == 12 else "crimson", True)
    for y in range(41, 45):
        set_edge(9, 8, y, 3, "wall", "crimson", True)
        set_edge(9, 16, y, 1, "wall", "crimson", True)
    # Sunken dark crimson cheek walls at y=41:
    for x in (8, 9, 10, 11, 13, 14, 15, 16):
        ch_p = "red" if x in (10, 11, 13, 14) else "crimson"
        set_edge(9, x, 41, 0, "wall", ch_p, True)
    # PROTRUDING 3D ZYGOMATIC CHEEKBONES jutting forward onto y=40 (x=9..10 & x=14..15)!
    for cx in (9, 10, 14, 15):
        set_base(9, cx, 40, "floor", 0, "crimson", True)
        add_obj(9, cx, 40, "roof", 2, "red", solid=True)  # Angled cheek muscle slope!
        set_pillar(9, cx, 40, "horiz_pillar", 0, "white", True)  # Exposed white cheekbone arch!
    # HOLLOW TRIANGULAR SKELETAL NASAL CAVITY (x=12):
    set_edge(9, 12, 42, 0, "wall", "charcoal", True)                    # Pitch-black nasal cavity!
    set_edge(9, 12, 41, 0, "half_wall", "white", True, upper_half=True) # White protruding nasal bone bridge!
    set_pillar(9, 11, 41, "pillar", 0, "white", True)
    set_pillar(9, 13, 41, "pillar", 0, "white", True)

    # D) f=10 — MENACING DEEP-SET ALMOND EYES & FURROWED NASAL BRIDGE (9-wide x=8..16, y=41..45):
    for x in range(8, 17):
        for y in range(41, 45):
            set_base(10, x, y, "floor", 0, "crimson", True)
        set_edge(10, x, 44, 2, "wall", "white" if x == 12 else "crimson", True)
    for y in range(41, 45):
        set_edge(10, 8, y, 3, "wall", "crimson", True)
        set_edge(10, 16, y, 1, "wall", "crimson", True)
    # Outer temples (x=8,16) + furrowed center glabella (x=11,12,13):
    set_edge(10, 8, 41, 0, "wall", "crimson", True)
    set_edge(10, 16, 41, 0, "wall", "crimson", True)
    set_edge(10, 11, 41, 0, "wall", "red", True)
    set_edge(10, 12, 41, 0, "wall", "crimson", True)  # Deep angry brow furrow!
    set_edge(10, 13, 41, 0, "wall", "red", True)
    set_pillar(10, 12, 41, "pillar", 0, "white", True)
    # LEFT EYE (x=9..10, 2 tiles wide!) & RIGHT EYE (x=14..15, 2 tiles wide!):
    # Heavy scowling crimson upper eyelid (half_wall upperHalf) + deep recessed white eyeball (y=42) + sharp dark pupil + glowing glare!
    for ex in (9, 10, 14, 15):
        set_edge(10, ex, 41, 0, "half_wall", "crimson", True, upper_half=True)  # Heavy scowling eyelid slit!
        set_edge(10, ex, 42, 0, "wall", "white", True)                          # Stark white sclera staring down!
        if ex in (10, 14):
            # Piercing dark iris/pupil focused inward/downward straight at Shiganshina!
            set_pillar(10, ex, 41, "pillar", 0, "charcoal", True)
            set_attach(10, ex, 42, 0, "lantern")

    # E) f=11 — HEAVY PROTRUDING FOREHEAD BROW OVERHANG (y=40!) & TAPERED TEMPLES (7-wide x=9..15):
    #    Protruding brow slab at y=40 casts a dramatic shadow over the sunken eyes below!
    for x in range(9, 16):
        for y in range(40, 45):
            set_base(11, x, y, "floor", 0, "crimson", True)
        # Organic flayed forehead muscle: crimson anger furrow at center (x=12), red brow muscles + slim white fascia pillars!
        fh_p = "crimson" if x in (9, 12, 15) else "red"
        set_edge(11, x, 40, 0, "wall", fh_p, True)
        if x in (10, 14):
            set_pillar(11, x, 40, "pillar", 0, "white", True)
        set_edge(11, x, 44, 2, "wall", "white" if x == 12 else "crimson", True)
    for y in range(40, 45):
        set_edge(11, 9, y, 3, "wall", "crimson", True)
        set_edge(11, 15, y, 1, "wall", "crimson", True)
    # Angled temple muscle bevels at x=8 & x=16 smoothing the transition from 9-wide eyes -> 7-wide forehead:
    for y in (41, 42, 43, 44):
        add_obj(11, 8, y, "roof", 1, "crimson", solid=True)
        add_obj(11, 16, y, "roof", 3, "crimson", solid=True)

    # F) f=12 — SMOOTH ROUNDED ANATOMICAL CRANIUM DOME (3-tier curved skull tapering organically!):
    for x in range(9, 16):
        for y in range(40, 45):
            set_base(12, x, y, "floor", 0, "red", True)
    add_hipped_roof(12, 9, 15, 40, 44, paint="red", solid=True)

    # 7) EXPLOSIVE WHITE STEAM PLUMES billowing behind the Colossal Titan's neck & shoulders!
    add_obj(6, 6, 45, "sail", 2, "white")
    add_obj(6, 18, 45, "sail", 2, "white")
    add_obj(7, 8, 44, "sail", 2, "white")
    add_obj(7, 16, 44, "sail", 2, "white")

build_colossal_titan()

# ==============================================================================
# 8. ANIME SCENE #2 — HIGH-DETAIL SCULPTED WALL TITANS INSIDE CRUMBLED WALLS!
#    (Season 1 Finale / Stohess Iconic Reveal: 무너진 성벽 균열 속에서 두 눈으로
#     밖을 노려보는 고해상도 3톤(진홍/레드/화이트) 벽 거인!)
# ==============================================================================
def build_wall_titans():
    # A) ICONIC STOHESS BREACH IN WALL SINA (월 시나 남동쪽 성벽 균열 — 문과 겹치지 않는 깨끗한 5칸 폭!)
    #    Centered on y=15..17 on the SE/East face of Wall Sina, with 3-tone crimson/red/white sculpted face,
    #    heavy scowling eyelids, staring sideways eyes, skeletal nose, and jagged crumbled white stone slabs!
    breach_ys = [14, 15, 16]
    for by in breach_ys:
        bx = max(x for (x, y) in SINA_CELLS if y == by)
        for bf in (1, 2, 3):
            floors[bf]["edge"].pop(f"{bx},{by},1", None)
        if by in (14, 16):
            set_edge(1, bx, by, 1, "half_wall", "white", True)
            set_edge(3, bx, by, 1, "half_wall", "white", True, upper_half=True)
        tx = bx - 1
        for bf in (1, 2, 3):
            set_base(bf, tx, by, "floor", 0, "crimson", True)
        # Exposed white teeth & dark mouth recess (f=1):
        set_edge(1, tx, by, 1, "railing", "white", True)
        set_edge(1, tx, by, 1, "half_wall", "white", True, upper_half=True)
        set_edge(1, tx - 1, by, 1, "wall", "charcoal", True)
        set_pillar(1, tx, by, "pillar", 0, "white", True)
        # TWO MENACING SCOWLING EYES at y=14 & y=16 (heavy crimson eyelid half_wall + stark white sclera + dark pupil + glare)!
        if by in (14, 16):
            set_edge(2, tx, by, 1, "half_wall", "crimson", True, upper_half=True)
            set_edge(2, tx - 1, by, 1, "wall", "white", True)
            set_pillar(2, tx, by, "pillar", 0, "charcoal", True)
            set_attach(2, tx - 1, by, 1, "lantern")
        else:
            set_edge(2, tx, by, 1, "wall", "red", True)
            set_pillar(2, tx, by, "pillar", 0, "white", True)
        # Protruding red/crimson furrowed brow right under Wall Sina's top rampart (f=3):
        set_edge(3, tx, by, 1, "wall", "white" if by == 15 else "red", True)
        # Fallen white masonry rubble at the foot of the breach (f=0):
        set_edge(0, bx + 1, by, 3, "half_wall", "white", True)

    # B) WALL MARIA INNER WALL CUTAWAY — 2 SCULPTED 3-TONE WALL TITANS STANDING SHOULDER-TO-SHOULDER INSIDE THE WALL!
    for ty_center in (16, 20):
        wx = min(x for (x, y) in MARIA_CORE if y == ty_center)
        for dy in (-1, 0, 1):
            cy = ty_center + dy
            tx = wx + 1
            for bf in range(1, 5):
                set_base(bf, tx, cy, "floor", 0, "crimson", True)
            if dy in (-1, 1):
                set_edge(1, tx + 1, cy, 1, "half_wall", "sand", True)
                set_edge(4, tx + 1, cy, 1, "half_wall", "sand", True, upper_half=True)
            # 3-tone anatomical torso with white ribcage & spine (f=0..2):
            for bf in (0, 1, 2):
                set_edge(bf, tx, cy, 1, "wall", "white" if dy == 0 else ("red" if bf == 2 else "crimson"), True)
            # Exposed white teeth & masseter jaw (f=3):
            set_edge(3, tx, cy, 1, "railing" if dy == 0 else "wall", "white" if dy == 0 else "red", True)
            if dy == 0:
                set_edge(3, tx - 1, cy, 1, "wall", "charcoal", True)
                set_pillar(3, tx, cy, "pillar", 0, "white", True)
            # Menacing scowling TWO EYES (f=4, heavy crimson upper eyelid slit + white eyeball + dark pupil + lantern)!
            if dy in (-1, 1):
                set_edge(4, tx, cy, 1, "half_wall", "crimson", True, upper_half=True)
                set_edge(4, tx - 1, cy, 1, "wall", "white", True)
                set_pillar(4, tx, cy, "pillar", 0, "charcoal", True)
                set_attach(4, tx - 1, cy, 1, "lantern")
            else:
                set_edge(4, tx, cy, 1, "wall", "red", True)
                set_pillar(4, tx, cy, "pillar", 0, "white", True)
            set_base(5, tx, cy, "floor", 0, "sand", True)
            set_base(5, tx + 1, cy, "floor", 0, "sand", True)

build_wall_titans()

# ==============================================================================
# 9. STATS, PRESET EXPORT & FIREBASE LIVE ROOM UPLOAD (RAFT-MARIA)
# ==============================================================================
def count_floor(fl):
    return len(fl["base"]) + len(fl["edge"]) + len(fl["attach"]) + len(fl["pillar"]) + len(fl["objects"])

f0_nets = sum(1 for v in floors[0]["base"].values() if v["id"] in ("net", "adv_net"))
f0_reinf = sum(1 for v in floors[0]["base"].values() if v["id"] == "reinforced")
f0_total = len(floors[0]["base"])
tot_blocks = sum(count_floor(fl) for fl in floors)
beds = sum(1 for fl in floors for o in fl["objects"] if o["id"] == "bed")

print("Built TRUE CIRCULAR WALL MARIA + 4 PROTRUDING DISTRICTS + WALL ROSE + WALL SINA:")
print(f"  Land (1F base): {f0_total} tiles (~{f0_total*0.68:.0f} pyeong) | Reinforced: {f0_reinf} | Cross River Nets: {f0_nets}")
print(f"  Floors 1F..6F counts: {[count_floor(fl) for fl in floors]} | Total blocks: {tot_blocks}")
print(f"  Beds: {beds} | Engines: {eng_cnt}")

out_dir = os.path.join(ROOT, "presets")
os.makedirs(out_dir, exist_ok=True)
preset_path = os.path.join(out_dir, "wall_maria_shiganshina.json")
with open(preset_path, "w", encoding="utf-8") as fp:
    json.dump({"version": 2, "title": "진격의 거인 · 월 마리아 원형 삼중 방벽", "nextUid": uid_counter, "floors": floors}, fp, ensure_ascii=False, indent=2)
print("Saved preset:", preset_path)

DB_URL = "https://jeyug-bunker-default-rtdb.asia-southeast1.firebasedatabase.app"
ROOM_ID = "RAFT-MARIA"
now = int(time.time() * 1000)
room_title = "월 마리아 · 삼중 원형 방벽 (진격의 거인)"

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
        "rev": 10,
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
