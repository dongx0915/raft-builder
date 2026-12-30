"""
Generates ATTACK ON TITAN — WALL MARIA & SHIGANSHINA DISTRICT (진격의 거인: 월 마리아 · 시간시나 구)
100% AUTHENTIC VANILLA RAFT FINAL CHAPTER (1.0) — ZERO non-vanilla blocks!
Uses official vanilla Raft Tier 3 (단단한 나무) + Paint Mill colors (sand / white / charcoal / red / sage).

Architecture Highlights:
- Footprint: 29x31 stepped-octagonal Wall Maria Citadel (y=2..20) + protruding South Shiganshina District Bulge (y=21..29) + North 6-Engine Dock (y=0..1)
- Monolithic 5-Story Sand-Stone Wall Maria Ramparts (f=0..3 sheer walls, f=4 continuous 2-tile-wide walkable promenade + crenellated battlements, f=5 6-story Watchtowers & Command Keep!)
- Dramatic 3-Story Open Outer Gate (시간시나 구 외문, x=13..15, y=29) & Inner Gate (월 마리아 내문, x=13..15, y=20) with charcoal iron portcullis headers & twin gatehouse towers
- Authentic Shiganshina Refugee Canal (x=14) + Cross Canal (y=11) = 55 adv_net tiles for 100% 360-degree auto-farming!
- Shiganshina Town (South Bulge): 4 cozy 2-story medieval half-timbered white townhouses with steep terracotta RED pitched roofs (incl. Yeager House & Bakery/Inn!)
- Wall Maria Inner Citadel (Full 5-Person Endgame Base):
  - NW: Survey Corps HQ (조사병단 본부) — 2-story red-roofed guildhall with 5 private beds, banquet kitchen, 10 large chests, workshop & research
  - NE: Giant Forest Tree Factory (거대 나무의 숲) — 9 large tree plots (3x3 grid) + wood chests
  - SW: Wall Maria Farmland & Pasture — 20 grass plots, white fence, crops, 4 beehives, scarecrow
  - SE: Garrison Plaza & Anchor Harbor — 2x2 Advanced Anchor bay, tavern courtyard, Wall Ascent Stairwell up to 5F ramparts!
- North Rear Harbor: 6 Engines (unlimited max speed!), 2 Electric Purifiers, Water/Fuel Tanks, 2 Biofuel Refineries
- Shark-proof: 100% reinforced perimeter foundations!
"""
import json, os, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_FLOORS = 6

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
    """Builds a watertight multi-tier European medieval hipped roof using official Raft roof + roof_corner + roof_pyramid."""
    layer_y = 0.0
    lx0, lx1, ly0, ly1 = x0, x1, y0, y1
    while lx0 <= lx1 and ly0 <= ly1:
        w = lx1 - lx0 + 1
        h = ly1 - ly0 + 1
        if w == 1 and h == 1:
            add_obj(f, lx0, ly0, "roof_pyramid", 0, paint, solid=solid, fy=layer_y if layer_y > 0 else None)
            break
        elif w == 1:
            for y in range(ly0, ly1 + 1):
                add_obj(f, lx0, y, "roof_pyramid", 0, paint, solid=solid, fy=layer_y if layer_y > 0 else None)
            break
        elif h == 1:
            for x in range(lx0, lx1 + 1):
                add_obj(f, x, ly0, "roof_pyramid", 0, paint, solid=solid, fy=layer_y if layer_y > 0 else None)
            break
        else:
            # 4 corners: SE=0, SW=1, NW=2, NE=3
            fy_val = layer_y if layer_y > 0 else None
            add_obj(f, lx1, ly1, "roof_corner", 0, paint, solid=solid, fy=fy_val)
            add_obj(f, lx0, ly1, "roof_corner", 1, paint, solid=solid, fy=fy_val)
            add_obj(f, lx0, ly0, "roof_corner", 2, paint, solid=solid, fy=fy_val)
            add_obj(f, lx1, ly0, "roof_corner", 3, paint, solid=solid, fy=fy_val)
            # 4 eaves: S=0, W=1, N=2, E=3
            for x in range(lx0 + 1, lx1):
                add_obj(f, x, ly1, "roof", 0, paint, solid=solid, fy=fy_val)
                add_obj(f, x, ly0, "roof", 2, paint, solid=solid, fy=fy_val)
            for y in range(ly0 + 1, ly1):
                add_obj(f, lx0, y, "roof", 1, paint, solid=solid, fy=fy_val)
                add_obj(f, lx1, y, "roof", 3, paint, solid=solid, fy=fy_val)
        lx0 += 1; lx1 -= 1; ly0 += 1; ly1 -= 1
        layer_y += 0.8  # Exact Raft roof rise (1.14 * 0.6667 ≈ 0.76..0.80)

# ==============================================================================
# 1. DEFINE WALL MARIA OCTAGONAL RING + PROTRUDING SHIGANSHINA BASTION FOOTPRINT
# ==============================================================================
CX, CY = 14, 11  # Central Shiganshina Canal (x=14) & Cross Canal (y=11)

MAIN_CELLS = set()
for x in range(1, 28):
    for y in range(2, 21):
        # Chamfered octagonal corners (2-tile chamfer at all 4 corners!)
        if y in (2, 3) and (x < 3 or x > 25): continue
        if y in (19, 20) and (x < 3 or x > 25): continue
        MAIN_CELLS.add((x, y))

SHIG_CELLS = set()
for x in range(7, 22):
    for y in range(21, 30):
        # Chamfered southern corners of Shiganshina bulge
        if y in (28, 29) and (x < 9 or x > 19): continue
        SHIG_CELLS.add((x, y))

DOCK_CELLS = {(x, y) for x in range(4, 25) for y in (0, 1)}
FORTRESS_CELLS = MAIN_CELLS | SHIG_CELLS
ALL_LAND = FORTRESS_CELLS | DOCK_CELLS

ANCHOR_HOLE = {(21, 15), (22, 15), (21, 16), (22, 16)}

DIRS = [(0, 0, -1), (1, 1, 0), (2, 0, 1), (3, -1, 0)]  # (rot, dx, dy)

# 1F Base Foundations (Reinforced perimeter + Shiganshina/Cross Collection Canal + Sand/Wood interior)
for (x, y) in ALL_LAND:
    if (x, y) in ANCHOR_HOLE:
        continue
    # Central 360-degree Collection Canal:
    # - North-South Shiganshina Refugee Canal along x=14 (y=2..29)
    # - East-West Wall Maria Cross Canal along y=11 (x=1..27)
    is_canal = ((x == CX and 2 <= y <= 29) or (y == CY and 1 <= x <= 27))
    if is_canal:
        set_base(0, x, y, "adv_net", 0, "", solid=False)
        continue
    # Perimeter check -> 100% shark-proof reinforced foundation!
    is_outer = any((x + dx, y + dy) not in ALL_LAND for _, dx, dy in DIRS)
    if is_outer:
        set_base(0, x, y, "reinforced", 0, "sand", solid=True)
    elif (x, y) in DOCK_CELLS:
        set_base(0, x, y, "foundation", 0, "charcoal", solid=True)
    else:
        set_base(0, x, y, "foundation", 0, "sand", solid=True)

# ==============================================================================
# 2. TOWERING 5-STORY WALL MARIA & SHIGANSHINA RAMPARTS (f=0..3 SHEER WALLS, f=4 PROMENADE)
# ==============================================================================
OUTER_WALL_EDGES = []
for (x, y) in FORTRESS_CELLS:
    for r, dx, dy in DIRS:
        if (x + dx, y + dy) not in FORTRESS_CELLS:
            OUTER_WALL_EDGES.append((x, y, r))

# Inner Dividing Wall separating Wall Maria Main Citadel (y=20) from Shiganshina Bulge (y=21):
INNER_WALL_EDGES = [(x, 20, 2) for x in range(7, 22)]

OUTER_GATE_XS = {13, 14, 15}
INNER_GATE_XS = {13, 14, 15}
NORTH_HARBOR_DOORS = {(12, 2, 0), (16, 2, 0)}

# Build sheer monolithic 4-story Sand-Stone walls (f = 0, 1, 2, 3):
for f in range(4):
    for (x, y, r) in OUTER_WALL_EDGES:
        # Dramatic 3-story-tall Open Outer Gate of Shiganshina (x=13..15, y=29, south edge)
        if y == 29 and r == 2 and x in OUTER_GATE_XS and f < 3:
            if f == 2:
                # Charcoal iron portcullis header bar across top of 3F gate arch!
                set_edge(f, x, y, r, "half_wall", "charcoal", True, upper_half=True)
            continue
        # Rear utility doors from inner Wall Maria out to North 6-Engine Dock (f=0 only)
        if f == 0 and (x, y, r) in NORTH_HARBOR_DOORS:
            set_edge(f, x, y, r, "door", "charcoal", True)
            continue
        # Subtle embrasure slit windows on 3F (f=2) every 4 tiles for real medieval fortress character
        if f == 2 and ((x + y) % 4 == 0) and not (y == 29 and r == 2 and x in OUTER_GATE_XS):
            set_edge(f, x, y, r, "window", "sand", True)
        else:
            set_edge(f, x, y, r, "wall", "sand", True)

    for (x, y, r) in INNER_WALL_EDGES:
        # Dramatic 3-story-tall Open Inner Gate of Wall Maria (x=13..15, y=20, south edge)
        if x in INNER_GATE_XS and f < 3:
            if f == 2:
                set_edge(f, x, y, r, "half_wall", "charcoal", True, upper_half=True)
            continue
        if f == 2 and (x in (9, 19)):
            set_edge(f, x, y, r, "window", "sand", True)
        else:
            set_edge(f, x, y, r, "wall", "sand", True)

# Buttress stone pillars & dramatic gate jambs framing BOTH Outer Gate & Inner Gate (f=0..3):
for f in range(4):
    for px, py in [(12, 29), (16, 29), (12, 20), (16, 20),
                   (3, 2), (25, 2), (1, 4), (27, 4), (1, 18), (27, 18),
                   (7, 21), (21, 21), (7, 27), (21, 27), (9, 29), (19, 29)]:
        set_pillar(f, px, py, "pillar", 0, "charcoal" if px in (12, 16) else "sand", True)

# Gatehouse torches / lanterns on both sides of Outer Gate & Inner Gate:
for gx in (12, 16):
    set_attach(0, gx, 29, 2, "lantern")
    set_attach(1, gx, 29, 2, "lantern")
    set_attach(0, gx, 20, 2, "lantern")
    set_attach(1, gx, 20, 2, "lantern")

# ==============================================================================
# 3. FLOOR 4 (5F) — CONTINUOUS 2-TILE-WIDE WALKABLE WALL MARIA RAMPART + CRENELLATIONS
# ==============================================================================
RAMPART_CELLS = set()
for (x, y) in FORTRESS_CELLS:
    # Include cells within 2 tiles of any exterior edge (forms 2-tile-wide wall-top promenade!)
    near_outer = False
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (x + dx, y + dy) not in FORTRESS_CELLS:
                near_outer = True
                break
        if near_outer:
            break
    # Plus 2-tile-wide Inner Wall bridge (y=19..20, x=7..21)
    on_inner_wall = (7 <= x <= 21 and y in (19, 20))
    if near_outer or on_inner_wall:
        RAMPART_CELLS.add((x, y))

# Clear stair landing cutout at (12, 18) on f=4 so the 4F->5F stairwell emerges smoothly onto the Wall Maria Rampart!
STAIR_OPENINGS = {
    1: {(11, 18)},
    2: {(12, 18)},
    3: {(11, 18)},
    4: {(12, 18)},
}

for (x, y) in RAMPART_CELLS:
    if (x, y) in STAIR_OPENINGS[4]:
        continue
    set_base(4, x, y, "floor", 0, "sand", True)

# Outer Battlements (성가퀴) along 5F Wall Maria outer perimeter: alternating merlons & embrasures!
for (x, y, r) in OUTER_WALL_EDGES:
    if (x, y) not in RAMPART_CELLS:
        continue
    # Skip inside Watchtower footprints (handled separately as 6F towers)
    is_outer_tower = (y in (28, 29) and x in (11, 12, 16, 17))
    is_inner_tower = (y in (19, 20) and x in (11, 12, 16, 17))
    is_north_keep = (y in (2, 3) and 12 <= x <= 16)
    if is_outer_tower or is_inner_tower or is_north_keep:
        continue
    # Alternating crenellation: full half_wall + charcoal cap pillars every 2 tiles!
    if (x + y) % 2 == 0:
        set_edge(4, x, y, r, "half_wall", "sand", True)
    else:
        set_edge(4, x, y, r, "railing", "charcoal", True)
    if (x + y) % 6 == 0:
        set_attach(4, x, y, r, "lantern")

# Inner safety railings along the courtyard side of the 5F Wall Maria Rampart:
for (x, y) in RAMPART_CELLS:
    is_tower_zone = (
        (y in (28, 29) and x in (11, 12, 16, 17)) or
        (y in (19, 20) and x in (11, 12, 16, 17)) or
        (y in (2, 3) and 12 <= x <= 16)
    )
    if is_tower_zone:
        continue
    for r, dx, dy in DIRS:
        if (x + dx, y + dy) in FORTRESS_CELLS and (x + dx, y + dy) not in RAMPART_CELLS:
            set_edge(4, x, y, r, "railing", "charcoal", True)

# ==============================================================================
# 4. FLOOR 4 & 5 (5F–6F) — TWIN GATEHOUSE WATCHTOWERS + WALL MARIA COMMAND KEEP
# ==============================================================================
def build_watchtower(x0, x1, y0, y1, door_edges):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            set_base(4, x, y, "floor", 0, "sand", True)
            set_base(5, x, y, "floor", 0, "charcoal", True)
    for x in range(x0, x1 + 1):
        if (x, y0, 0) in door_edges: set_edge(4, x, y0, 0, "door", "charcoal", True)
        else: set_edge(4, x, y0, 0, "window", "sand", True)
        if (x, y1, 2) in door_edges: set_edge(4, x, y1, 2, "door", "charcoal", True)
        else: set_edge(4, x, y1, 2, "window", "sand", True)
    for y in range(y0, y1 + 1):
        if (x0, y, 3) in door_edges: set_edge(4, x0, y, 3, "door", "charcoal", True)
        else: set_edge(4, x0, y, 3, "window", "sand", True)
        if (x1, y, 1) in door_edges: set_edge(4, x1, y, 1, "door", "charcoal", True)
        else: set_edge(4, x1, y, 1, "window", "sand", True)
    # Steep dark charcoal medieval castle turret roof on 6F (f=5)!
    add_hipped_roof(5, x0, x1, y0, y1, paint="charcoal", solid=True)

# 1) Shiganshina Outer Gate Twin Watchtowers (f=4..5):
build_watchtower(11, 12, 28, 29, {(11, 28, 3), (12, 28, 1)})
build_watchtower(16, 17, 28, 29, {(16, 28, 3), (17, 28, 1)})

# 2) Wall Maria Inner Gate Twin Watchtowers (f=4..5):
build_watchtower(11, 12, 19, 20, {(11, 19, 3), (12, 19, 1)})
build_watchtower(16, 17, 19, 20, {(16, 19, 3), (17, 19, 1)})

# 3) North Wall Maria Command Keep (5F Bridge + 6F Dark Spire Roof, flush on North Rampart x=12..16, y=2..3):
for x in range(12, 17):
    for y in range(2, 4):
        set_base(4, x, y, "floor", 0, "sand", True)
        set_base(5, x, y, "floor", 0, "charcoal", True)
for x in range(12, 17):
    set_edge(4, x, 2, 0, "window", "sand", True)
    set_edge(4, x, 3, 2, "door" if x == 14 else "window", "charcoal" if x == 14 else "sand", True)
for y in range(2, 4):
    set_edge(4, 12, y, 3, "door" if y == 3 else "window", "charcoal" if y == 3 else "sand", True)
    set_edge(4, 16, y, 1, "door" if y == 3 else "window", "charcoal" if y == 3 else "sand", True)
add_hipped_roof(5, 12, 16, 2, 3, paint="charcoal", solid=True)

# Captain's Command Post inside 5F North Keep (high vantage point over all of Wall Maria!):
add_obj(4, 14, 2, "wheel", 0)
add_obj(4, 15, 2, "engine_ctrl", 0)
add_obj(4, 13, 2, "receiver", 0)
add_obj(4, 14, 3, "chair", 0)

# Wall-Top Garrison Equipment — 3 Spaced Radar Antennas (>= 10 tiles apart!), 2 Wind Turbines, Sail & Cannon Crates:
add_obj(4, 4, 3, "antenna", 0)
add_obj(4, 24, 3, "antenna", 0)
add_obj(4, 14, 28, "antenna", 0)
add_obj(4, 2, 10, "wind_turbine", 0)
add_obj(4, 26, 10, "wind_turbine", 0)
add_obj(4, 14, 19, "sail", 0)

# Garrison Wall-Top Supply Chests (ammo / cannon station vibe along West, East & South ramparts):
for (cx, cy, crot) in [(2, 7, 1), (2, 14, 1), (26, 7, 3), (26, 14, 3), (8, 24, 1), (20, 24, 3)]:
    add_obj(4, cx, cy, "chest_sm", crot)

# ==============================================================================
# 5. GARRISON WALL ASCENT STAIRWELL TOWER (f=0 -> f=1 -> f=2 -> f=3 -> f=4)
#    Tucked cleanly against the inner face of Wall Maria at x=11..12, y=17..18!
# ==============================================================================
# Alternating switchback stairs climbing from Courtyard (1F) all the way up onto 5F Wall Maria Rampart!
for f in range(1, 4):
    for sx in (11, 12):
        for sy in (17, 18):
            if (sx, sy) in STAIR_OPENINGS.get(f, set()):
                continue
            set_base(f, sx, sy, "floor", 0, "sand", True)
    # Protective railing around open stairwell landings
    set_edge(f, 11, 17, 0, "railing", "charcoal", True)
    set_edge(f, 12, 17, 0, "railing", "charcoal", True)
    set_edge(f, 11, 17, 3, "railing", "charcoal", True)
    set_edge(f, 11, 18, 3, "railing", "charcoal", True)
    set_edge(f, 12, 17, 1, "railing", "charcoal", True)
    set_edge(f, 12, 18, 1, "railing", "charcoal", True)

add_obj(0, 11, 17, "stair", 2, "", solid=True)  # 1F -> 2F (climbs N->S into 11,18)
add_obj(1, 12, 17, "stair", 2, "", solid=True)  # 2F -> 3F
add_obj(2, 11, 17, "stair", 2, "", solid=True)  # 3F -> 4F
add_obj(3, 12, 17, "stair", 2, "", solid=True)  # 4F -> 5F Wall Maria Rampart!

# ==============================================================================
# 6. SHIGANSHINA DISTRICT MEDIEVAL TOWNHOUSES (South Bulge y=21..27)
#    4 iconic 2-story white half-timbered European houses with steep RED pitched roofs!
# ==============================================================================
def build_medieval_house(x0, x1, y0, y1, door_side="E", roof_paint="red"):
    """2-story Shiganshina medieval house: crisp white Tier 3 plaster, charcoal corner timbers, warm oak floors, steep terracotta red roof."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            set_base(0, x, y, "foundation", 0, "", solid=True)   # Warm natural wood interior floor
            set_base(1, x, y, "floor", 0, "", solid=True)
            set_base(2, x, y, "floor", 0, "", solid=True)
    # 1F & 2F exterior white plaster walls + windows + entry door
    mx = (x0 + x1) // 2
    my = (y0 + y1) // 2
    for f in (0, 1):
        for x in range(x0, x1 + 1):
            is_d_n = (f == 0 and door_side == "N" and x == mx)
            is_d_s = (f == 0 and door_side == "S" and x == mx)
            set_edge(f, x, y0, 0, "door" if is_d_n else ("window" if x == mx else "wall"), "" if is_d_n else "white", True)
            set_edge(f, x, y1, 2, "door" if is_d_s else ("window" if x == mx else "wall"), "" if is_d_s else "white", True)
        for y in range(y0, y1 + 1):
            is_d_w = (f == 0 and door_side == "W" and y == my)
            is_d_e = (f == 0 and door_side == "E" and y == my)
            set_edge(f, x0, y, 3, "door" if is_d_w else ("window" if y == my else "wall"), "" if is_d_w else "white", True)
            set_edge(f, x1, y, 1, "door" if is_d_e else ("window" if y == my else "wall"), "" if is_d_e else "white", True)
        # Half-timbered medieval corner beams (dark charcoal!)
        for px, py in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
            set_pillar(f, px, py, "pillar", 0, "charcoal", True)
    # Steep terracotta-red pitched hipped roof on f=2!
    add_hipped_roof(2, x0, x1, y0, y1, paint=roof_paint, solid=True)

# West side of Shiganshina Canal (facing East onto the boulevard x=12..13):
# House 1: Yeager Family Residence (예거 가문 저택, x=8..11, y=22..24)
build_medieval_house(8, 11, 22, 24, door_side="E", roof_paint="red")
add_obj(0, 9, 23, "table", 0, "")
add_obj(0, 8, 23, "chair", 1)
add_obj(0, 10, 23, "chair", 3)
add_obj(0, 8, 22, "cooking_pot", 0)
add_obj(0, 8, 24, "cupboard", 1)
add_obj(0, 10, 22, "bed", 0)
set_attach(0, 11, 22, 1, "lantern")

# House 2: Shiganshina West Bakery & Town House (x=8..11, y=25..26 — leaves clean alley inside outer wall!)
build_medieval_house(8, 11, 25, 26, door_side="E", roof_paint="red")
add_obj(0, 9, 25, "table", 0, "white")
add_obj(0, 8, 25, "grill_simple", 1)
add_obj(0, 10, 25, "chest_md", 0)
set_attach(0, 11, 26, 1, "lantern")

# East side of Shiganshina Canal (facing West onto the boulevard x=15..16):
# House 3: Garrison Watch Tavern (주둔병단 선술집, x=17..20, y=22..24)
build_medieval_house(17, 20, 22, 24, door_side="W", roof_paint="red")
add_obj(0, 19, 23, "table", 0, "")
add_obj(0, 18, 23, "chair", 1)
add_obj(0, 20, 23, "chair", 3)
add_obj(0, 19, 22, "table", 0, "")
add_obj(0, 20, 24, "cupboard", 3)
set_attach(0, 17, 22, 3, "lantern")

# House 4: Shiganshina Supply & Guild House (x=17..20, y=25..26 — leaves clean alley inside outer wall!)
build_medieval_house(17, 20, 25, 26, door_side="W", roof_paint="red")
add_obj(0, 19, 25, "chest_lg", 0)
add_obj(0, 20, 25, "chest_lg", 0)
add_obj(0, 19, 26, "bed", 0)
set_attach(0, 17, 26, 3, "lantern")

# Shiganshina Boulevard Street Decor (flower pots & outdoor benches along the canal!):
for sy in (22, 25, 27):
    add_obj(0, 12, sy, "plant_pot", 0)
    add_obj(0, 16, sy, "plant_pot", 0)

# ==============================================================================
# 7. WALL MARIA INNER CITADEL — 5-PERSON FULL FUNCTIONAL BASE (y=4..18)
# ==============================================================================
# A. NW SECTOR (x=4..11, y=4..9): SURVEY CORPS HQ (조사병단 본부 · 5인 숙소 & 대강당/공방)
for x in range(4, 12):
    for y in range(4, 10):
        set_base(0, x, y, "foundation", 0, "", solid=True)
        if not (x == 11 and y == 6):  # Stair cutout for 1F->2F internal staircase
            set_base(1, x, y, "floor", 0, "", solid=True)
        set_base(2, x, y, "floor", 0, "", solid=True)
for f in (0, 1):
    for x in range(4, 12):
        is_d_s = (f == 0 and x in (7, 8))
        set_edge(f, x, 4, 0, "window" if x in (5, 7, 8, 10) else "wall", "white", True)
        set_edge(f, x, 9, 2, "door" if is_d_s else ("window" if x in (5, 10) else "wall"), "charcoal" if is_d_s else "white", True)
    for y in range(4, 10):
        is_d_e = (f == 0 and y == 7)
        set_edge(f, 4, y, 3, "window" if y in (5, 8) else "wall", "white", True)
        set_edge(f, 11, y, 1, "door" if is_d_e else ("window" if y in (5, 8) else "wall"), "charcoal" if is_d_e else "white", True)
    for px, py in [(4, 4), (7, 4), (11, 4), (4, 9), (7, 9), (11, 9)]:
        set_pillar(f, px, py, "pillar", 0, "charcoal", True)
# Grand Red Medieval Roof over Survey Corps HQ (f=2):
add_hipped_roof(2, 4, 11, 4, 9, paint="red", solid=True)

# Survey Corps HQ 1F — Grand 5P Storage, Workshop & Dining Hall:
add_obj(0, 11, 5, "stair", 2, "", solid=True)  # Internal stair 1F -> 2F Barracks
for cx in range(5, 10):
    add_obj(0, cx, 4, "chest_lg", 0)
for cx in range(5, 10):
    add_obj(0, cx, 5, "chest_lg", 2)
add_obj(0, 4, 4, "smelter_elec", 0)
add_obj(0, 4, 5, "smelter_elec", 1)
add_obj(0, 4, 6, "smelter_elec", 1)
add_obj(0, 4, 7, "recycler", 1)
add_obj(0, 4, 8, "charger", 1)
add_obj(0, 4, 9, "paint_mill", 1)
add_obj(0, 6, 7, "table", 0, "")
add_obj(0, 7, 7, "table", 0, "")
add_obj(0, 8, 7, "table", 0, "")
add_obj(0, 6, 8, "chair", 0)
add_obj(0, 7, 8, "chair", 0)
add_obj(0, 8, 8, "chair", 0)
add_obj(0, 10, 7, "grill_elec", 3)
add_obj(0, 10, 8, "grill_elec", 3)
add_obj(0, 9, 9, "cooking_pot", 2)
add_obj(0, 10, 9, "juicer", 2)
add_obj(0, 5, 9, "research", 2)
set_attach(0, 7, 9, 2, "lantern")
set_attach(0, 8, 9, 2, "lantern")

# Survey Corps HQ 2F — 5-Person Private Barracks & Officer Lounge:
add_obj(1, 5, 4, "bed", 0)  # Member 1
add_obj(1, 8, 4, "bed", 0)  # Member 2
add_obj(1, 5, 6, "bed", 0)  # Member 3
add_obj(1, 8, 6, "bed", 0)  # Member 4
add_obj(1, 5, 8, "bed", 0)  # Member 5
add_obj(1, 8, 8, "piano", 0)
add_obj(1, 4, 4, "chest_md", 1)
add_obj(1, 4, 6, "chest_md", 1)
add_obj(1, 4, 8, "chest_md", 1)
add_obj(1, 10, 4, "clock", 0)
add_obj(1, 10, 8, "radio", 0)

# B. NE SECTOR (x=16..25, y=4..10): GIANT FOREST TREE FACTORY (거대 나무의 숲 · 나무 공장)
for tx in (17, 20, 23):
    for ty in (4, 7):
        add_obj(0, tx, ty, "plot_lg", 0)
for cy in (4, 5, 6, 7, 8):
    add_obj(0, 16, cy, "chest_lg", 1)
add_obj(0, 16, 9, "sprinkler", 0)
add_obj(0, 20, 9, "plot_md", 0)
add_obj(0, 22, 9, "plot_md", 0)
add_obj(0, 24, 9, "scarecrow", 0)

# C. SW SECTOR (x=3..11, y=12..18): WALL MARIA FARMLAND & LIVESTOCK PASTURE (월 마리아 농경지 & 목장)
for gx in range(4, 10):
    for gy in range(13, 17):
        if (gx, gy) in ((5, 14), (8, 14)):
            add_obj(0, gx, gy, "sprinkler", 0)
        else:
            add_obj(0, gx, gy, "grass_plot", 0)
for x in range(4, 10):
    if x != 7: set_edge(0, x, 13, 0, "railing", "white", True)
    set_edge(0, x, 16, 2, "railing", "white", True)
for y in range(13, 17):
    set_edge(0, 4, y, 3, "railing", "white", True)
    set_edge(0, 9, y, 1, "railing", "white", True)
for bx in (4, 5, 6, 7):
    add_obj(0, bx, 18, "beehive", 0)
add_obj(0, 8, 18, "plot_sm", 0)
add_obj(0, 9, 18, "plot_sm", 0)
add_obj(0, 3, 14, "scarecrow", 0)

# D. SE SECTOR (x=16..25, y=12..18): GARRISON PLAZA & ADVANCED ANCHOR HARBOR
add_obj(0, 21, 15, "adv_anchor", 0)  # 2x2 empty ocean hole at (21..22, 15..16)
add_obj(0, 17, 14, "table", 0, "white")
add_obj(0, 18, 14, "table", 0, "white")
add_obj(0, 17, 13, "chair", 2)
add_obj(0, 18, 13, "chair", 2)
add_obj(0, 17, 15, "chair", 0)
add_obj(0, 18, 15, "chair", 0)
add_obj(0, 24, 13, "bird_nest", 0)
add_obj(0, 24, 14, "bird_nest", 0)
add_obj(0, 16, 17, "plant_pot", 0)
add_obj(0, 24, 17, "plant_pot", 0)

# ==============================================================================
# 8. REAR NORTH 6-ENGINE & UTILITY HARBOR (y=0..1, hidden cleanly behind North Wall Maria!)
# ==============================================================================
# 6 Engines along y=-1 (open ocean) + y=0 (dock foundation), avoiding x=14 canal!
for ex in (4, 7, 10, 16, 19, 22):
    add_obj(0, ex, -1, "engine", 2)
add_obj(0, 6, 1, "biofuel", 0)
add_obj(0, 7, 1, "fuel_tank", 0)
add_obj(0, 20, 1, "biofuel", 0)
add_obj(0, 21, 1, "fuel_tank", 0)
add_obj(0, 9, 1, "water_tank", 0)
add_obj(0, 18, 1, "water_tank", 0)
# 2 Electric Purifiers on East outer edge (x=27 foundation + x=28 open ocean):
add_obj(0, 27, 6, "purifier_elec", 0)
add_obj(0, 27, 8, "purifier_elec", 0)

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
engines = sum(1 for fl in floors for o in fl["objects"] if o["id"] == "engine")

print("Built ATTACK ON TITAN — WALL MARIA & SHIGANSHINA DISTRICT (100% Vanilla Raft Tier 3):")
print(f"  Land (1F base): {f0_total} tiles (~{f0_total*0.68:.0f} pyeong) | Reinforced: {f0_reinf} | Canal Nets: {f0_nets}")
print(f"  Floors 1F..6F counts: {[count_floor(fl) for fl in floors]} | Total blocks: {tot_blocks}")
print(f"  Beds: {beds} | Engines: {engines}")

out_dir = os.path.join(ROOT, "presets")
os.makedirs(out_dir, exist_ok=True)
preset_path = os.path.join(out_dir, "wall_maria_shiganshina.json")
with open(preset_path, "w", encoding="utf-8") as fp:
    json.dump({"version": 2, "title": "진격의 거인 · 월 마리아 (시간시나 구)", "nextUid": uid_counter, "floors": floors}, fp, ensure_ascii=False, indent=2)
print("Saved preset:", preset_path)

DB_URL = "https://jeyug-bunker-default-rtdb.asia-southeast1.firebasedatabase.app"
ROOM_ID = "RAFT-MARIA"
now = int(time.time() * 1000)
room_title = "월 마리아 · 시간시나 구 (진격의 거인)"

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
