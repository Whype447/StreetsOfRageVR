"""Rounds 5 to 7: the ship, the factory and the freight elevator. New scenery drawn by code around the
original's own art; z grows towards you (the street is about 290 to 480)."""
import math, random
import numpy as np

RED = (255, 60, 50); WARM = (255, 214, 140); WHITE = (220, 235, 255)


# ---------------- pictures
def pictures(atlas):
    from city import sheet, fill, glyph, SOLID
    rng = np.random.default_rng(57); add = atlas.add
    def rough(s, odds, *cols):
        r = rng.random(s.shape[:2]); lo = 0
        for c, p in zip(cols, odds): s[(r >= lo) & (r < lo + p), :3] = c; lo += p
        return s
    def plates(base, lit, dark, rivet, w=64, h=64):
        """Riveted steel, two plates high."""
        s = rough(sheet(w, h, base), (.08, .05), tuple(int(c * .86) for c in base), tuple(min(255, int(c * 1.12)) for c in base))
        for y in range(0, h, 32): fill(s, 0, y, w, y + 1, lit); fill(s, 0, y + 30, w, y + 32, dark)
        fill(s, 0, 0, 1, h, lit); fill(s, w - 2, 0, w, h, dark)
        for x in range(5, w, 9):
            for y in range(4, h, 32): fill(s, x, y, x + 2, y + 2, rivet); fill(s, x, y + 21, x + 2, y + 23, rivet)
        return s
    # the ship
    add("s_teal", plates((62, 100, 100), (104, 152, 148), (28, 56, 60), (96, 140, 138)))
    add("s_white", plates((128, 134, 140), (172, 178, 184), (78, 84, 96), (152, 158, 166)))
    add("s_hull", plates((26, 32, 46), (46, 56, 74), (12, 14, 24), (48, 58, 78)))
    add("s_red", plates((120, 30, 24), (170, 62, 48), (64, 10, 12), (164, 66, 52)))
    s = sheet(64, 64, (124, 78, 40))                         # deck planks, running along the ship
    for y in range(0, 64, 8):
        fill(s, 0, y, 64, y + 7, ((150, 104, 56), (136, 90, 48), (160, 114, 62), (128, 84, 46))[y // 8 % 4]); fill(s, 0, y + 7, 64, y + 8, (40, 22, 14)); x = (y * 37 // 8) % 64; fill(s, x, y, x + 1, y + 7, (66, 38, 22))
    add("s_deck", rough(s, (.07, .05), (112, 72, 40), (170, 126, 74)))
    s = sheet(48, 104, (92, 100, 108)); fill(s, 0, 0, 48, 104, (150, 156, 162)); fill(s, 4, 4, 44, 100, (56, 34, 26)); fill(s, 6, 6, 42, 98, (110, 66, 40)); fill(s, 6, 6, 42, 7, (156, 100, 60))      # a cabin door
    for y, h in ((52, 18), (76, 18)): fill(s, 10, y, 38, y + h, (84, 48, 30)); fill(s, 11, y + 1, 37, y + h - 1, (120, 74, 44))
    yy, xx = np.mgrid[0:104, 0:48]; r = np.hypot(xx - 23.5, yy - 28); s[r < 14, :3] = (196, 152, 70); s[r < 11, :3] = (255, 206, 120); s[(r < 11) & (xx - 23 + yy - 28 < -8), :3] = (255, 236, 184); fill(s, 36, 58, 39, 62, (220, 184, 90)); add("s_door", s)
    for name, glass in (("s_port", (255, 200, 110)), ("s_port_x", (22, 34, 52))):
        s = sheet(28, 28); yy, xx = np.mgrid[0:28, 0:28]; r = np.hypot(xx - 13.5, yy - 13.5)
        s[r < 14] = (74, 60, 34, SOLID); s[r < 13] = (190, 146, 66, SOLID); s[r < 10] = (60, 42, 24, SOLID); s[r < 9] = (*glass, SOLID); s[(r < 9) & (xx - yy > 6)] = (*(min(255, c + 26) for c in glass), SOLID); add(name, s)
    s = sheet(64, 44, (150, 156, 162)); fill(s, 3, 3, 61, 41, (50, 54, 62)); fill(s, 5, 5, 59, 39, (255, 196, 104)); fill(s, 5, 5, 59, 12, (255, 226, 156)); fill(s, 31, 3, 33, 41, (50, 54, 62))      # a saloon window
    for x in range(5, 59): fill(s, x, 5, x + 1, 5 + (10 + (x % 7) if x < 13 or x > 50 else 3), (150, 40, 44) if x % 3 else (112, 24, 34))
    add("s_win", s)
    s = sheet(64, 34)                                        # white rail with thin bars
    fill(s, 0, 0, 64, 3, (196, 206, 206)); fill(s, 0, 3, 64, 4, (90, 110, 112))
    for y in (13, 23): fill(s, 0, y, 64, y + 1, (150, 164, 166))
    for x in (0, 32): fill(s, x, 0, x + 3, 34, (176, 188, 190)); fill(s, x + 3, 4, x + 4, 34, (80, 96, 100))
    add("s_rail", s)
    s = sheet(40, 40); yy, xx = np.mgrid[0:40, 0:40]; r = np.hypot(xx - 19.5, yy - 19.5); a = np.degrees(np.arctan2(yy - 19.5, xx - 19.5)) % 90      # life ring
    on = (r < 19) & (r > 10); s[on] = (214, 40, 36, SOLID); s[on & ((a > 32) & (a < 58))] = (232, 226, 214, SOLID); s[on & (r > 17.5)] = (120, 16, 20, SOLID); add("s_ring", s)
    s = sheet(190, 26, (128, 134, 140))
    for i, c in enumerate("  NIGHT STAR"):
        if c not in " ": glyph(s, c, 5 + i * 12, 6, 2, (24, 30, 44), SOLID)
    add("s_name", s)

    # the factory
    add("f_steel", plates((44, 44, 92), (92, 92, 164), (18, 18, 44), (108, 108, 180))); add("f_dark", plates((20, 20, 40), (38, 38, 70), (8, 8, 18), (42, 42, 76))); add("f_brown", plates((92, 62, 32), (134, 94, 52), (48, 30, 18), (140, 100, 60)))
    s = sheet(64, 64, (52, 52, 86))                          # floor grating
    for y in range(0, 64, 8): fill(s, 0, y, 64, y + 3, (92, 92, 140)); fill(s, 0, y + 3, 64, y + 5, (22, 22, 40)); fill(s, (y * 3) % 64, y, (y * 3) % 64 + 2, y + 8, (120, 120, 168))
    add("f_grate", rough(s, (.05,), (40, 40, 66)))
    s = sheet(64, 16, (206, 206, 214))                       # red and white warning stripes
    for y in range(16):
        for x in range(64):
            if (x + y) // 16 % 2: s[y, x, :3] = (150, 34, 26)
    add("f_warn", rough(s, (.08,), (110, 90, 90)))
    s = sheet(64, 128, (30, 26, 40))                         # a tall factory window, evening glow through dirty panes
    for y in range(4, 124, 15):
        for x in range(4, 60, 14):
            c = rng.random(); g = 1 - y / 150; col = (int(250 * g + 20), int(120 * g + 30), int(50 * g + 30)); fill(s, x, y, x + 12, y + 13, (18, 20, 34) if c < .16 else tuple(min(250, int(q * (.8 + .3 * rng.random()))) for q in col)); fill(s, x, y, x + 12, y + 1, (14, 12, 22))
    s[..., :3] = np.minimum(s[..., :3], 250); add("f_window", s)
    s = sheet(64, 32, (56, 60, 28))                          # conveyor belt
    for x in range(0, 64, 8): fill(s, x, 0, x + 1, 32, (24, 26, 10)); fill(s, x + 1, 0, x + 2, 32, (92, 98, 48))
    add("f_belt", rough(s, (.08,), (44, 46, 20)))
    s = sheet(16, 64, (72, 74, 34)); fill(s, 0, 0, 2, 64, (20, 22, 8)); fill(s, 2, 0, 4, 64, (128, 130, 66)); fill(s, 13, 0, 16, 64, (52, 54, 22)); add("f_slat", rough(s, (.10, .05), (56, 58, 26), (92, 88, 44)))
    s = np.zeros((26, 26, 4), np.uint8)                      # a worn yellow arrow, pointing right
    for y in range(26):
        d = abs(y - 12.5); fill(s, 1, y, 14, y + 1, (226, 176, 36)) if d < 4.5 else None; fill(s, 12, y, int(12 + max(0, 12.5 - d)), y + 1, (226, 176, 36))
    s[(rng.random((26, 26)) < .04)] = 0; add("f_arrow", s)
    s = sheet(64, 32, (24, 22, 20))                          # black and yellow hazard stripes
    for y in range(32):
        for x in range(64):
            if (x + y) // 8 % 2: s[y, x, :3] = (214, 156, 30)
    add("f_hazard", rough(s, (.08,), (90, 70, 34)))
    s = plates((44, 44, 92), (92, 92, 164), (18, 18, 44), (108, 108, 180)); fill(s, 8, 8, 56, 40, (14, 16, 30)); fill(s, 10, 10, 34, 24, (30, 120, 90)); fill(s, 12, 13, 30, 14, (140, 255, 190)); fill(s, 12, 17, 24, 18, (140, 255, 190)); fill(s, 12, 20, 28, 21, (90, 210, 150))      # control desk
    for i, c in enumerate(((230, 40, 30), (250, 200, 60), (60, 220, 90), (230, 40, 30), (80, 150, 250), (250, 200, 60))): fill(s, 38 + i % 2 * 8, 11 + i // 2 * 9, 43 + i % 2 * 8, 16 + i // 2 * 9, c)
    for x in range(12, 52, 4): fill(s, x, 29, x + 2, 37, (120, 124, 150))
    add("f_desk", s)
    s = plates((44, 44, 92), (92, 92, 164), (18, 18, 44), (108, 108, 180))
    for y in range(10, 54, 6): fill(s, 8, y, 56, y + 4, (10, 10, 22)); fill(s, 8, y, 56, y + 1, (70, 70, 124))
    add("f_vent", s)
    s = sheet(96, 40, (232, 104, 62)); fill(s, 0, 0, 96, 40, (40, 16, 12)); fill(s, 1, 1, 95, 39, (232, 104, 62))
    for x in range(-40, 96, 10):
        for y in (*range(2, 8), *range(32, 38)): fill(s, max(1, x + y), y, max(1, min(95, x + y + 5)), y + 1, (30, 14, 12))
    for i, c in enumerate("DANGER"): glyph(s, c, 13 + i * 12, 13, 2, (30, 14, 12), SOLID)
    add("f_danger", s); add("f_melt", rough(sheet(32, 32, (255, 170, 60)), (.2, .15), (255, 214, 110), (240, 110, 30)))

    # the freight elevator, and the city it climbs out of
    s = sheet(64, 64, (24, 32, 60))                          # deck: long slats over blue steel
    for y in range(0, 64, 8): fill(s, 0, y, 64, y + 4, ((132, 98, 52), (118, 86, 46))[y // 8 % 2]); fill(s, 0, y, 64, y + 1, (172, 134, 80)); fill(s, 0, y + 4, 64, y + 5, (10, 12, 26)); fill(s, 0, y + 6, 64, y + 7, (52, 70, 112)); fill(s, (y * 5) % 64, y + 1, (y * 5) % 64 + 3, y + 3, (60, 44, 30))
    add("e_deck", rough(s, (.07, .04), (92, 68, 40), (156, 120, 72)))
    for name, base, lit, dark in (("e_green", (4, 100, 36), (40, 180, 76), (0, 42, 14)), ("e_dark", (2, 58, 20), (18, 112, 42), (0, 24, 8))):
        s = sheet(80, 36, dark); fill(s, 2, 5, 78, 31, base); fill(s, 2, 5, 78, 6, lit); fill(s, 2, 5, 3, 31, lit); fill(s, 0, 0, 80, 3, lit); fill(s, 0, 33, 80, 34, lit); rough(s, (.05, .03), tuple(int(c * .8) for c in base), tuple(int(c * .6) for c in base))
        for x in (8, 72): fill(s, x, 9, x + 2, 11, lit); fill(s, x, 26, x + 2, 28, lit)
        for i in range(9): x = int(rng.integers(6, 70)); y = int(rng.integers(8, 28)); fill(s, x, y, x + int(rng.integers(2, 7)), y + 1, dark)
        add(name, s)
    s = sheet(64, 16, (236, 190, 40))                        # yellow and black edge
    for y in range(16):
        for x in range(64):
            if (x + y) // 8 % 2: s[y, x, :3] = (22, 20, 26)
    add("e_warn", rough(s, (.09,), (120, 96, 40)))
    s = sheet(64, 36)                                        # wire mesh between posts
    for y in range(36):
        for x in range(64):
            if (x + y) % 8 == 0 or (x - y) % 8 == 0: s[y, x] = (62, 96, 110, SOLID)
    fill(s, 0, 0, 64, 3, (24, 140, 58)); fill(s, 0, 3, 64, 4, (4, 60, 24)); fill(s, 0, 33, 64, 36, (60, 84, 130))
    for x in (0, 32): fill(s, x, 3, x + 2, 36, (196, 156, 84)); fill(s, x + 2, 3, x + 3, 36, (92, 68, 36))
    add("e_mesh", s)
    s = sheet(128, 128, (70, 98, 98))                        # the tower: ribbed cladding, one storey
    for x in range(0, 128, 16): fill(s, x, 0, x + 1, 128, (118, 150, 146)); fill(s, x + 1, 0, x + 3, 128, (92, 124, 122)); fill(s, x + 14, 0, x + 16, 128, (36, 54, 60))
    rough(s, (.06, .03), (58, 82, 84), (86, 114, 112)); fill(s, 0, 0, 128, 3, (128, 160, 154)); fill(s, 0, 3, 128, 10, (48, 68, 74)); fill(s, 0, 10, 128, 12, (18, 28, 36))
    for x in range(6, 128, 16): fill(s, x, 5, x + 3, 8, (128, 160, 154))
    for i in range(16): x = int(rng.integers(0, 128)); y = int(rng.integers(12, 40)); fill(s, x, y, x + 1, y + int(rng.integers(20, 80)), (50, 66, 66))
    add("e_wall", s)
    for name, on in (("e_glass", True), ("e_glass_x", False)):         # an office window in it
        s = sheet(96, 56, (24, 36, 46)); fill(s, 0, 0, 96, 2, (120, 150, 146)); fill(s, 3, 4, 93, 52, (250, 206, 120) if on else (18, 26, 50))
        if on:
            fill(s, 3, 4, 93, 10, (255, 240, 190)); fill(s, 3, 38, 93, 52, (120, 78, 44))
            for x in (10, 40, 70): fill(s, x, 30, x + 14, 38, (40, 40, 56)); fill(s, x + 2, 32, x + 12, 37, (120, 220, 230)); fill(s, x + 20, 20, x + 24, 38, (84, 62, 46))
            for y in range(11, 24, 3): fill(s, 34, y, 62, y + 1, (190, 146, 80))
        else:
            for k in range(20): fill(s, 60 - k, 6 + k * 2, 66 - k, 8 + k * 2, (34, 48, 82))
        for x in (32, 62): fill(s, x, 4, x + 2, 52, (24, 36, 46))
        fill(s, 0, 52, 96, 56, (92, 122, 120)); add(name, s)
    s = sheet(110, 104, (206, 164, 96)); fill(s, 0, 0, 110, 12, (255, 240, 196)); fill(s, 0, 12, 110, 14, (120, 84, 48)); fill(s, 0, 88, 110, 104, (112, 64, 40)); fill(s, 0, 86, 110, 88, (240, 206, 140))      # the lobby inside each door
    fill(s, 32, 24, 78, 96, (70, 52, 44)); fill(s, 35, 27, 75, 96, (136, 146, 156)); fill(s, 54, 27, 56, 96, (50, 54, 66)); fill(s, 38, 30, 51, 92, (164, 174, 180)); fill(s, 59, 30, 72, 92, (164, 174, 180)); fill(s, 48, 18, 62, 23, (30, 20, 24)); fill(s, 53, 19, 57, 22, (255, 60, 40)); fill(s, 82, 56, 86, 62, (40, 40, 50)); fill(s, 83, 58, 85, 60, (90, 255, 140))
    for x in range(6, 26): h = int(18 + 16 * math.sin(x * 1.9) ** 2); fill(s, x, 82 - h, x + 1, 82, (30, 92, 50) if x % 3 else (60, 130, 66))
    fill(s, 9, 82, 23, 96, (150, 60, 40)); fill(s, 90, 40, 104, 60, (60, 40, 40)); fill(s, 92, 42, 102, 58, (90, 130, 150)); add("e_lobby", s)
    s = rough(sheet(32, 64, (86, 98, 122)), (.08,), (70, 80, 102)); fill(s, 0, 0, 3, 64, (164, 180, 200)); fill(s, 29, 0, 32, 64, (36, 42, 60)); fill(s, 12, 0, 20, 64, (24, 28, 44))      # guide rail with a rack
    for y in range(0, 64, 8): fill(s, 12, y, 20, y + 4, (150, 160, 176))
    add("e_rail", s)
    s = sheet(16, 64, (20, 22, 34))
    for x, c in ((1, (190, 40, 34)), (5, (220, 180, 60)), (9, (60, 130, 200)), (13, (150, 156, 166))): fill(s, x, 0, x + 2, 64, c); fill(s, x + 2, 0, x + 3, 64, tuple(int(v * .45) for v in c))
    fill(s, 0, 30, 16, 34, (110, 120, 130)); add("e_wires", s)
    s = plates((58, 78, 122), (112, 140, 186), (22, 30, 56), (120, 146, 190), 48, 64)        # the motor's cabinet
    fill(s, 6, 8, 42, 30, (18, 22, 38)); fill(s, 9, 11, 26, 20, (40, 150, 110)); fill(s, 11, 14, 22, 15, (170, 255, 210)); fill(s, 30, 11, 35, 16, (240, 50, 36)); fill(s, 30, 20, 35, 25, (70, 220, 100)); fill(s, 9, 23, 26, 27, (230, 180, 50))
    for y in range(38, 58, 4): fill(s, 8, y, 40, y + 2, (14, 18, 32))
    add("e_box", s)
    def office(lit, seed):                                   # one storey, one bay of the blue office block
        r = np.random.default_rng(seed); s = sheet(128, 128, (0, 34, 72)); fill(s, 0, 0, 128, 2, (0, 78, 116)); fill(s, 0, 18, 128, 25, (3, 6, 14)); fill(s, 0, 42, 128, 48, (3, 6, 14)); fill(s, 0, 54, 128, 58, (3, 6, 14)); fill(s, 98, 0, 128, 128, (0, 30, 62)); fill(s, 98, 0, 101, 128, (0, 78, 110)); fill(s, 124, 0, 128, 128, (0, 14, 34))
        for i, x in enumerate((6, 54)):
            fill(s, x - 3, 58, x + 41, 116, (0, 58, 92)); fill(s, x, 60, x + 38, 112, (4, 8, 20))
            if lit >> i & 1:
                for y in range(60, 112): fill(s, x, y, x + 38, y + 1, (252, 232, 170) if y < 64 else (222, 176, 92) if y % 2 or y > 80 else (240, 204, 128))
                if r.random() < .5: fill(s, x + 12, 88, x + 22, 112, (110, 76, 48)); fill(s, x + 14, 80, x + 20, 88, (110, 76, 48))
            else:
                for q in range(14): fill(s, x + 26 - q, 66 + q * 2, x + 30 - q, 68 + q * 2, (16, 30, 60))
        fill(s, 0, 116, 128, 119, (0, 78, 116)); return s
    for i in range(4): add(f"e_office{i}", office((1, 3, 2, 0)[i], i))
    def windows(w, h, base, line, cols, dx, dy, ww, wh, odds, seed):
        r = np.random.default_rng(seed); s = sheet(w, h, base)
        for y in range(0, h, dy):
            fill(s, 0, y, w, y + 2, line); run = 0
            for x in range(dx // 3, w, dx):
                run = run - 1 if run else (int(r.integers(1, 4)) if r.random() < odds else 0); c = cols[int(r.integers(0, len(cols)))]
                on = run > 0; fill(s, x, y + 5, x + ww, y + 5 + wh, c if on else tuple(int(v * .5 + 10) for v in base)); on and fill(s, x, y + 5, x + ww, y + 7, tuple(min(255, v + 40) for v in c))
        return s
    add("e_blue", windows(128, 128, (0, 30, 66), (0, 74, 108), ((250, 220, 150), (224, 180, 100)), 16, 32, 8, 18, .34, 1)); add("e_night", windows(128, 128, (12, 13, 34), (22, 24, 54), ((250, 226, 160), (214, 170, 96), (140, 190, 220)), 16, 21, 9, 11, .30, 2))
    add("e_band", windows(128, 128, (16, 18, 34), (40, 44, 70), ((250, 232, 180), (244, 214, 140)), 9, 16, 8, 6, .62, 3)); add("e_brown", windows(128, 128, (54, 34, 40), (84, 54, 54), ((250, 200, 110), (200, 140, 70), (130, 200, 200)), 26, 32, 12, 17, .30, 4)); add("e_far", windows(128, 128, (14, 26, 58), (18, 34, 72), ((130, 170, 200), (240, 210, 130), (90, 130, 180)), 7, 8, 4, 4, .40, 5))
    s = sheet(128, 128, (34, 66, 68))                        # big slabs of the plaza
    fill(s, 0, 0, 128, 2, (12, 26, 32)); fill(s, 0, 0, 2, 128, (12, 26, 32)); fill(s, 2, 2, 128, 4, (52, 90, 90)); add("e_pave", rough(s, (.10, .04), (28, 56, 58), (44, 78, 78)))
    s = sheet(128, 64, (26, 26, 36)); [fill(s, x, 30, x + 34, 34, (190, 180, 120)) for x in (10, 74)]; add("e_road", rough(s, (.12,), (32, 32, 44)))
    s = sheet(64, 112); r = np.random.default_rng(8)         # a clipped tree
    for y in range(4, 100):
        half = 4 + 24 * (y / 100) ** .8
        for x in range(64):
            if abs(x - 32) < half + 3 * math.sin(y * 1.3 + x): v = r.random(); lit = (x - 32) / half; s[y, x] = (*((10, 40, 30) if v < .42 or lit > .55 else (18, 78, 44) if v < .84 else (50, 128, 62)), SOLID)
    fill(s, 29, 98, 35, 112, (66, 44, 34)); add("e_tree", s)
    def rusty(name, n, cols, seed):                          # the lift itself: rust that runs, scratches, oil
        r = np.random.default_rng(seed); x0, y0, w, h = atlas.at[name]; a = atlas.img[y0:y0 + h, x0:x0 + w]
        for _ in range(n):
            x, y, long = int(r.integers(1, w - 3)), int(r.integers(0, h - 3)), int(r.integers(4, max(6, h // 2))); c = np.array(cols[int(r.integers(len(cols)))])
            for k in range(long):
                if y + k < h: f = .75 * (1 - k / long); wide = 1 + (k < long * .4); t = a[y + k, x:x + wide]; t[..., :3] = (t[..., :3] * (1 - f) + c * f).astype(np.uint8)
    RUST = ((110, 52, 22), (84, 40, 20), (30, 22, 20))
    for name, n in (("e_green", 26), ("e_dark", 16), ("e_warn", 14), ("e_box", 16), ("e_deck", 12), ("e_rail", 9), ("e_wall", 12), ("e_mesh", 0)): rusty(name, n, RUST, len(name) + n)
    companies(atlas)
    for n in range(1, 12, 2):
        s = sheet(74, 34, (24, 30, 40)); fill(s, 1, 1, 73, 33, (232, 190, 60)); fill(s, 3, 3, 71, 31, (24, 30, 40)); w = str(n) + "F"
        for i, c in enumerate(w): glyph(s, c, 37 - len(w) * 9 + i * 18, 6, 3, (232, 190, 60), SOLID)
        add(f"e_no{n}", s)
    # the headquarters
    s = rough(sheet(64, 64, (74, 4, 6)), (.05,), (62, 0, 4))      # red damask
    for y in range(64):
        for x in range(64):
            u, v = (x % 32) - 16, (y + (x // 32) * 16) % 32 - 16
            if abs(abs(u) + abs(v) * .7 - 11) < .8 or (u * u + v * v < 12 and (u + v) % 2 == 0) or (abs(u) < 1 and abs(v) < 8): s[y, x, :3] = (108, 14, 14)
    add("g_red", s)
    def fluted(w, h):
        s = sheet(w, h)
        for x in range(w):
            f = (x % 5) / 5; k = .55 + .6 * math.sin(f * math.pi); s[:, x] = (*(int(min(255, c * k)) for c in (190, 146, 70)), SOLID)
            if x % 5 == 0: s[:, x, :3] = (70, 40, 20)
            if x % 5 == 2: s[:, x, :3] = (232, 204, 122)
        return s
    add("g_gold", fluted(60, 64)); add("g_dark", sheet(8, 8, (7, 2, 5)))
    s = rough(sheet(64, 64, (172, 128, 60)), (.06, .05), (150, 108, 50), (196, 154, 80)); add("g_gild", s)
    s = sheet(64, 16)                                        # gold moulding
    for y in range(16): k = (.4, .8, 1.25, 1.1, .8, .5, .35, .7, 1.0, 1.25, 1.1, .8, .6, .45, .35, .25)[y]; s[y, :] = (*(int(min(255, c * k)) for c in (180, 136, 66)), SOLID)
    for x in range(0, 64, 8): fill(s, x + 2, 7, x + 6, 12, (252, 236, 150)); fill(s, x + 3, 9, x + 5, 12, (120, 78, 34))
    add("g_mould", s)
    s = rough(sheet(128, 128, (8, 16, 20)), (.08,), (12, 24, 28)); r = np.random.default_rng(6)      # black marble, veined
    for _ in range(16):
        x, y = r.uniform(0, 128, 2); a = r.uniform(0, 6.28)
        for _ in range(60): s[int(y) % 128, int(x) % 128, :3] = (30, 60, 64) if r.random() < .8 else (66, 104, 104); a += r.uniform(-.5, .5); x += math.cos(a); y += math.sin(a) * .7
    for x in (0, 64): fill(s, x, 0, x + 1, 128, (2, 6, 8)); fill(s, x + 1, 0, x + 2, 128, (26, 44, 48)); fill(s, 0, x, 128, x + 1, (2, 6, 8)); fill(s, 0, x + 1, 128, x + 2, (26, 44, 48))
    add("g_marble", s)
    s = sheet(64, 16, (36, 72, 72))
    for y in range(16):
        for x in range(64):
            if (x // 2 + y // 2) % 2: s[y, x, :3] = (52, 92, 92)
    fill(s, 0, 0, 64, 1, (72, 108, 108)); fill(s, 0, 15, 64, 16, (14, 34, 36)); add("g_teal", s)
    s = sheet(64, 64, (5, 4, 6))                             # black paper with a gold trellis
    for y in range(64):
        for x in range(64):
            if (x + y) % 32 == 0 or (x - y) % 32 == 0: s[y, x, :3] = (150, 108, 44)
            if (x + y) % 32 == 1: s[y, x, :3] = (76, 50, 22)
    for x, y in ((0, 0), (32, 0), (16, 16), (48, 16), (0, 32), (32, 32), (16, 48), (48, 48)): fill(s, x - 1, y - 1, x + 2, y + 2, (240, 200, 104))
    add("g_trellis", s)
    s = sheet(34, 84, (84, 18, 26)); r = np.random.default_rng(5); s[r.random((84, 34)) < .10, :3] = (72, 12, 20); fill(s, 0, 0, 34, 1, (150, 74, 78)); fill(s, 0, 0, 1, 84, (150, 74, 78)); fill(s, 33, 0, 34, 84, (36, 4, 10))      # one leaf of the boss's double door
    add("g_door", s)
    s = sheet(112, 112, (84, 18, 26)); r = np.random.default_rng(5); s[r.random((112, 112)) < .10, :3] = (72, 12, 20); s[:, ::14, :3] = (62, 10, 18); s[:, 1::14, :3] = (110, 34, 40)      # one leaf of the boss's double door
    for a, b, c in ((0, 2, (150, 74, 78)), (110, 112, (36, 4, 10))): s[a:b, :, :3] = c; s[:, a:b, :3] = c
    add("g_leaf", s)
    s = sheet(64, 120, (96, 10, 14)); yy, xx = np.mgrid[0:120, 0:64]; v = yy; r = np.random.default_rng(9)      # half of the long red rug, from its edge to the middle
    s[r.random((120, 64)) < .12, :3] = (80, 7, 11); GOLD, OCHRE, DARK, DEEP, GREEN = (222, 170, 78), (166, 104, 44), (40, 6, 10), (78, 6, 12), (40, 78, 74)
    d = np.abs((xx + 16) % 32 - 16) + np.abs((v + 24) % 32 - 16)                          # the field: lozenges with a flower in each
    f = v >= 46; s[f & (d == 14), :3] = OCHRE; s[f & (d == 15), :3] = DEEP; s[f & (d < 5), :3] = GOLD; s[f & (d < 3), :3] = (150, 30, 24); s[f & (d >= 7) & (d < 9) & ((xx + yy) % 2 == 0), :3] = GREEN
    f = (v >= 18) & (v < 42); s[f, :3] = DEEP; w = np.abs((xx % 16) - 8) + np.abs(v - 30); s[f & (w < 8), :3] = OCHRE; s[f & (w < 6), :3] = (150, 30, 24); s[f & (w < 3), :3] = GOLD; s[f & (w >= 10) & ((xx + yy) % 2 == 0), :3] = GREEN
    for a, b, c in ((0, 3, OCHRE), (3, 5, DARK), (5, 14, (134, 18, 18)), (14, 16, GOLD), (16, 18, DARK), (42, 44, DARK), (44, 46, GOLD)): s[(v >= a) & (v < b), :3] = c
    s[(v < 3) & (xx % 2 == 0), :3] = GOLD; s[(v >= 7) & (v < 12) & ((xx + v) % 8 < 3), :3] = OCHRE; add("g_rug", s)
    s = sheet(24, 34, (118, 80, 86))                         # its polished panel, with the light sliding over it
    for y in range(34):
        for x in range(24): d = (x + y * .6) % 40; s[y, x, :3] = (150, 112, 116) if 12 < d < 17 else (134, 96, 100) if 9 < d < 20 else (104, 66, 74) if y > 24 else (118, 80, 86)
    add("g_panel", s)
    s = sheet(32, 32, (92, 30, 24)); r = np.random.default_rng(6); s[r.random((32, 32)) < .12, :3] = (78, 22, 18)      # buttoned leather
    for y in range(32):
        for x in range(32):
            if (x + y) % 16 == 0 or (x - y) % 16 == 0: s[y, x, :3] = (58, 14, 12)
            elif (x + y) % 16 == 2: s[y, x, :3] = (122, 48, 36)
    for x, y in ((0, 0), (16, 0), (8, 8), (24, 8), (0, 16), (16, 16), (8, 24), (24, 24)): fill(s, x, y, x + 2, y + 2, (220, 172, 90))
    add("g_hide", s)
    s = sheet(32, 32, (164, 18, 28)); s[r.random((32, 32)) < .12, :3] = (144, 12, 22)      # buttoned velvet
    for y in range(32):
        for x in range(32):
            if (x + y) % 16 == 0 or (x - y) % 16 == 0: s[y, x, :3] = (104, 4, 14)
            elif (x + y) % 16 == 2: s[y, x, :3] = (204, 50, 54)
    for x, y in ((0, 0), (16, 0), (8, 8), (24, 8), (0, 16), (16, 16), (8, 24), (24, 24)): fill(s, x, y, x + 2, y + 2, (244, 204, 110))
    add("g_velvet", s)
    s = sheet(8, 8, (255, 238, 170)); fill(s, 0, 0, 8, 2, (255, 176, 70)); fill(s, 0, 2, 8, 4, (255, 212, 110)); add("g_flame", s)
    s = sheet(64, 32, (66, 34, 20))                          # dark polished wood
    for y in range(32):
        for x in range(64): v = math.sin(y * .9 + 1.6 * math.sin(x * .09)) + .4 * math.sin(y * 2.3 + x * .05); s[y, x, :3] = (86, 46, 26) if v > .7 else (52, 24, 14) if v < -.8 else (68, 35, 21)
    add("g_wood", s)
    s = sheet(16, 8, (120, 160, 104)); fill(s, 0, 0, 16, 1, (170, 204, 150)); fill(s, 0, 7, 16, 8, (60, 92, 54)); fill(s, 6, 0, 10, 8, (224, 206, 150)); fill(s, 2, 3, 5, 5, (70, 108, 62)); fill(s, 11, 3, 14, 5, (70, 108, 62)); add("g_cash", s)
    s = sheet(48, 40); r = np.random.default_rng(9)          # a fire
    for x in range(48):
        top = 30 - 17 * abs(math.sin(x * .42 + .5)) * (1 - abs(x - 24) / 30) - 8 * abs(math.sin(x * .17)); 
        for y in range(int(top), 40): k = (y - top) / (40 - top); s[y, x] = (*((255, 240, 170) if k > .62 else (255, 186, 60) if k > .34 else (240, 104, 26) if k > .12 else (170, 44, 14)), SOLID)
    add("g_fire", s)
    s = sheet(64, 64, (44, 6, 10))                           # coffered ceiling
    fill(s, 0, 0, 64, 4, (196, 152, 76)); fill(s, 0, 0, 4, 64, (196, 152, 76)); fill(s, 0, 4, 64, 6, (74, 46, 24)); fill(s, 4, 0, 6, 64, (74, 46, 24)); fill(s, 12, 12, 58, 58, (120, 80, 40)); fill(s, 13, 13, 57, 57, (30, 2, 6))
    yy, xx = np.mgrid[0:64, 0:64]; r_ = np.hypot(xx - 35, yy - 35); s[(r_ < 13) & (r_ > 11), :3] = (176, 130, 62); s[(r_ < 9) & ((xx + yy) % 3 == 0), :3] = (150, 104, 48); s[r_ < 3, :3] = (240, 200, 110); add("g_ceiling", s)
    s = sheet(48, 120)                                       # a heavy curtain
    for x in range(48): k = .45 + .6 * abs(math.sin(x * .42)); s[:, x] = (*(int(c * k) for c in (190, 16, 20)), SOLID)
    fill(s, 0, 104, 48, 108, (220, 176, 84)); fill(s, 0, 112, 48, 120, (190, 140, 60)); s[112:120, ::3, :3] = (110, 72, 30); add("g_curtain", s)
    s = sheet(64, 96, (120, 176, 180))                       # morning over the city, through a tall window
    for y in range(96): s[y, :, :3] = (int(84 + y * 1.0), int(150 + y * .6), int(170 + y * .2))
    r = np.random.default_rng(11); x = 0
    while x < 64:
        w, h = int(r.integers(5, 11)), int(r.integers(18, 58)); c = ((110, 96, 128), (92, 108, 136), (128, 104, 124))[int(r.integers(0, 3))]; fill(s, x, 96 - h, x + w, 96, c)
        for yy_ in range(96 - h + 3, 94, 4): s[yy_, x + 1:x + w - 1:2, :3] = (168, 168, 176)
        x += w + int(r.integers(0, 3))
    for x in (0, 31, 62): fill(s, x, 0, x + 2, 96, (150, 106, 50))
    for y in (0, 46, 94): fill(s, 0, y, 64, y + 2, (190, 144, 70))
    add("g_window", s)
    def painting(seed):
        r = np.random.default_rng(seed); s = sheet(72, 54, (156, 112, 52)); fill(s, 1, 1, 71, 53, (236, 194, 100)); fill(s, 4, 4, 68, 50, (96, 62, 28)); w, h = 60, 42
        for y in range(h): k = y / h; fill(s, 6, 6 + y, 66, 7 + y, ((int(40 + 150 * k), int(30 + 70 * k), int(60 + 20 * k)), (int(20 + 20 * k), int(40 + 60 * k), int(70 + 60 * k)), (int(70 + 60 * k), int(20 + 30 * k), int(24)))[seed])
        if seed == 0:                                        # the bay at dusk
            fill(s, 6, 36, 66, 48, (30, 30, 66)); s[28:36, 30:40, :3] = (255, 200, 110); [fill(s, x, 36 - int(q), x + 5, 36, (24, 14, 34)) for x, q in zip(range(6, 62, 6), r.integers(4, 18, 10))]
            for y in range(37, 47, 2): fill(s, 31 - (y - 37) // 3, y, 39 + (y - 37) // 3, y + 1, (230, 150, 90))
        elif seed == 1:                                      # mountains and a lake by moonlight
            yy, xx = np.mgrid[0:42, 0:60]; s[6:48, 6:66][np.hypot(xx - 44, yy - 9) < 4.5, :3] = (236, 232, 200)
            for base, col, snow, a in ((27, (34, 52, 84), (150, 172, 200), 9), (29, (18, 30, 46), None, 5)):
                top = base - np.abs(a * np.sin(xx[0] * .11 + a) + a * .6 * np.sin(xx[0] * .31 + 1) + r.random(60)); m = (yy > top) & (yy < 30); s[6:48, 6:66][m, :3] = col
                if snow: s[6:48, 6:66][m & (yy < top + 3), :3] = snow
            fill(s, 6, 36, 66, 48, (24, 46, 66)); [fill(s, 50 - int(q), y, 50 + int(q), y + 1, (170, 190, 190)) for y, q in zip(range(37, 48, 2), (2, 5, 3, 6, 4, 7))]
            for x in range(7, 24, 4): [fill(s, x + 2 - k // 3, 34 + k, x + 3 + k // 3, 35 + k, (10, 24, 22)) for k in range(11)]
        else:                                                # the master of the house
            fill(s, 24, 30, 50, 48, (66, 74, 44)); fill(s, 31, 14, 44, 31, (214, 160, 116)); fill(s, 30, 10, 45, 17, (26, 18, 20)); fill(s, 35, 31, 40, 40, (230, 226, 220)); fill(s, 37, 32, 39, 42, (180, 24, 28)); fill(s, 33, 20, 42, 22, (20, 14, 18)); fill(s, 35, 27, 41, 28, (120, 60, 46)); fill(s, 31, 17, 33, 26, (170, 116, 84))
        return s
    for i in range(3): add(f"g_art{i}", painting(i))

# ---------------- round 5
def ship(level, k):
    q, always, inside = k.quad, k.always, k.inside; x0, x1 = level["across"]; END = level["wall"][-1][0]; W = level["wall"][0][1] * 2; deep = level["sea"]["y"]
    roofed, windows, rng = level["roofed"], level["windows"], random.Random(5); DECK, WALL, FAR = level["road"] * 2, 640, 1180; BOW = x1 + 900
    inside_ = lambda x: any(a <= x < b for a, b in roofed)
    # ---- the hull: a cliff of dark steel down to the water, with lit portholes
    k.box(always, x0, x1, deep + 26, -8, W - 26, W - 3, "s_hull", 1, 64, 64); k.box(always, x0, x1, deep - 6, deep + 26, W - 25, W - 4, "s_red", .9, 64, 32); k.box(always, x0, x1, -8, 0, W - 30, W, "s_white", .9, 64, 16)
    for i, x in enumerate(range(int(x0) + 60, int(x1), 74)): q(always, [(x + 9, -40, W - 26.6), (x - 9, -40, W - 26.6), (x - 9, -58, W - 26.6), (x + 9, -58, W - 26.6)], "s_port" if (i * 7) % 5 < 3 else "s_port_x", 1.8 if (i * 7) % 5 < 3 else 1)
    # ---- the original's wall is as thin as paper: give it a back, posts, sills and a beam above
    for a, b in roofed:
        k.box(always, a, b, 109, 134, W - 11, W - .6, "s_teal", .8, 64, 32); k.box(always, a, b, 113, 134, W - 1, W + 3, "s_teal", 1, 64, 32); k.box(always, a, b, 0, 34, W - 11, W - .6, "s_teal", .7, 64, 32)
        edge = a
        for p, r in [w for w in windows if a <= w[0] < b] + [(b, b)]:
            if edge > a and p - edge < 60: k.box(always, edge, p, 34, 109, W - 11, W - .6, "s_teal", .8, 64, 64)       # between two windows
            elif p < b or edge > a:
                for u, v in ((edge, edge + 20), (p - 20, p)):
                    if v <= b: k.box(always, u, v, 34, 109, W - 11, W - .6, "s_teal", .8, 64, 64)
            edge = r
    x = 0
    for a, b in roofed + ((END, END),):                      # a proper handrail where the deck is open
        if a > x: k.box(always, x, a, 34, 38, W - 5, W + 3, "s_white", 1.15, 64, 64)
        x = b
    for a, b in ((x0, 0), (END, x1)):
        for x in range(int(a), int(b), 64): q(always, [(x, 38, W), (x + 64, 38, W), (x + 64, 0, W), (x, 0, W)], "s_rail", 1, px=(0, 0, 64, 34))
        k.ground(always, a, b, W, DECK, 0, "s_deck", 64)
    k.ground(inside, x0, x1, DECK, WALL + 2, 0, "s_deck", 64)

    def lifeboat(x, y, z, long, to, dav):
        """An open wooden boat under a canvas cover, hanging from two davits that stand at z = dav."""
        n = 12; half = lambda t: 27 * math.sin(math.pi * min(1, max(0, .5 + (t - .5) * .92))) ** .6; low = lambda t: y - 30 + 16 * abs(2 * t - 1) ** 2.6; rim = lambda t: y + 7 * abs(2 * t - 1) ** 3
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            for s in (-1, 1):
                a, b, c, d = (x + long * t0, rim(t0), z + s * half(t0)), (x + long * t1, rim(t1), z + s * half(t1)), (x + long * t1, (rim(t1) + low(t1)) / 2, z + s * half(t1) * .86), (x + long * t0, (rim(t0) + low(t0)) / 2, z + s * half(t0) * .86)
                e, f = (x + long * t1, low(t1), z + s * half(t1) * .25), (x + long * t0, low(t0), z + s * half(t0) * .25)
                q(to, [a, b, c, d], "s_white", 1.25, px=(0, 2, 18, 16)); q(to, [d, c, e, f], "s_deck", 1.1, px=(0, 0, 18, 22))
                q(to, [(x + long * t0, rim(t0) + 13 * math.sin(math.pi * t0), z), (x + long * t1, rim(t1) + 13 * math.sin(math.pi * t1), z), b, a], "s_red", .95, px=(0, 3, 18, 28))
        side = 1 if dav > z else -1
        for t in (.14, .86):
            X = x + long * t; k.tube(to, [(X, 0 if y < 120 else y - 60, dav, 4), (X, y + 28, dav, 3.4)], "s_white", 24, 7, 1.1, 24); top = [(X, y + 28, dav), (X, y + 44, dav - side * 9), (X, y + 48, (dav + z) / 2), (X, y + 40, z)]
            for (_, ya, za), (_, yb, zb) in zip(top, top[1:]):
                for e in (-3, 3): q(to, [(X + e, ya + 3, za), (X + e, yb + 3, zb), (X + e, yb - 3, zb), (X + e, ya - 3, za)], "s_white", 1.1, px=(0, 0, 16, 8))
                q(to, [(X - 3, ya + 3, za), (X + 3, ya + 3, za), (X + 3, yb + 3, zb), (X - 3, yb + 3, zb)], "s_white", 1.2, px=(0, 0, 8, 16))
            for e in (-1.6, 1.6): q(to, [(X + e - .5, y + 40, z), (X + e + .5, y + 40, z), (X + e + .5, y + 4, z), (X + e - .5, y + 4, z)], "rope", 1.1, px=(0, 0, 4, 8))
    for x in level["boats"]: lifeboat(x, 84, W - 44, 210, always, W - 9)

    # ---- behind you: the ship's upper works, deck above deck
    def cabins(a, b, y, tall, z, seed, doors=True):
        r = random.Random(seed); k.box(inside, a, b, y, y + tall, z, z + 40, "s_white", 1, 64, 64); x = a + 26
        while x < b - 60:
            kind = r.random()
            if doors and kind < .26: q(inside, [(x, y + 88, z - 1), (x + 41, y + 88, z - 1), (x + 41, y, z - 1), (x, y, z - 1)], "s_door", 1.25); x += 62
            elif kind < .62: q(inside, [(x, y + 88, z - 1), (x + 58, y + 88, z - 1), (x + 58, y + 48, z - 1), (x, y + 48, z - 1)], "s_win", 1.7); k.halo((x + 29, y + 68, z - 2), (1, 0), 56, 40, WARM, .10); x += 78
            else:
                for j in range(r.choice((2, 3))): on = r.random() < .6; q(inside, [(x, y + 82, z - 1), (x + 25, y + 82, z - 1), (x + 25, y + 57, z - 1), (x, y + 57, z - 1)], "s_port" if on else "s_port_x", 1.7 if on else 1); x += 38
                x += 14
        for x in range(int(a), int(b) - 4, 192): k.box(inside, x, x + 6, y, y + tall, z - 5, z, "s_white", 1.15, 8, 64)
    def rail(a, b, y, z):
        for x in range(int(a), int(b), 64): e = min(b, x + 64); q(inside, [(x, y + 34, z), (e, y + 34, z), (e, y, z), (x, y, z)], "s_rail", 1.1, px=(0, 0, e - x, 34))
    cabins(x0, x1, 0, 134, WALL, 1)
    tiers = ((x0 + 250, x1 - 150, 138, 112, 760, 2), (x0 + 700, x1 - 420, 254, 100, 850, 3)); front = level["bridge"]
    for a, b, y, tall, z, seed in tiers: cabins(a, b, y, tall, z, seed); k.box(inside, a - 30, b + 30, y + tall, y + tall + 4, z - 26, FAR, "s_white", .8, 64, 64); rail(a - 30, b + 30, y + tall + 4, z - 25)
    x = x0
    for a, b in roofed + ((x1, x1),):                        # the boat deck: a roof over the promenade, a balcony elsewhere
        if a > x: k.box(inside, x, a, 134, 138, WALL - 34, 770, "s_white", .85, 64, 64); k.box(inside, x, a, 126, 134, WALL - 34, WALL - 29, "s_teal", 1, 64, 32); rail(x, a, 138, WALL - 32)
        if b > a:
            k.box(inside, a, b, 134, 138, W - 6, 770, "s_white", .75, 64, 64); rail(a, b, 138, W - 4)
            for u in range(int(a), int(b) + 1, 128): k.box(inside, u - 4, u + 4, 123, 134, W, WALL, "s_teal", .9, 64, 32)
            for z in (W + 3, WALL - 3): k.box(inside, a, b, 122, 134, z - 3, z + 3, "s_teal", .95, 64, 32)
            for e in (a, b):                                 # where the roof ends
                k.box(inside, e - 5, e + 5, 0, 134, DECK + 60, DECK + 74, "s_teal", 1.05); k.box(inside, e - 3, e + 3, 112, 138, W, WALL, "s_teal", 1.1, 64, 32)
        x = b
    for x, y, z, *_ in level["lamps"]:                       # lamps: domes under the roof, lanterns on the cabin wall
        if inside_(x): k.box(inside, x - 9, x + 9, 129, 134, z - 9, z + 9, "steel", 1, 16, 8); k.tube(inside, [(x, 122, z, 5), (x, 129, z, 8)], "lamp", 8, 8, 2, 8); k.beam(x, 122, z, .3, 88, .035)
        else: k.box(inside, x - 2, x + 2, 116, 119, WALL - 14, WALL, "steel", 1, 8, 8); k.tube(inside, [(x, 104, WALL - 14, 4), (x, 115, WALL - 14, 6), (x, 118, WALL - 14, 2)], "lamp", 8, 8, 2, 8); k.beam(x, 104, WALL - 14, .3, 96, .05)
    for i, x in enumerate(level["posts"]):                   # on the deck, along the cabins
        kind = i % 4; z = WALL - 34
        if kind == 0:                                        # a bench
            for y, d in ((19, 0),): k.box(inside, x, x + 72, y, y + 3, z, z + 18, "s_deck", 1.1, 64, 8)
            for y in (28, 36): k.box(inside, x, x + 72, y, y + 6, z + 17, z + 19, "s_deck", 1.1, 64, 8)
            for e in (x + 5, x + 64): k.box(inside, e, e + 3, 0, 42, z + 16, z + 20, "steel", .8, 8, 8); k.box(inside, e, e + 3, 0, 19, z + 2, z + 5, "steel", .8, 8, 8)
        elif kind == 1:                                      # a ventilator with its big ear
            k.tube(inside, [(x, 0, z, 17), (x, 5, z, 13), (x, 62, z, 12)], "s_white", 60, 12, 1.1, 60); n = 7
            for j in range(n):
                a, b = (e * math.pi / 2 / n for e in (j, j + 1)); ring = lambda t: (62 + 24 * math.sin(t), z - 24 + 24 * math.cos(t), 12 + 8 * t); (ya, za, ra), (yb, zb, rb) = ring(a), ring(b)
                for m in range(12):
                    u, v = m * math.tau / 12, (m + 1) * math.tau / 12; P = lambda t, y, zc, r, w: (x + math.cos(w) * r, y + math.sin(w) * r * math.sin(t), zc + math.sin(w) * r * math.cos(t)); q(inside, [P(b, yb, zb, rb, u), P(b, yb, zb, rb, v), P(a, ya, za, ra, v), P(a, ya, za, ra, u)], "s_white", 1.1, px=(m * 5, 0, m * 5 + 5, 8))
            for m in range(12): u, v = m * math.tau / 12, (m + 1) * math.tau / 12; q(inside, [(x, 86, z - 23)] * 2 + [(x + math.cos(v) * 23, 86 + math.sin(v) * 23, z - 24), (x + math.cos(u) * 23, 86 + math.sin(u) * 23, z - 24)], "s_red", .55, px=(0, 0, 8, 8))
        elif kind == 2:                                      # crates and a coil of rope
            k.box(inside, x, x + 40, 0, 38, z - 14, z + 24, "p_wood", 1, 48, 48); k.box(inside, x + 46, x + 76, 0, 27, z - 6, z + 24, "p_wood", .9, 48, 48)
            for j in range(5): k.tube(inside, [(x - 34, j * 5, z + 4, 17 - j), (x - 34, j * 5 + 5, z + 4, 17 - j)], "rope", 60, 12, 1.1 - .1 * (j % 2), 8)
        else:                                                # a life ring and a fire locker
            q(inside, [(x, 96, WALL - 3), (x + 34, 96, WALL - 3), (x + 34, 62, WALL - 3), (x, 62, WALL - 3)], "s_ring", 1.3); k.box(inside, x + 60, x + 100, 0, 44, WALL - 22, WALL - 1, "s_red", 1.1, 64, 64)
    for x in level["boats2"]: lifeboat(x, 206, 640, 210, inside, 700)
    # ---- funnels, masts, the bridge
    for x in level["funnels"]:
        lean = lambda y: x - (y - 350) * .10; Z = 960; steps = ((358, "s_red"), (520, "s_red"), (522, "s_white"), (560, "s_white"), (562, "black"), (640, "black"))
        for (ya, pic), (yb, _) in zip(steps, steps[1:]):
            for m in range(20):
                u, v = m * math.tau / 20, (m + 1) * math.tau / 20; P = lambda y, w: (lean(y) + math.cos(w) * 84, y, Z + math.sin(w) * 60)
                h = ya
                while h < yb: t = min(yb, h + 60); q(inside, [P(t, u), P(t, v), P(h, v), P(h, u)], pic, 1.15 if pic != "black" else 1, px=(m * 3 % 48, 0, m * 3 % 48 + 14, 60) if pic != "black" else None); h = t
        for m in range(20): u, v = m * math.tau / 20, (m + 1) * math.tau / 20; q(inside, [(lean(640) + math.cos(w) * r, h, Z + math.sin(w) * r * .72) for w, r, h in ((u, 90, 644), (v, 90, 644), (v, 90, 630), (u, 90, 630))], "steel", .8)
        k.tube(inside, [(x + 96, 358, Z, 5), (x + 90, 610, Z, 4)], "steel", 8, 6, 1, 8); k.lamps.append((x, 380, 860, 0, 1, .4, 1, .8, .5, 24000)); k.halo((x - 8, 430, Z - 64), (1, 0), 90, 80, WARM, .12)
    a, b = front; k.box(inside, a, b, 254, 350, 800, FAR, "s_white", 1.1, 64, 64); k.box(inside, a + 60, b - 60, 354, 440, 830, FAR, "s_white", 1.1, 64, 64); k.box(inside, a - 20, b + 20, 350, 354, 770, FAR, "s_white", .8, 64, 64); rail(a - 20, b + 20, 354, 771)
    for x in range(int(a) + 70, int(b) - 120, 66): q(inside, [(x, 428, 829), (x + 60, 428, 829), (x + 60, 384, 829), (x, 384, 829)], "s_win", 1.7)
    q(inside, [(a + 90, 336, 798), (a + 380, 336, 798), (a + 380, 296, 798), (a + 90, 296, 798)], "s_name", 1.5); k.lamps.append(((a + b) / 2, 300, 700, 0, 0, 1, 1, .85, .6, 26000))
    masts = level["masts"]
    for x in masts:
        k.tube(inside, [(x, 138, 900, 11), (x, 420, 900, 8), (x, 800, 900, 4)], "s_white", 48, 9, 1.05, 60); k.box(inside, x - 4, x + 4, 700, 706, 820, 980, "s_white", 1); k.box(inside, x - 26, x + 26, 560, 566, 872, 928, "steel", 1, 16, 16)
        k.bulb(inside, x, 806, 900, 7, "bulb_r"); k.halo((x, 806, 900), (1, 0), 60, 60, RED, .5); k.halo((x, 806, 900), (0, 1), 60, 60, RED, .5); k.bulb(inside, x, 574, 868, 6); k.halo((x, 574, 868), (1, 0), 50, 50, WARM, .5)
        for s in (-1, 1):
            for e in (-1, 1): q(inside, [(x - 1, 560, 900 + s * 20), (x + 1, 560, 900 + s * 20), (x + e * 90 + 1, 140, 900 + s * 230), (x + e * 90 - 1, 140, 900 + s * 230)], "rope", 1, px=(0, 0, 8, 8))
    line = sorted([(x, 790, 900) for x in masts] + [(x - 28, 648, 960) for x in level["funnels"]] + [(BOW - 60, 60, 740), (x0 + 60, 60, 740)])      # strings of lights from end to end
    for (ax, ay, az), (bx, by, bz) in zip(line, line[1:]):
        n = max(6, int(math.hypot(bx - ax, by - ay) / 62)); at = lambda i: (ax + (bx - ax) * i / n, ay + (by - ay) * i / n - 60 * (1 - (2 * i / n - 1) ** 2), az + (bz - az) * i / n)
        for i in range(n):
            p, r = at(i), at(i + 1); q(inside, [(p[0], p[1] + 1, p[2]), (r[0], r[1] + 1, r[2]), (r[0], r[1] - 1, r[2]), (p[0], p[1] - 1, p[2])], "black", 1)
            if i: k.bulb(inside, p[0], p[1] - 5, p[2], 4, ("bulb_y", "bulb_r", "bulb_y", "bulb_b")[i % 4]); k.halo((p[0], p[1] - 5, p[2]), (1, 0), 18, 16, WARM, .3)
    # ---- both ends of the ship: a pointed bow with its winches, a flat stern
    C, n = (W + FAR) / 2, 14; edge = lambda t: (C - W) * math.sqrt(max(0, 1 - t ** 1.9))
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; a, b = x1 + (BOW - x1) * t0, x1 + (BOW - x1) * t1; up = lambda t: 20 * t * t
        for s in (-1, 1):
            za, zb = C + s * edge(t0), C + s * edge(t1); to = always
            q(to, [(a, up(t0) + 34, za), (b, up(t1) + 34, zb), (b, up(t1), zb), (a, up(t0), za)], "s_rail", 1.1)
            q(to, [(a, up(t0), za), (b, up(t1), zb), (b, deep + 26, C + (zb - C) * .72), (a, deep + 26, C + (za - C) * (1 - .28 * t0))], "s_hull", 1); q(to, [(a, deep + 26, C + (za - C) * (1 - .28 * t0)), (b, deep + 26, C + (zb - C) * .72), (b, deep - 6, C + (zb - C) * .66), (a, deep - 6, C + (za - C) * (1 - .34 * t0))], "s_red", .9)
        m = 10
        for j in range(m): f = lambda t, j: C + edge(t) * (2 * j / m - 1); q(always, [(a, up(t0), f(t0, j)), (b, up(t1), f(t1, j)), (b, up(t1), f(t1, j + 1)), (a, up(t0), f(t0, j + 1))], "s_deck", 1, px=(0, 0, 64, 64))
    for x, z in ((x1 + 190, 560), (x1 + 190, 900)):
        k.box(always, x - 40, x + 40, 0, 12, z - 40, z + 40, "s_teal", 1); k.tube(always, [(x, 12, z, 30), (x, 18, z, 30), (x, 20, z, 18), (x, 48, z, 15), (x, 50, z, 28), (x, 56, z, 28), (x, 57, z, 1)], "s_red", 60, 14, 1.1, 24)
    k.tube(always, [(BOW - 60, 14, C, 9), (BOW - 60, 330, C, 4)], "s_white", 48, 8, 1.05, 60); k.bulb(always, BOW - 60, 336, C, 6); k.halo((BOW - 60, 336, C), (0, 1), 60, 60, WARM, .5)
    k.box(always, x0 - 8, x0, deep, 0, W - 20, FAR, "s_hull", 1); k.box(inside, x0, x1, deep, 0, FAR - 20, FAR, "s_hull", 1)
    for z in range(W, FAR, 64): q(always, [(x0, 34, z), (x0, 34, z + 64), (x0, 0, z + 64), (x0, 0, z)], "s_rail", 1, px=(0, 0, 64, 34))
    # ---- seen from the open side, the covered stretches are two decks high: a gallery above the wall, and a roof
    over, TOP = k.over, 296
    for a, b in roofed:
        k.box(over, a, b, 134, TOP, W - 11, W - 1, "s_deck", .62, 64, 64); k.box(over, a, b, 134, 142, W - 1, W + 8, "s_teal", 1, 64, 32); k.box(over, a, b, 196, 202, W - 1, W + 3, "s_teal", .9, 64, 32); k.box(over, a, b, TOP - 16, TOP, W - 1, W + 12, "s_teal", .9, 64, 32)
        n = round((b - a) / 128); posts = [a + (b - a) * i / n for i in range(n + 1)]
        for i, x in enumerate(posts):
            k.box(over, max(a, x - 7), min(b, x + 7), 134, TOP, W - 1, W + 6, "s_teal", .95, 64, 64); k.box(over, max(a, x - 6), min(b, x + 6), TOP - 14, TOP, W, FAR, "s_teal", .7, 64, 32)
            if i < n and i % 3 != 2:
                for o in (34, 80): c = x + o; on = (i * 5 + o) % 7 < 3; q(over, [(c - 12, 182, W - .4), (c + 12, 182, W - .4), (c + 12, 158, W - .4), (c - 12, 158, W - .4)], "s_port" if on else "s_port_x", 1.7 if on else 1)
        k.box(over, a, b, TOP, TOP + 14, W - 11, FAR, "s_deck", .8, 64, 64)
        for e in (a, b): k.box(over, e - 5, e + 5, TOP - 18, TOP + 16, W - 12, FAR, "s_teal", .9, 64, 32)
    import harbour; harbour.build(k, deep, *level["harbour"])       # the far shore
    # ---- other boats out on the water
    for x, z in level["craft"]:
        k.box(always, x, x + 170, deep, deep + 20, z - 22, z + 22, "s_hull", 1.4); k.box(always, x + 26, x + 90, deep + 20, deep + 50, z - 15, z + 15, "s_white", 1.4); q(always, [(x + 30, deep + 44, z + 15.5), (x + 86, deep + 44, z + 15.5), (x + 86, deep + 28, z + 15.5), (x + 30, deep + 28, z + 15.5)], "s_win", 1.8); k.tube(always, [(x + 58, deep + 50, z, 3), (x + 58, deep + 96, z, 2)], "steel", 8, 6, 1, 8); k.bulb(always, x + 58, deep + 100, z, 5, "bulb_r"); k.halo((x + 58, deep + 100, z), (1, 0), 40, 34, RED, .5); k.halo((x + 58, deep + 38, z + 16), (1, 0), 70, 40, WARM, .35)


# ---------------- round 6
PLATES = ((-24, -31), (36, 8))                               # a press's two plates, from the spot the game gives for it

def belts(level, atlas, tick, near):
    """The belts as they are right now: ribbed slats and arrows, sliding the way they carry you."""
    out = []; (bx, by, bw, bh), (ax, ay, aw, ah) = atlas.at["f_slat"], atlas.at["f_arrow"]
    for left, long, lanes in level["belts"]:
        if not near[0] < left + long + 330 or not left - 20 < near[1]: continue
        for r0, r1, way in lanes:
            z0, z1 = max(322, r0 * 2 + 2), r1 * 2 - 6; go = tick * .5 * way; at = lambda x, z: left + x + z - 320; cuts = [z0 + (z1 - z0) * i / 5 for i in range(6)]
            n = round(long / 16); first = go % 16 - 16
            for i in range(n + 1):
                a, b = first + i * 16, first + i * 16 + 16; e, f = max(0, a), min(long, b)
                if f <= e: continue
                u0, u1 = bx + (e - a) * bw / 16, bx + (f - a) * bw / 16
                for p, r in zip(cuts, cuts[1:]):
                    out += [(at(e, p), 2.2, p, u0, by, 1.25), (at(f, p), 2.2, p, u1, by, 1.25), (at(f, r), 2.2, r, u1, by + bh, 1.25), (at(e, r), 2.2, r, u0, by + bh, 1.25)]
                    if a >= 0 and a + 3 <= long:             # a raised rib on every slat
                        for x0, x1, y0, y1, sh in ((a, a + 3, 3.8, 3.8, 1.9), (a, a, 2.2, 3.8, .8), (a + 3, a + 3, 3.8, 2.2, .7)): out += [(at(x0, p), y0, p, bx + 2, by, sh), (at(x1, p), y1, p, bx + 3, by, sh), (at(x1, r), y1, r, bx + 3, by + 8, sh), (at(x0, r), y0, r, bx + 2, by + 8, sh)]
            for i in range(-1, long // 56 + 1):              # arrows, one row every so often along the depth
                a = go % 56 + i * 56 + 6
                if a < 13 or a + 39 > long: continue
                l, r = (ax, ax + aw) if way > 0 else (ax + aw, ax)
                for z in range(int(z0) + 14, int(z1) - 30, 62): x = at(a, z + 13); out += [(x, 4.1, z, l, ay, 1.45), (x + 26, 4.1, z, r, ay, 1.45), (x + 26, 4.1, z + 26, r, ay + ah, 1.45), (x, 4.1, z + 26, l, ay + ah, 1.45)]
    return np.array(out, np.float32).reshape(-1, 6)

def factory(level, k):
    q, always, inside = k.quad, k.always, k.inside; x0, x1 = level["across"]; W = 320; F = level["road"] * 2; BACK, HIGH, FAR = 76, 470, 1210; rng = random.Random(6); COOL = (214, 226, 255)
    def machine(to, x, z, w, d, h, seed, face=1):
        """A cabinet with vents, a desk, pipes out of the top. face 1: its front looks towards you."""
        r = random.Random(seed); k.box(to, x, x + w, 0, h, z, z + d, r.choice(("f_steel", "f_brown", "f_steel")), 1); k.box(to, x - 5, x + w + 5, h, h + 7, z - 5, z + d + 5, "f_dark", 1.3); k.box(to, x - 5, x + w + 5, 0, 7, z - 5, z + d + 5, "f_dark", 1.3)
        e = z + d + .8 if face > 0 else z - .8
        for i, u in enumerate(range(int(x) + 8, int(x + w) - 58, 68)):
            pic = ("f_desk", "f_vent", "f_vent")[(i + seed) % 3]; a, b = (u, u + 60) if face > 0 else (u + 60, u); q(to, [(a, 74, e), (b, 74, e), (b, 14, e), (a, 14, e)], pic, 1.5 if pic == "f_desk" else 1)
        for u in range(int(x) + 20, int(x + w), 74):
            c = r.choice(("p_orange", "p_steel", "p_teal", "p_grey")); top = r.choice((190, 240, HIGH)); k.tube(to, [(u, h + 7, z + d / 2, 9), (u, top, z + d / 2, 9)], c, 32, 9, 1, 16); k.tube(to, [(u, h + 7, z + d / 2, 13), (u, h + 15, z + d / 2, 13)], "p_grey", 32, 9, 1, 8)
        k.bulb(to, x + 14, h + 12, z + d - 6, 4, r.choice(("bulb_r", "bulb_y", "bulb_g")))
    def column(to, x, z, w=16):
        k.box(to, x - w, x + w, 0, HIGH, z - w, z + w, "f_steel", 1); k.box(to, x - w - 5, x + w + 5, 0, 14, z - w - 5, z + w + 5, "f_warn", 1.1, 64, 16); k.box(to, x - w - 5, x + w + 5, 126, 136, z - w - 5, z + w + 5, "f_dark", 1.4)
    def crate(to, x, y, z, s): k.box(to, x - s, x + s, y, y + s * 2, z - s, z + s, "p_wood", 1, 48, 48)
    def pipe(to, a, b, y, z, r, pic):
        for m in range(9):
            u, v = m * math.tau / 9, (m + 1) * math.tau / 9; x = a
            while x < b: n = min(b, x + 256); q(to, [(x, y + math.sin(u) * r, z + math.cos(u) * r), (n, y + math.sin(u) * r, z + math.cos(u) * r), (n, y + math.sin(v) * r, z + math.cos(v) * r), (x, y + math.sin(v) * r, z + math.cos(v) * r)], pic, 1, px=(m * 3, 0, m * 3 + 3, 15)); x = n
        for x in range(int(a) + 60, int(b), 256): k.tube(to, [(x, y - r - 3, z, 1), (x, y - r - 2, z, r * .6), (x, y + r + 2, z, r * .6)], "p_grey", 32, 6, 1, 16)
    # ---- under the floor, and the floor beyond the original's
    k.ground(always, x0, x1, BACK, FAR, -46, "f_dark", 128, .8); k.ground(always, x0, x1, BACK, W, 0, "f_grate", 64)
    for a, b in ((x0, 0), (level["wall"][-1][0], x1)): k.ground(always, a, b, W, F, 0, "f_grate", 64)
    k.ground(inside, x0, x1, F, F + 22, .4, "f_warn", 64, 1.1, 16); [k.ground(to, x0, x1, F, FAR, 0, "f_grate", 64) for to in (inside, k.over)]
    # ---- the hall behind the fence: machines, pipes, the back wall going up into the dark
    k.box(always, x0, x1, 196, HIGH, BACK - 8, BACK, "f_brown", .8); k.box(always, x0, x1, 190, 200, BACK - 8, BACK + 10, "f_steel", 1)
    for x in range(int(x0) + 60, int(x1) - 60, 236): q(always, [(x, 392, BACK + .8), (x + 96, 392, BACK + .8), (x + 96, 214, BACK + .8), (x, 214, BACK + .8)], "f_window", 1.7); k.halo((x + 48, 300, BACK + 3), (1, 0), 110, 130, (255, 150, 70), .13)
    for y, z, r, c in ((206, 104, 12, "p_orange"), (232, 98, 8, "p_steel"), (152, 128, 7, "p_teal")): pipe(always, x0, x1, y, z, r, c)
    for i, x in enumerate(range(int(x0) + 90, int(x1) - 260, 470)):
        if not any(p - 160 < x + 90 < p + 260 for p in level["presses"]): machine(always, x, 130, 160 + 34 * (i % 3), 74, 96 + 14 * (i % 4), i)
    for x in range(int(x0) + 30, int(x1), 470): column(always, x, 236, 13)
    # ---- what the original's flat uprights carry: a real girder over the fence, with its pipes and ducts
    k.box(always, x0, x1, 96, 129, W - 24, W + 1, "f_steel", .9, 64, 32); k.box(always, x0, x1, 128, 133, W - 30, W + 8, "f_dark", 1.5, 64, 64); k.box(always, x0, x1, 92, 97, W - 28, W + 6, "f_dark", 1.4, 64, 64)
    for a, b in level["kerbs"]: k.box(always, a, b, 0, 14, W - 15, W - .8, "f_dark", 1.4, 64, 16)
    # ---- the presses: each has two plates, one behind the other, right on the spots where the original hurts you
    for p in level["presses"]:
        for a in (p, p + 72): k.box(always, a, a + 8, 0, 170, W - 6, W + 16, "f_steel", .95)
        k.box(always, p + 8, p + 72, 0, 130, W - 6, W, "f_dark", 1.2); k.box(always, p - 6, p + 122, 182, 226, W - 6, W + 34, "f_steel", 1); k.box(always, p - 10, p + 126, 226, 234, W - 10, W + 38, "f_dark", 1.4)
        for dx, z in PLATES:
            x, z = p + 56 + dx, 432 + z; k.box(always, x - 23, x + 23, 172, 218, W + 30, z + 24, "f_steel", 1); k.box(always, x - 25, x + 25, 218, 224, W + 30, z + 26, "f_dark", 1.4)
            k.box(always, x - 24, x + 24, 172, 182, z + 24, z + 25.4, "f_warn", 1.2, 64, 16); q(always, [(x - 20, 216, z + 24.8), (x + 20, 216, z + 24.8), (x + 20, 186, z + 24.8), (x - 20, 186, z + 24.8)], "f_danger", 1.4)
            k.tube(always, [(x, 224, z, 15), (x, 296, z, 15), (x, 302, z, 8), (x, HIGH, z, 8)], "p_steel", 32, 12, 1, 16)
            k.bulb(always, x + 17, 167, z + 20, 3.4, "bulb_r"); k.halo((x + 17, 167, z + 22), (1, 0), 24, 20, RED, .35)
            # the bed it comes down on, with a striped edge: stand off this and you are safe
            q(always, [(x - 23, 1, z - 22), (x + 23, 1, z - 22), (x + 23, 1, z + 22), (x - 23, 1, z + 22)], "f_dark", 1.7, px=(0, 0, 46, 44))
            for u0, u1, v0, v1 in ((-28, 28, -27, -22), (-28, 28, 22, 27), (-28, -23, -22, 22), (23, 28, -22, 22)): q(always, [(x + u0, 1.2, z + v0), (x + u1, 1.2, z + v0), (x + u1, 1.2, z + v1), (x + u0, 1.2, z + v1)], "f_hazard", 1.3, px=(0, 0, min(64, int(u1 - u0)), min(16, int(v1 - v0))) if u1 - u0 > v1 - v0 else (0, 0, 16, 44))
        for u, z in ((p + 20, W + 14), (p + 44, W + 18)): k.tube(always, [(u, 0, z, 7), (u, 128, z, 7)], "p_steel", 32, 8, .9, 16)
    # ---- the conveyor belts: beds, rollers, side rails and drives. What moves on them is drawn as it goes (see belts below)
    for left, long, lanes in level["belts"]:
        far = lanes[-1][1] * 2; at = lambda z: left + z - 320
        def rail(o0, o1, y0, y1, pic, sh, z0=322, z1=far):
            z = z0
            while z < z1:                                    # a beam that follows the slant
                n = min(z1, z + 32); A, B = at(z), at(n); c = dict(px=(0, 0, 32, 16))
                q(always, [(A + o0, y1, z), (A + o1, y1, z), (B + o1, y1, n), (B + o0, y1, n)], pic, sh * 1.2, px=(0, 0, 32, 32) if pic == "f_hazard" else (0, 0, 16, 32))
                q(always, [(A + o1, y1, z), (B + o1, y1, n), (B + o1, y0, n), (A + o1, y0, z)], pic, sh, **c); q(always, [(A + o0, y1, z), (B + o0, y1, n), (B + o0, y0, n), (A + o0, y0, z)], pic, sh * .8, **c); z = n
        q(always, [(at(322), .6, 322), (at(322) + long, .6, 322), (at(far) + long, .6, far), (at(far), .6, far)], "black", 1)
        for o in (0, long):
            s = -1 if o == 0 else 1; rail(*sorted((o + s * 5, o + s * 12)), 0, 5, "f_hazard", 1.1)
            n = 7                                            # the drum that the belt turns round
            for m in range(n):
                u, v = m * math.pi / n, (m + 1) * math.pi / n; a, b = (o + math.cos(u) * 5, math.sin(u) * 3.4), (o + math.cos(v) * 5, math.sin(v) * 3.4)
                q(always, [(at(322) + a[0], a[1], 322), (at(322) + b[0], b[1], 322), (at(far) + b[0], b[1], far), (at(far) + a[0], a[1], far)], "p_steel", .9, px=(0, m * 2, 30, m * 2 + 2))
        for i, (r0, r1, way) in enumerate(lanes[1:]): z = r0 * 2; k.box(always, at(z) - 4, at(z) + long + 4, 0, 3.4, z - 2, z + 2, "f_steel", 1.2, 64, 16)      # between two lanes
        # where it ends, at the railing: a housing with its motor and lamps
        z = far; k.box(always, at(z) - 14, at(z) + long + 14, 0, 26, z - 6, z + 26, "f_steel", 1.05, 64, 32); k.box(always, at(z) - 16, at(z) + long + 16, 26, 30, z - 8, z + 28, "f_dark", 1.4)
        q(always, [(at(z) - 14, 9, z - 6.6), (at(z) + long + 14, 9, z - 6.6), (at(z) + long + 14, 2, z - 6.6), (at(z) - 14, 2, z - 6.6)], "f_hazard", 1.3, px=(0, 0, 64, 7))
        for o in (-6, long + 6): k.bulb(always, at(z) + o, 34, z, 3.6, "bulb_y"); k.halo((at(z) + o, 34, z - 5), (1, 0), 26, 22, (255, 190, 70), .4)
        k.tube(always, [(at(z) + long / 2, 30, z + 10, 12), (at(z) + long / 2, 44, z + 10, 12), (at(z) + long / 2, 47, z + 10, 1)], "p_orange", 32, 12, 1, 16)
    # ---- behind you: a production line, robot arms, more machines, tall windows
    for x in range(int(x0), int(x1), 64): q(inside, [(x, 34, 640), (x + 64, 34, 640), (x + 64, 0, 640), (x, 0, 640)], "s_rail", .9, px=(0, 0, 64, 34))
    k.box(inside, x0, x1, 22, 34, 706, 770, "f_steel", 1, 64, 32); k.ground(inside, x0, x1, 710, 766, 34.6, "f_belt", 64, 1.1, 32); k.box(inside, x0, x1, 34, 38, 704, 709, "f_warn", 1, 64, 16)
    for x in range(int(x0) + 40, int(x1), 128): k.box(inside, x, x + 10, 0, 22, 710, 766, "f_dark", 1.4)
    for i, x in enumerate(range(int(x0) + 90, int(x1) - 60, 118)):
        if i % 5 == 4: k.tube(inside, [(x, 35, 738, 15), (x, 72, 738, 15), (x, 73, 738, 1)], "p_drum", 64, 12, 1.1, 48)
        elif i % 5 != 2: crate(inside, x, 35, 738, 15 + 4 * (i % 3))
    for i, x in enumerate(range(int(x0) + 330, int(x1) - 200, 590)):         # robot arms
        s = 1 if i % 2 else -1; z = 830; k.tube(inside, [(x, 0, z, 26), (x, 16, z, 26), (x, 18, z, 17), (x, 58, z, 15), (x, 60, z, 1)], "p_orange", 32, 12, 1, 16)
        def limb(a, b, w, pic="p_orange"):
            dx, dy, dz = (b[j] - a[j] for j in range(3)); n = math.sqrt(dx * dx + dy * dy + dz * dz)
            for ex, ey, ez in ((w, 0, 0), (0, w * .7, w * .7), (0, w * .7, -w * .7)):
                q(inside, [(a[0] - ex, a[1] - ey, a[2] - ez), (a[0] + ex, a[1] + ey, a[2] + ez), (b[0] + ex, b[1] + ey, b[2] + ez), (b[0] - ex, b[1] - ey, b[2] - ez)], pic, 1.1, px=(0, 0, 30, 16))
        A, B, C = (x, 52, z), (x + s * 34, 150, z + 14), (x + s * 14, 128, 748); limb(A, B, 10); limb(B, C, 8); limb(C, (C[0], 92, 742), 4, "p_steel")
        for u, v, w in (A, B, C): k.box(inside, u - 12, u + 12, v - 12, v + 12, w - 12, w + 12, "p_grey", 1.1, 32, 16)
        k.box(inside, C[0] - 9, C[0] + 9, 86, 94, 733, 751, "p_grey", 1.2, 32, 16); k.bulb(inside, B[0], B[1] + 17, B[2], 3.4, "bulb_y")
    for i, x in enumerate(range(int(x0) + 60, int(x1) - 300, 400)):
        if i % 3 == 1:                                       # a ladle of molten metal
            k.tube(inside, [(x + 90, 60, 1000, 40), (x + 90, 70, 1000, 56), (x + 90, 150, 1000, 66), (x + 90, 158, 1000, 70)], "p_grey", 32, 14, 1, 16); n = 14
            for m in range(n): u, v = m * math.tau / n, (m + 1) * math.tau / n; q(inside, [(x + 90, 148, 1000)] * 2 + [(x + 90 + math.cos(v) * 64, 148, 1000 + math.sin(v) * 64), (x + 90 + math.cos(u) * 64, 148, 1000 + math.sin(u) * 64)], "f_melt", 2, px=(0, 0, 16, 16))
            for s in (-74, 74): k.box(inside, x + 90 + s - 7, x + 90 + s + 7, 0, 176, 990, 1010, "f_steel", 1)
            k.box(inside, x + 10, x + 170, 170, 182, 994, 1006, "f_steel", 1); k.halo((x + 90, 160, 940), (1, 0), 150, 120, (255, 130, 40), .4); k.lamps.append((x + 90, 170, 960, 0, .2, -1, 1, .50, .16, 60000))
        else: machine(inside, x, 920, 200 + 40 * (i % 2), 110, 130 + 30 * (i % 3), i + 40, -1)
    for x in range(int(x0) + 200, int(x1), 512): column(inside, x, 668)
    k.box(inside, x0, x1, 0, HIGH, FAR, FAR + 10, "f_brown", .9)
    for x in range(int(x0) + 50, int(x1) - 120, 210): q(inside, [(x + 128, 400, FAR - 1), (x, 400, FAR - 1), (x, 150, FAR - 1), (x + 128, 150, FAR - 1)], "f_window", 1.8); k.halo((x + 64, 280, FAR - 5), (1, 0), 130, 170, (255, 150, 70), .16)
    for y, z, r, c in ((120, 1190, 12, "p_teal"), (420, 1180, 16, "p_orange")): pipe(inside, x0, x1, y, z, r, c)
    k.box(inside, x0, x1, 200, 208, 1080, FAR, "f_grate", .9); [q(inside, [(x + 64, 242, 1080), (x, 242, 1080), (x, 208, 1080), (x + 64, 208, 1080)], "s_rail", .9, px=(0, 0, 64, 34)) for x in range(int(x0), int(x1), 64)]
    # ---- up in the roof: trusses, a travelling crane, lamps in deep shades
    for to in (inside, k.over): k.box(to, x0, x1, HIGH, HIGH + 8, BACK - 8, FAR + 10, "f_dark", .8)
    for to in (inside, k.over):
        for x in range(int(x0) + 40, int(x1), 256):
            for y in (HIGH - 46, HIGH - 8): k.box(to, x - 5, x + 5, y, y + 8, BACK, FAR, "f_steel", .8, 64, 64)
            n = 14
            for i in range(n): a, b = BACK + (FAR - BACK) * i / n, BACK + (FAR - BACK) * (i + 1) / n; (h, g) = (HIGH - 42, HIGH - 6) if i % 2 else (HIGH - 6, HIGH - 42); q(to, [(x, h + 4, a), (x, g + 4, b), (x, g - 4, b), (x, h - 4, a)], "f_steel", .8, px=(0, 0, 64, 8))
    for z in (560, 1060): k.box(inside, x0, x1, 392, 410, z - 6, z + 6, "p_drum", 1, 64, 48)
    for X in level["cranes"]:
        k.box(inside, X - 12, X + 12, 404, 424, 550, 1070, "f_warn", 1, 64, 16); k.box(inside, X - 24, X + 24, 380, 408, 800, 850, "f_steel", 1.1)
        for e in (-6, 6): k.box(inside, X + e - 1, X + e + 1, 214, 382, 824, 826, "rope", 1, 8, 64)
        k.box(inside, X - 14, X + 14, 198, 216, 814, 836, "p_orange", 1.1, 32, 16); k.box(inside, X - 44, X + 44, 120, 176, 790, 860, "p_drum", 1.1, 64, 48)
        for e in (-40, 40): q(inside, [(X - 1, 200, 825), (X + 1, 200, 825), (X + e + 1, 176, 825), (X + e - 1, 176, 825)], "black", 1)
    for x, y, z, _, down, *_ in level["lamps"]:
        if down > -.9: continue
        k.box(always, x - 1, x + 1, y + 16, HIGH, z - 1, z + 1, "black", 1); k.tube(always, [(x, y, z, 24), (x, y + 10, z, 14), (x, y + 18, z, 7), (x, y + 20, z, 1)], "p_teal", 32, 12, .9, 16)
        for m in range(10): u, v = m * math.tau / 10, (m + 1) * math.tau / 10; q(always, [(x, y + 1, z)] * 2 + [(x + math.cos(v) * 20, y + 1, z + math.sin(v) * 20), (x + math.cos(u) * 20, y + 1, z + math.sin(u) * 20)], "lamp", 2)
        k.beam(x, y, z, .4, 150, .045, (.86, .92, 1))
    for x, s in ((x0, 1), (x1, -1)):                         # both ends: big steel doors
        for to in (inside, k.over): k.box(to, x - 6, x + 6, 0, HIGH, BACK, FAR, "f_steel", .9)
        for i, z in enumerate((340, 440)): k.box(inside, x + s * 6, x + s * 12, 0, 170, z, z + 96, "f_dark", 1.6); k.box(inside, x + s * 12, x + s * 13, 60, 76, z, z + 96, "f_warn", 1.3, 64, 16)


# ---------------- round 7
def companies(atlas):
    """Round 7: the head offices around the tower, each with its own mark. All made up."""
    from signs import Tube, WHITE
    from city import PINK, CYAN, YEL, GRN, RED, ORG, BLU
    def board(name, lines, col, edge, group, logo, back=(8, 8, 26), room=44, k=(2, 1), h=48):
        wide = max(len(t) * 6 * (k[0] if i == 0 else k[1]) for i, t in enumerate(lines)); t = Tube(room + wide + 8, h, edge, group, back); full = t.s; t.s = full[:, room - 4:]      # the words sit right of the mark
        y = 10 if len(lines) > 1 else h // 2 - 7 * k[0] // 2
        for i, words in enumerate(lines): t.text(words, y, col if i == 0 else WHITE, k[min(i, 1)]); y += 7 * k[0] + 6
        t.s = full; logo(t); s = t.s; r = np.random.default_rng(len(name))
        dark = (s[..., 3] == 255) & (r.random(s.shape[:2]) < .22); s[dark, :3] = (s[dark, :3] * .4 + np.array((26, 16, 12))).astype(np.uint8); atlas.add(name, s)
    def bison(t): t.blob([(12, 18), (17, 14), (27, 14), (32, 18), (30, 28), (26, 38), (22, 40), (18, 38), (14, 28)], ORG); t.line([(12, 18), (6, 17), (4, 11), (6, 7)], WHITE, 1.6); t.line([(32, 18), (38, 17), (40, 11), (38, 7)], WHITE, 1.6); t.line([(17, 23), (20, 25)], RED); t.line([(27, 23), (24, 25)], RED); t.line([(20, 35), (24, 35)], ORG, .9)
    def tommy(t): t.line([(4, 18), (64, 18)], YEL, 1.5); t.blob([(24, 15), (44, 15), (44, 22), (24, 22)], YEL); t.arc(36, 29, 7, 7, 0, 360, RED, 1.5); t.line([(27, 23), (24, 33)], YEL, 1.8); t.line([(24, 19), (14, 22), (5, 30), (5, 22), (14, 17)], ORG, 1.4); t.line([(50, 19), (49, 27)], YEL, 1.6); t.line([(58, 14), (58, 18)], YEL)
    def xhq(t): t.line([(8, 8), (36, 40)], RED, 3); t.line([(36, 8), (8, 40)], RED, 3)
    def hammer(t): t.blob([(8, 9), (32, 9), (36, 14), (32, 19), (8, 19)], CYAN); t.line([(20, 20), (20, 41)], ORG, 2.2)
    def viper(t): t.line([(8, 38), (22, 40), (34, 35), (30, 28), (16, 27), (10, 20), (16, 11), (28, 10)], GRN, 2.4); t.blob([(27, 6), (37, 9), (36, 13), (27, 14)], GRN); t.line([(37, 11), (42, 9)], RED, .9); t.line([(37, 11), (42, 14)], RED, .9)
    def razor(t): t.blob([(22, 6), (30, 18), (33, 28), (28, 38), (16, 38), (11, 28), (14, 18)], ORG); t.line([(22, 20), (26, 29), (22, 34), (18, 29), (22, 20)], YEL, 1.1)
    def iron(t): t.blob([(8, 9), (22, 5), (36, 9), (35, 26), (22, 42), (9, 26)], BLU); t.line([(15, 22), (20, 28), (30, 15)], WHITE, 1.6)
    def mega(t): t.arc(22, 24, 16, 16, 0, 360, PINK, 1.5); t.line([(13, 32), (13, 16), (22, 27), (31, 16), (31, 32)], WHITE, 1.8)
    def black(t): t.blob([(22, 6), (36, 22), (36, 30), (28, 32), (24, 28), (26, 40), (18, 40), (20, 28), (16, 32), (8, 30), (8, 22)], PINK)
    board("c_bison", ("BISON", "INDUSTRIES"), ORG, RED, 0, bison, k=(3, 2), h=56); board("c_tommy", ("TOMMY GUN", "ARMS COMPANY"), YEL, RED, 2, tommy, room=70, h=44); board("c_xhq", ("HQ",), WHITE, RED, 4, xhq, (22, 4, 10), 44, (5, 1))
    board("c_hammer", ("HAMMER", "STEEL WORKS"), CYAN, ORG, 6, hammer); board("c_viper", ("VIPER CHEM",), GRN, GRN, 2, viper, (4, 20, 12)); board("c_razor", ("RAZOR OIL",), ORG, YEL, 4, razor, (26, 10, 4))
    board("c_iron", ("IRONSIDE", "SECURITY"), WHITE, BLU, 0, iron); board("c_mega", ("MEGA CORP",), PINK, CYAN, 6, mega); board("c_black", ("BLACKJACK", "BANK AND TRUST"), PINK, WHITE, 4, black)
    import city; atlas.add("c_shadow", city.tall_sign("SHADOW", CYAN, PINK, 2))


def elevator(level, k):
    """The platform (always) stands still; the tower it climbs and the whole city (moving) are built from the
    plaza up, with the plaza's ground at 0, and slide down past it."""
    q, always, moving = k.quad, k.always, k.moving; rng = random.Random(7); N = 2.2; R2 = math.sqrt(2); C = (834, 262)
    P = lambda s, d=0: (C[0] + (-s - d) / R2, C[1] + (s - d) / R2)         # along the tower's face from its corner, d into it
    def wall(to, a, b, y0, y1, pic, shade=1.0, w=64, tall=64):
        (ax, az), (bx, bz) = a, b; n = math.hypot(bx - ax, bz - az); at = lambda d: (ax + (bx - ax) * d / n, az + (bz - az) * d / n); d = 0
        while d < n - .01:
            e = min(n, d + w); (x, z), (u, v) = at(d), at(e); h = y0
            while h < y1: t = min(y1, h + tall); q(to, [(x, t, z), (u, t, v), (u, h, v), (x, h, z)], pic, shade, px=(0, tall - (t - h), e - d, tall)); h = t
            d = e
    def prism(to, pts, y0, y1, pic, shade=1.0, w=64, tall=64, top=None):
        """An upright shape on any four ground points."""
        for i, (a, b) in enumerate(zip(pts, pts[1:] + pts[:1])): wall(to, a, b, y0, y1, pic, shade * (1, .8)[i % 2] if shade < 1.5 else shade, w, tall)
        for y in (y1, y0): q(to, [(x, y, z) for x, z in pts], top or pic, shade * (1.15 if y == y1 else .5), px=(4, 4, 30, 14))
    # ---- the platform
    Z0, Z1 = 262, 426; left, right = (lambda z: 1096 - z), (lambda z: 1354 - z); z = Z0
    while z < Z1:
        n = min(Z1, z + 32); a = 0
        while a < 258: b = min(258, a + 64); q(always, [(left(z) + a, 0, z), (left(z) + b, 0, z), (left(n) + b, 0, n), (left(n) + a, 0, n)], "e_deck", 1, px=(0, (z - Z0) % 64, b - a, (z - Z0) % 64 + n - z)); a = b
        z = n
    q(always, [(left(Z0), -16, Z0), (right(Z0), -16, Z0), (right(Z1), -16, Z1), (left(Z1), -16, Z1)], "f_dark", .5)
    for z in range(Z0 + 20, Z1, 40): k.box(always, left(z), right(z), -28, -16, z - 4, z + 4, "e_dark", .8, 80, 36)
    for z, a, b in ((Z1, left(Z1), right(Z1)),): prism(always, [(a, z), (b, z), (b + 7, z - 7), (a + 7, z - 7)], -1, 34, "e_green", 1, 80, 36)
    a, b = (right(Z1), Z1), (right(Z0), Z0); prism(always, [a, b, (b[0] - 9, b[1]), (a[0] - 9, a[1])], -1, 34, "e_green", 1, 80, 36)
    for p, r in (((left(Z1), Z1 + .6), (right(Z1), Z1 + .6)), ((right(Z1) + .5, Z1 + .5), (right(Z0) + .5, Z0 + .5))): wall(always, p, r, -18, -2, "e_warn", 1, 64, 16)
    def handrail(a, b): prism(always, [a, b, (b[0] + 4, b[1] - 6), (a[0] + 4, a[1] - 6)], 33, 38, "e_green", 1.3, 80, 5)
    handrail((left(Z1), Z1 + 1), (right(Z1), Z1 + 1)); handrail((right(Z1), Z1), (right(Z0) + 2, Z0 - 2))
    wall(always, (left(Z0), Z0), (right(Z0), Z0), 0, 36, "e_mesh", 1, 64, 36); k.box(always, left(Z0), right(Z0), 35, 39, Z0 - 2, Z0 + 2, "e_green", 1.3, 80, 4); k.box(always, left(Z0), right(Z0), -14, 3, Z0 - 6, Z0, "s_hull", 1.2)
    for x in range(int(left(Z0)) + 30, int(right(Z0)), 64): k.box(always, x - 2, x + 2, 0, 36, Z0 - 3, Z0, "e_warn", .9, 4, 16)
    # motor cabinets by the tower, gears, a lever, and lamps on poles
    k.box(always, 846, 876, 0, 46, 266, 286, "e_box", 1, 48, 64); k.box(always, 843, 879, 46, 50, 264, 288, "e_warn", 1.1, 64, 16); k.tube(always, [(888, 0, 276, 9), (888, 18, 276, 9), (888, 20, 276, 5), (888, 24, 276, 5)], "p_steel", 32, 12, 1, 16); k.box(always, 878, 906, 0, 10, 268, 284, "e_box", .9, 48, 10)
    k.box(always, 860, 862, 50, 66, 275, 277, "p_steel", 1, 32, 16); k.bulb(always, 861, 68, 276, 3.4, "bulb_r"); k.bulb(always, 850, 54, 284, 2.6, "bulb_g"); k.halo((850, 54, 285), (1, 0), 22, 20, (110, 255, 140), .4)
    k.box(always, 684, 706, 0, 40, 400, 418, "e_box", 1, 48, 64); k.box(always, 682, 708, 40, 44, 398, 420, "e_warn", 1.1, 64, 16)
    for x, z, y, *_ in ((852, 268, 150), (1072, 266, 150), (694, 410, 150)):
        k.tube(always, [(x, 0, z, 3), (x, y + 8, z, 2.4)], "p_steel", 32, 8, 1, 16); k.box(always, x - 12, x + 12, y, y + 9, z + 2, z + 14, "f_dark", 1.4); q(always, [(x - 10, y - .4, z + 3), (x + 10, y - .4, z + 3), (x + 10, y - .4, z + 13), (x - 10, y - .4, z + 13)], "lamp", 2); q(always, [(x - 10, y + 7, z + 14.6), (x + 10, y + 7, z + 14.6), (x + 10, y + 1, z + 14.6), (x - 10, y + 1, z + 14.6)], "lamp", 2); k.halo((x, y + 3, z + 16), (1, 0), 44, 36, (200, 225, 255), .5); k.beam(x, y, z + 8, .3, 100, .05, (.84, .92, 1))
    for s in (20, 214):                                      # the claws that hold on to the rails
        a, b = P(s - 12, -10), P(s + 12, -10); prism(always, [P(s - 12, -1), P(s + 12, -1), b, a], -14, 22, "e_warn", 1, 64, 16)
    # ---- the tower, storey by storey (128 each; a door every second one)
    TOP, S0, S1, W = 1296 + 640, 111, 211, 760
    doors = level["doors"]; cuts = [0] + [v for d in doors for v in (d, d + 104)] + [TOP]
    wall(moving, P(0), P(S0), 0, TOP, "e_wall", 1, 128, 128); wall(moving, P(S1), P(W), 0, TOP, "e_wall", 1, 128, 128)
    for a, b in zip(cuts[::2], cuts[1::2]):                   # above and below the doors
        y = a
        while y < b: n = min(b, (y // 128 + 1) * 128); wall(moving, P(S0), P(S1), y, n, "e_wall", 1, 128, int(n - y)) if n - y >= 1 else None; y = n
    wall(moving, P(0, W), P(0), 0, TOP, "e_wall", .8, 128, 128); wall(moving, P(W), P(W, W), 0, TOP, "e_wall", .8, 128, 128); wall(moving, P(W, W), P(0, W), 0, TOP, "e_wall", .8, 128, 128); q(moving, [(P(0)[0], TOP, P(0)[1]), (P(W)[0], TOP, P(W)[1]), (P(W, W)[0], TOP, P(W, W)[1]), (P(0, W)[0], TOP, P(0, W)[1])], "f_dark", 1)
    def flat(s0, s1, y0, y1, pic, shade, out=1.0): (x, z), (u, v) = P(s0, -out), P(s1, -out); q(moving, [(u, y1, v), (x, y1, z), (x, y0, z), (u, y0, v)], pic, shade)
    for i, d in enumerate(doors):
        e = 90; (ax, az), (bx, bz), (cx, cz), (dx, dz) = P(S0), P(S1), P(S1, e), P(S0, e)
        q(moving, [(cx, d + 104, cz), (dx, d + 104, dz), (dx, d, dz), (cx, d, cz)], "e_lobby", N)
        for a, b in ((P(S0, e), P(S0)), (P(S1), P(S1, e))): q(moving, [(a[0], d + 104, a[1]), (b[0], d + 104, b[1]), (b[0], d, b[1]), (a[0], d, a[1])], "e_lobby", N, px=(0, 0, 5, 104))
        q(moving, [(ax, d, az), (bx, d, bz), (cx, d, cz), (dx, d, dz)], "s_deck", 1.3); q(moving, [(ax, d + 104, az), (bx, d + 104, bz), (cx, d + 104, cz), (dx, d + 104, dz)], "e_lobby", N, px=(0, 1, 100, 10))
        for a, b in ((S0 - 9, S0), (S1, S1 + 9)): prism(moving, [P(a, -5), P(b, -5), P(b, 1), P(a, 1)], d, d + 112, "e_warn", 1.1, 64, 16)
        prism(moving, [P(S0, -5), P(S1, -5), P(S1, 1), P(S0, 1)], d + 104, d + 112, "e_warn", 1.1, 64, 16); prism(moving, [P(S0 - 9, -13), P(S1 + 9, -13), P(S1 + 9, 0), P(S0 - 9, 0)], d + 112, d + 117, "f_dark", 1.5)
        prism(moving, [P(S0, -9), P(S1, -9), P(S1, 0), P(S0, 0)], d - 5, d - .5, "s_hull", 1.3); flat(S0 + 13, S0 + 87, d + 122, d + 156, f"e_no{2 * i + 1}", N)
        for s in (S0 - 4, S1 + 4): x, z = P(s, -9); k.bulb(moving, x, d + 98, z, 3, "bulb_r")
        y = d + 176                                          # the storey between two doors: a row of offices
        for j, s in enumerate((40, 118, 196)): flat(s, s + 72, y, y + 46, "e_glass" if (i + j) % 3 else "e_glass_x", N if (i + j) % 3 else 1.1)
        for y in (d + 40, d + 176):
            for j, s in enumerate(range(290, W - 90, 118)): flat(s, s + 92, y, y + 54, "e_glass" if (i * 3 + j + y // 100) % 5 in (0, 2) else "e_glass_x", N if (i * 3 + j + y // 100) % 5 in (0, 2) else 1.1)
    for y in range(0, TOP, 128): prism(moving, [P(-3, -4), P(W, -4), P(W, 0), P(-3, 0)], y + 119, y + 126, "e_rail", .9, 32, 7) if not any(d - 1 < y + 122 < d + 118 for d in doors) else [prism(moving, [P(a, -4), P(b, -4), P(b, 0), P(a, 0)], y + 119, y + 126, "e_rail", .9, 32, 7) for a, b in ((-3, S0 - 10), (S1 + 10, W))]
    for s in (20, 214 + 30): prism(moving, [P(s - 7, -9), P(s + 7, -9), P(s + 7, 0), P(s - 7, 0)], 0, TOP, "e_rail", 1.1, 32, 64)
    prism(moving, [P(48, -4), P(64, -4), P(64, 0), P(48, 0)], 0, TOP, "e_wires", 1.3, 16, 64); prism(moving, [P(78, -7), P(88, -7), P(88, 0), P(78, 0)], 0, TOP, "p_steel", 1, 32, 16) if TOP < 0 else k.tube(moving, [(*(lambda p: (p[0], 0, p[1]))(P(84, -6)), 5), (*(lambda p: (p[0], TOP, p[1]))(P(84, -6)), 5)], "p_teal", 32, 8, 1.2, 16)
    # ---- the plaza, its trees and lamps
    k.ground(moving, -1100, 1750, -2100, 940, 0, "e_pave", 128, N); k.ground(moving, -1100, 3400, 940, 1010, 0, "e_pave", 128, N)
    k.ground(moving, -1600, 3400, 1010, 1270, -1, "e_road", 128, N, 64); k.ground(moving, 1750, 3400, -2100, 940, -1, "e_road", 128, N, 64); k.ground(moving, -1600, 3400, 1270, 2600, 0, "e_pave", 128, N)
    def tree(x, z, s=1.0):
        for dx, dz in ((26 * s, 0), (0, 26 * s), (18 * s, 18 * s), (18 * s, -18 * s)): q(moving, [(x - dx, 100 * s, z - dz), (x + dx, 100 * s, z + dz), (x + dx, 0, z + dz), (x - dx, 0, z - dz)], "e_tree", N)
        k.box(moving, x - 14, x + 14, 0, 9, z - 14, z + 14, "slabs", 1.2)
    for x in range(870, 1700, 62): tree(x, -30 + rng.randrange(8), rng.uniform(.85, 1.1))
    for x in range(400, 1700, 130): tree(x, 860, rng.uniform(1, 1.35))
    for z in range(120, 860, 120): tree(1660, z, rng.uniform(1, 1.35))
    for x, z in [(x, 930) for x in range(-200, 1750, 260)] + [(1400, 200), (1400, 560), (1180, 640), (860, 700)]:
        k.tube(moving, [(x, 0, z, 4), (x, 150, z, 2.6)], "steel", 8, 6, 1.4, 8); k.tube(moving, [(x, 150, z, 9), (x, 164, z, 9), (x, 166, z, 1)], "lamp", 8, 8, 2, 8)
    k.tube(moving, [(1180, 0, 480, 120), (1180, 22, 480, 120), (1180, 23, 480, 100), (1180, 12, 480, 98)], "slabs", 128, 24, 1.3, 16); n = 24       # a fountain, right under you
    for m in range(n): u, v = m * math.tau / n, (m + 1) * math.tau / n; q(moving, [(1180, 15, 480)] * 2 + [(1180 + math.cos(v) * 100, 15, 480 + math.sin(v) * 100), (1180 + math.cos(u) * 100, 15, 480 + math.sin(u) * 100)], "bulb_b", 1.0, px=(0, 0, 8, 8))
    k.tube(moving, [(1180, 0, 480, 14), (1180, 60, 480, 8), (1180, 62, 480, 40), (1180, 68, 480, 42), (1180, 69, 480, 1)], "slabs", 128, 14, 1.3, 16)
    import street
    names = ("blue", "wine", "cab", "moss", "cab", "wine")
    for i, x in enumerate(range(-900, 3100, 330)): street.car(lambda *a, **b: q(moving, *a, **b), names[i % 6], x + rng.randrange(120), 1050 + 110 * (i % 2), -1, 1 if i % 2 else -1)
    # ---- buildings
    def roof(x0, x1, z0, z1, h, seed):
        r = random.Random(seed); k.box(moving, x0 - 4, x1 + 4, h, h + 14, z0 - 4, z1 + 4, "s_hull", 1.5); w, d = x1 - x0, z1 - z0
        for _ in range(3): x, z = r.uniform(x0 + 20, x1 - 90), r.uniform(z0 + 20, z1 - 70); k.box(moving, x, x + r.uniform(40, 80), h + 14, h + r.uniform(34, 70), z, z + 46, "f_vent", .9)
        x, z = x0 + w * r.uniform(.3, .7), z0 + d * .5; k.tube(moving, [(x, h, z, 3), (x, h + 130, z, 1.5)], "p_steel", 32, 5, 1, 16); k.bulb(moving, x, h + 134, z, 5, "bulb_r")
    def block(x0, x1, z0, z1, h, pic, seed=0, top=True, near=0):
        """near: distance up to which a building gets single storeys picked one by one."""
        if pic == "e_office":
            r = random.Random(seed)
            for y in range(0, h, 128):
                t = min(128, h - y)
                for a, b, n in (((x0, z1), (x1, z1), x1 - x0), ((x1, z1), (x1, z0), z1 - z0), ((x0, z0), (x0, z1), z1 - z0), ((x1, z0), (x0, z0), x1 - x0)):
                    for d in range(0, int(n), 128): e = min(n, d + 128); at = lambda d: (a[0] + (b[0] - a[0]) * d / n, a[1] + (b[1] - a[1]) * d / n); (ax, az), (bx, bz) = at(d), at(e); q(moving, [(ax, y + t, az), (bx, y + t, bz), (bx, y, bz), (ax, y, az)], f"e_office{r.choice((0, 1, 1, 2, 2, 0, 3, 3))}", N, px=(0, 128 - t, e - d, 128))
            for d in range(int(x0), int(x1) + 1, 128): k.box(moving, d - 15, min(x1 + 6, d + 15), 0, h, z1, z1 + 14, "s_hull", 1.3, 64, 64)
        else:
            for a, b in (((x0, z1), (x1, z1)), ((x1, z1), (x1, z0)), ((x1, z0), (x0, z0)), ((x0, z0), (x0, z1))): wall(moving, a, b, 0, h, pic, N, 128, 128)
        k.box(moving, x0, x1, h - 1, h, z0, z1, "f_dark", 1); top and roof(x0, x1, z0, z1, h, seed)
    block(700, 1596, -560, -90, 640, "e_office", 1)
    for x0, x1, h in ((760, 1010, 1010), (1010, 1300, 1190), (1300, 1640, 1090)): block(x0, x1, -1000, -700, h, "e_blue", h); [k.box(moving, x - 9, x + 9, 0, h + 20, -700, -686, "s_hull", 1.4) for x in (x0 + 9, x1 - 9)]; k.bulb(moving, x1 - 9, h * .8, -684, 5, "bulb_r")
    for i, (x0, x1, z0, z1, h, pic) in enumerate((
            (300, 720, -1500, -1150, 1420, "e_night"), (800, 1150, -1700, -1300, 1500, "e_band"), (1240, 1500, -1500, -1200, 1370, "e_night"), (1580, 1950, -1800, -1380, 1640, "e_band"), (2060, 2500, -1500, -1100, 1300, "e_brown"),
            (-300, 180, -1900, -1400, 1700, "e_band"), (-1000, -520, -1500, -900, 1200, "e_night"),
            (2060, 2480, -900, -480, 1120, "e_brown"), (2060, 2420, -400, 20, 760, "e_night"), (2060, 2560, 120, 560, 1420, "e_band"), (2060, 2400, 640, 940, 560, "e_brown"), (2700, 3150, -700, 0, 1700, "e_blue"), (2720, 3100, 260, 800, 1240, "e_night"),
            (-1000, -500, 1330, 1800, 900, "e_brown"), (-420, -20, 1330, 1760, 1360, "e_blue"), (60, 420, 1330, 1700, 620, "e_night"), (500, 900, 1330, 1800, 1130, "e_band"), (980, 1360, 1330, 1700, 700, "e_brown"), (1440, 1820, 1330, 1820, 1480, "e_night"), (1900, 2300, 1330, 1700, 860, "e_blue"), (2380, 2850, 1330, 1900, 1220, "e_band"),
            (200, 700, 2100, 2500, 1650, "e_far"), (1000, 1420, 2150, 2550, 1560, "e_far"), (1800, 2300, 2150, 2600, 1800, "e_far"), (-1500, -1100, 100, 700, 1300, "e_blue"))): block(x0, x1, z0, z1, h, pic, i + 20)
    for i in range(46):                                      # the far city, only shapes and lights
        a = i * math.tau / 46 + rng.uniform(-.05, .05); r = rng.uniform(3000, 3900); x, z = 1000 + math.cos(a) * r, 300 + math.sin(a) * r; w = rng.uniform(150, 280); block(x - w, x + w, z - w, z + w, rng.randrange(900, 1900), "e_far", 0, False)
    # neon, on the roofs and on the walls that look this way
    def neon(name, x, y, z, size, way=(1, 0)):
        import city
        w, t = k.size(name); w *= size; t *= size; dx, dz = way; q(moving, [(x - dx * w / 2, y + t, z - dz * w / 2), (x + dx * w / 2, y + t, z + dz * w / 2), (x + dx * w / 2, y, z + dz * w / 2), (x - dx * w / 2, y, z - dz * w / 2)], name, 2)
        for e in (-.35, .35): u, v = x + dx * w * e, z + dz * w * e; k.box(moving, u - 3, u + 3, y - 60, y + 4, v - 3, v + 3, "steel", 1)
    for name, x, y, z, size, way in (("c_bison", 1170, 760, 1326, 2.2, (-1, 0)), ("c_tommy", 240, 680, 1326, 2.1, (-1, 0)), ("c_xhq", 1630, 640, 1322, 3.4, (-1, 0)), ("c_shadow", 2052, 420, 330, 3, (0, 1)),
                                     ("c_hammer", 2240, 800, -190, 2.4, (0, 1)), ("c_viper", 2052, 250, 790, 1.7, (0, 1)), ("c_razor", 2230, 620, 790, 1.8, (0, 1)), ("c_iron", 700, 520, 1322, 2.2, (-1, 0)),
                                     ("c_mega", 1155, 1230, -720, 1.8, (1, 0)), ("c_black", -220, 900, 1322, 2.2, (-1, 0))): neon(name, x, y, z, size, way)


# ---------------- round 8
def palace(level, k):
    """The gallery is the original's own wall, twice: once in front of you, once turned round behind you.
    Everything gold is round now, and Mr. X has a real room."""
    q, always, inside = k.quad, k.always, k.inside; X0, X1 = 100, 5120; W, B, H = 328, 600, 190; D = 577; END = X1 + D        # the far wall runs the other way: x becomes END - x
    HALO = (255, 196, 110); from levels import gate8, DOOR8; E = 512           # E: the gallery ends here, behind the wall with the double door
    def wall(to, a, b, y0, y1, pic, shade=1.0, w=64, tall=64):
        (ax, az), (bx, bz) = a, b; n = math.hypot(bx - ax, bz - az); at = lambda d: (ax + (bx - ax) * d / n, az + (bz - az) * d / n); d = 0
        while d < n - .01:
            e = min(n, d + w); (x, z), (u, v) = at(d), at(e); h = y0
            while h < y1 - .01: t = min(y1, h + tall); q(to, [(x, t, z), (u, t, v), (u, h, v), (x, h, z)], pic, shade, px=(0, tall - (t - h), e - d, tall)); h = t
            d = e
    def pillar(to, x, z, h, r=15): k.tube(to, [(x, 12, z, r), (x, h - 14, z, r)], "g_gold", 60, 15, 1, 64); k.tube(to, [(x, 0, z, r + 5), (x, 6, z, r + 5), (x, 9, z, r + 2), (x, 12, z, r + 3), (x, 14, z, r)], "g_gild", 60, 15, 1.15, 8); k.tube(to, [(x, h - 16, z, r), (x, h - 12, z, r + 3), (x, h - 5, z, r + 6), (x, h, z, r + 6)], "g_gold", 60, 15, 1.2, 8)
    def sconce(to, x, y, z, s=1):
        """A plate on the wall, an arm that reaches out from it, and three candles with real flames."""
        near = lambda a, b: (min(z + s * a, z + s * b), max(z + s * a, z + s * b))
        k.box(to, x - 6, x + 6, y - 16, y + 8, *near(0, 2.5), "g_mould", 1.2, 10, 10); k.box(to, x - 3.5, x + 3.5, y - 20, y - 16, *near(0, 2), "g_mould", 1.1, 10, 10); k.box(to, x - 3.5, x + 3.5, y + 8, y + 12, *near(0, 2), "g_mould", 1.1, 10, 10)
        k.box(to, x - 1.4, x + 1.4, y - 9, y - 6, *near(2, 20), "g_mould", 1.2, 10, 10); k.box(to, x - 13, x + 13, y - 7, y - 4.6, *near(15.5, 18.5), "g_mould", 1.2, 20, 4)
        for e, up in ((-12, 0), (0, 4), (12, 0)):
            c = z + s * 17; k.tube(to, [(x + e, y - 7 + up, c, .8), (x + e, y - 4 + up, c, 3.4), (x + e, y - 2.6 + up, c, 3.6)], "g_gold", 60, 9, 1.3, 8); up and k.tube(to, [(x, y - 6, c, 1.4), (x, y - 2, c, 1.4)], "g_gold", 60, 7, 1.2, 8)
            k.tube(to, [(x + e, y - 2.6 + up, c, 1.7), (x + e, y + 7 + up, c, 1.6), (x + e, y + 7.4 + up, c, .4)], "s_white", 64, 8, 1.5, 8)
            k.tube(to, [(x + e, y + 7.4 + up, c, .3), (x + e, y + 9.4 + up, c, 1.5), (x + e, y + 11 + up, c, 1.2), (x + e, y + 15 + up, c, .1)], "g_flame", 8, 7, 2, 8); k.halo((x + e, y + 11 + up, c + s * 2), (1, 0), 9, 11, (255, 210, 130), .46)
        k.halo((x, y + 8, z + s * .9), (1, 0), 62, 54, HALO, .34)
    def crown(x, y, z, big=1.0):                             # a chandelier
        k.box(inside, x - .8, x + .8, y + 12, H + (50 if big > 1 else 0), z - .8, z + .8, "g_mould", 1, 4, 16)
        for r, h, n in ((30 * big, 0, 10), (17 * big, 13 * big, 6)):
            k.tube(inside, [(x, y + h - 2, z, r), (x, y + h, z, r + 1.6), (x, y + h + 2, z, r)], "g_gold", 60, 20, 1.2, 8)
            for i in range(n): a = i * math.tau / n; u, v = x + math.cos(a) * r, z + math.sin(a) * r; k.tube(inside, [(u, y + h + 2, v, 1.1), (u, y + h + 8, v, 1.1)], "s_white", 64, 6, 1.6, 8); k.bulb(inside, u, y + h + 11, v, 2.3 * big, "lamp"); a2 = a + .3; q(inside, [(u, y + h + 1, v), (u + 1, y + h + 1, v + 1), (x + 1, y + 26 * big, z + 1), (x, y + 26 * big, z)], "g_gold", 1.2)
        for i in range(12): a = i * math.tau / 12 + .2; u, v = x + math.cos(a) * 24 * big, z + math.sin(a) * 24 * big; k.tube(inside, [(u, y - 9, v, .2), (u, y - 5, v, 1.5), (u, y - 1, v, .2)], "bulb_b", 8, 5, 1.7, 8)
        for ax in ((1, 0), (0, 1)): k.halo((x, y + 8, z), ax, 130 * big, 84 * big, HALO, .30)
    # ---- the gallery: over the original's wall, a frieze and a crown moulding; on the other side the same
    for to, z, s in ((always, W, 1), (inside, B, -1)):
        a, b = (E, X1); f = z + s * .4
        wall(to, (a, f), (b, f), 131, H, "g_red"); k.box(to, a, b, 129, 137, min(z, z + s * 6), max(z, z + s * 6), "g_mould", 1.1, 64, 8); k.box(to, a, b, H - 14, H, min(z, z + s * 12), max(z, z + s * 12), "g_mould", 1.15, 64, 14); k.box(to, a, b, 0, 9, min(z, z + s * 4), max(z, z + s * 4), "g_mould", 1, 64, 9)
        for x in level["pillars"]: pillar(to, x if s > 0 else END - x, z + s * 3, H)
        for x in level["sconces"]: sconce(to, x if s > 0 else END - x, 92, z, s)
        for x in level["windows"]:                           # sill and head of every window, thick enough to lean on
            x = x + 80 if s > 0 else END - x - 80; e = z + s * 7; k.box(to, x - 70, x + 70, 26, 31, min(z, e), max(z, e), "g_gild", .62); k.box(to, x - 72, x + 72, 119, 127, min(z, e), max(z, e), "g_mould", 1.2, 64, 8)
            for u in (-64, 64): k.tube(to, [(x + u, 0, z + s * 4, 5), (x + u, 5, z + s * 4, 5), (x + u, 6, z + s * 4, 2.4), (x + u, 119, z + s * 4, 2.4)], "g_gold", 60, 8, 1.1, 32)
    for i, x in enumerate(level["pedestals"]):
        k.box(always, x - 16, x + 16, 3, 36, 324, 350, "g_gold", 1, 60, 64); k.box(always, x - 19, x + 19, 0, 4, 321, 353, "g_mould", 1, 64, 4); k.box(always, x - 19, x + 19, 36, 40, 321, 353, "g_gild", 1.1)
        u = END - x; name = f"g_art{i % 3}"; q(inside, [(u + 58, 118, B - 5), (u - 58, 118, B - 5), (u - 58, 32, B - 5), (u + 58, 32, B - 5)], name, 1.15); k.box(inside, u - 60, u + 60, 30, 120, B - 4.6, B - .5, "g_mould", .8, 64, 16)      # its place on the far wall: a painting, lit from above
        k.box(inside, u - 24, u + 24, 124, 128, B - 16, B - 12, "g_mould", 1.2, 64, 4); k.halo((u, 112, B - 8), (1, 0), 80, 40, HALO, .26)
    k.ground(inside, 470, X1, 448, B, .1, "g_marble", 128); k.ground(k.road, 470, X1, W, 450, .12, "g_marble", 128)
    x = 430                                                  # the rug: down the middle of the hall, from the lift to the last room, a hand's breadth of marble on either side
    while x < X1 + 700: n = min(X1 + 700, x + 64); q(always, [(x, .26, 344), (n, .26, 344), (n, .26, 464), (x, .26, 464)], "g_rug", 1.1, px=(0, 0, n - x, 120)); q(always, [(x, .26, 584), (n, .26, 584), (n, .26, 464), (x, .26, 464)], "g_rug", 1.1, px=(0, 0, n - x, 120)); x = n
    q(always, [(424, .26, 344), (431, .26, 344), (431, .26, 584), (424, .26, 584)], "g_mould", 1)
    k.ground(inside, 526, X1, W, B, H, "g_ceiling", 64, .95)
    for x in level["pillars"]: k.box(inside, x - 10, x + 10, H - 12, H, W, B, "g_mould", 1, 64, 12); pillar(inside, x, B - 3, H) if all(abs(END - p - x) > 40 for p in level["pillars"]) and all(abs(END - p - 80 - x) > 95 for p in level["windows"]) and all(abs(END - p - x) > 80 for p in level["pedestals"]) else None
    for x in level["crowns"]: crown(x, 132, 480)
    k.box(inside, X1, X1 + 8, 0, H, W, B, "g_red", .9)       # the lift you came up in
    for z in (W + 60, W + 212): k.box(inside, X1 - 10, X1, 0, 122, z - 8, z + 8, "g_gold", 1, 60, 64)
    k.box(inside, X1 - 10, X1, 112, 126, W + 52, W + 220, "g_mould", 1.2, 64, 14); k.box(inside, X1 - 4, X1 - .5, 0, 112, W + 68, W + 135, "p_steel", .9, 32, 16); k.box(inside, X1 - 4, X1 - .5, 0, 112, W + 137, W + 204, "p_steel", .9, 32, 16); q(inside, [(X1 - 11, 124, W + 118), (X1 - 11, 124, W + 154), (X1 - 11, 113, W + 154), (X1 - 11, 113, W + 118)], "e_no11", 2)
    # ---- between the gallery and the room: a wall right across, with the double door in it, as wide as the rug.
    # Seen from the open side it carries on up and towards you (k.gate), so nothing behind it shows.
    T = 240; gate = k.gate; at = lambda z, d=0: (gate8(z) + d, z); Z0, P0, P1, TOP = 306, 352, 576, 390
    for d, pic in ((3, "g_red"), (-3, "g_trellis")):
        for a, b, y0 in ((Z0, P0, 0), (P0, P1, DOOR8), (P1, 1000, 0)): wall(gate, at(a, d), at(b, d), y0, TOP, pic)
        o = d * 1.7
        for a, b in ((Z0, P0 - 4), (P1 + 4, 1000)): wall(gate, at(a, o), at(b, o), 0, 9, "g_mould", 1, 64, 9)
        for y, t in ((129, 8), ((H if d > 0 else T) - 14, 14)): wall(gate, at(Z0, o), at(1000, o), y, y + t, "g_mould", 1.1, 64, t)
        wall(gate, at(P0 - 6, d * 2), at(P1 + 6, d * 2), DOOR8, DOOR8 + 10, "g_mould", 1.35, 64, 10); m = (P0 + P1) / 2
        wall(gate, at(m - 30, d * 2.2), at(m + 30, d * 2.2), DOOR8 + 10, DOOR8 + 16, "g_gild", 1.2, 64, 6); wall(gate, at(m - 14, d * 2.2), at(m + 14, d * 2.2), DOOR8 + 16, DOOR8 + 24, "g_gild", 1.35, 64, 8)
    for z in (P0, P1): x = gate8(z); q(gate, [(x - 3, DOOR8, z), (x + 3, DOOR8, z), (x + 3, 0, z), (x - 3, 0, z)], "g_dark", 2)
    q(gate, [(*at(P0, -3)[:1], DOOR8, P0), (at(P0, 3)[0], DOOR8, P0), (at(P1, 3)[0], DOOR8, P1), (at(P1, -3)[0], DOOR8, P1)], "g_dark", 2)
    for z in (P0, P1): x = gate8(z); k.tube(gate, [(x, 0, z, 8), (x, 5, z, 8), (x, 7, z, 5.5), (x, DOOR8 - 2, z, 5.5), (x, DOOR8 + 4, z, 9), (x, DOOR8 + 9, z, 1)], "g_gold", 60, 12, 1.2, 64)
    wall(always, (gate8(W), W + .4), (578, W + .4), 0, 131, "g_red"); wall(always, (gate8(W), W + 4), (578, W + 4), 0, 9, "g_mould", 1, 64, 9)      # the gallery's wall, on to that corner
    k.box(inside, 470, 512, 0, T, B, B + 6, "g_trellis", 1)
    wall(inside, (500, B - .4), (580, B - .4), 0, 131, "g_red"); wall(inside, (500, B - 4), (580, B - 4), 0, 9, "g_mould", 1, 64, 9)
    k.ground(k.road, X0, 471, 440, 450, .1, "g_marble", 128); k.ground(k.road, 470, 580, 308, W + 1, .12, "g_marble", 128)
    # ---- Mr. X's room
    R, F = 308, 760
    k.ground(inside, X0, 470, 448, F, .1, "g_marble", 128); k.ground(inside, X0, 526, R, F, T, "g_ceiling", 64, .8)
    wall(always, (X0, R + .4), (578, R + .4), 121, T, "g_trellis"); wall(always, (X0, R + .3), (128, R + .3), 0, 122, "g_trellis"); wall(always, (480, R + .3), (578, R + .3), 0, 122, "g_trellis"); k.box(always, X0, 578, T - 16, T, R, R + 14, "g_mould", 1.1, 64, 16)
    k.box(inside, X0 - 6, X0, 0, T, R, F, "g_trellis", 1); k.box(inside, X0, 470, 0, T, F, F + 6, "g_trellis", 1); k.box(inside, 470, 474, 0, T, B, F, "g_trellis", 1)
    for a, b in (((X0 + 4, R), (X0 + 4, F)), ((X0, F - 4), (470, F - 4)), ((466, B), (466, F))): wall(inside, a, b, 0, 10, "g_mould", 1, 64, 10); wall(inside, a, b, 40, 46, "g_mould", 1, 64, 6)
    for x, z in ((X0 + 14, R + 16), (X0 + 14, F - 14), (456, 600), (456, F - 14), (285, F - 14)): pillar(always if z < 330 else inside, x, z, T, 13)
    for i, (x, z, way) in enumerate(((X0 + 1, 430, (0, 1)), (X0 + 1, 640, (0, 1)), (190, F - 1, (1, 0)), (376, F - 1, (1, 0)))):          # tall windows with heavy curtains, the city waking up behind them
        dx, dz = way; e = (4, 0) if way == (0, 1) else (0, -4)
        at = lambda u, n: (x + dx * u + e[0] * n, z + dz * u + e[1] * n)
        for u0, u1, n, pic, y0, y1, sh in ((-34, 34, .3, "g_window", 44, 176, 1.7), (-58, -26, 1.2, "g_curtain", 6, 186, .72), (26, 58, 1.2, "g_curtain", 6, 186, .72), (-60, 60, 2, "g_curtain", 164, 192, .8)):
            (ax, az), (bx, bz) = at(u0, n), at(u1, n); q(inside, [(ax, y1, az), (bx, y1, bz), (bx, y0, bz), (ax, y0, az)], pic, sh, **(dict(px=(0, 92, 48, 120)) if n == 2 else {}))
        (ax, az), (bx, bz) = at(-62, 2.4), at(62, 2.4); wall(inside, (ax, az), (bx, bz), 190, 198, "g_mould", 1.2, 64, 8); k.halo((at(0, 1.5)[0], 110, at(0, 1.5)[1]), way, 70, 130, (120, 200, 210), .16)
    for x in (196, 384): k.box(always, x - 16, x + 16, 3, 36, 322, 350, "g_gold", 1, 60, 64); k.box(always, x - 19, x + 19, 0, 4, 319, 353, "g_mould", 1, 64, 4); k.box(always, x - 19, x + 19, 36, 40, 319, 353, "g_gild", 1.1)
    for x in (148, 420, 468): sconce(always, x, 100, R, 1)
    k.box(always, 208, 368, 8, 16, R, R + 7, "g_mould", 1.2, 64, 8)
    # the throne: lion feet, scrolled crown, gold balls on the arms, buttoned velvet
    T0 = 288; tri = lambda to, pts, pic, sh: q(to, list(pts) + [pts[-1]], pic, sh, px=(4, 4, 24, 24))
    k.box(always, 250, 326, 0, 3, 310, 378, "g_gild", .8); k.box(always, 253, 323, 3, 6, 311, 374, "g_mould", 1, 64, 4); k.box(always, 256, 320, 6, 6.8, 312, 371, "g_red", 1.4)
    k.box(always, T0 - 19, T0 + 19, 14, 21, 313, 331, "g_mould", 1.1, 64, 7); k.box(always, T0 - 17, T0 + 17, 21, 26, 315, 331, "g_velvet", 1.3, 32, 32); k.box(always, T0 - 18, T0 + 18, 21, 66, 311, 314.5, "g_gold", 1, 60, 64)
    for a, b, y0, y1, z0, z1 in ((-15, 15, 26, 60, 314.5, 317), (-12, 12, 30, 57, 317, 318.6)): k.box(always, T0 + a, T0 + b, y0, y1, z0, z1, "g_velvet", 1.5, 32, 32)
    for s in (-1, 1):
        x = T0 + s * 19; k.tube(always, [(x, 7, 313.5, 3), (x, 68, 313.5, 2.6), (x, 70, 313.5, 4), (x, 75, 313.5, 3.6), (x, 78, 313.5, .3)], "g_gold", 60, 10, 1.25, 64)
        q(always, [(x, 62, 314), (x + s * 1.5, 52, 323), (x + s * 1.5, 24, 325), (x, 24, 314)], "g_velvet", 1.2); q(always, [(x + s * 1.6, 63, 314), (x + s * 3.1, 53, 324), (x + s * 3.1, 24, 326), (x + s * 1.6, 24, 314)], "g_gild", 1)      # the wings
        k.box(always, x - 3.4, x + 3.4, 34, 38, 314, 342, "g_mould", 1.2, 28, 5); k.box(always, x - 2.4, x + 2.4, 38, 39.6, 318, 337, "g_velvet", 1.3, 32, 32)
        k.tube(always, [(x, 6.8, 341, 5), (x, 10, 341, 5.4), (x, 13, 341, 3), (x, 31, 341, 3.6), (x, 33, 341, 5)], "g_gold", 60, 10, 1.2, 32)
        k.tube(always, [(x, 33, 341, 3), (x, 35, 341, 5.4), (x, 38.5, 341, 6.4), (x, 42, 341, 5.4), (x, 44.6, 341, 2.4), (x, 45, 341, .2)], "g_gild", 60, 12, 1.5, 8)
        for t in (-3, 0, 3): k.box(always, x + t - 1.1, x + t + 1.1, 6.8, 10, 344, 349, "g_gild", 1.2)        # toes
        for m in range(8): a, b = m * math.pi / 8, (m + 1) * math.pi / 8; tri(always, [(x + s * 1, 66, 317), (x + s * (1 + 7 * math.sin(a)), 66 + 7 * math.cos(a), 317), (x + s * (1 + 7 * math.sin(b)), 66 + 7 * math.cos(b), 317)], "g_gild", 1.4)
    arch = [(T0 + 19 * math.cos(a), 66 + 13 * math.sin(a)) for a in [m * math.pi / 12 for m in range(13)]]
    for (x0, y0), (x1, y1) in zip(arch, arch[1:]):
        for z in (311, 317): tri(always, [(T0, 64, z), (x0, y0, z), (x1, y1, z)], "g_gild", 1.2)
        q(always, [(x0, y0, 310.5), (x1, y1, 310.5), (x1, y1, 318), (x0, y0, 318)], "g_mould", 1.4)
    k.tube(always, [(T0, 70, 317, .3), (T0, 71, 318, 3.4), (T0, 74, 318, 4), (T0, 77, 317, .3)], "bulb_r", 8, 8, 1.4, 8)
    # the great window behind it: posts, rail, sill and two lions' masks, all in the round
    for x in (211, 364):
        k.tube(always, [(x, 8, 312, 6), (x, 12, 312, 6), (x, 13, 312, 3.6), (x, 34, 312, 3.6)], "g_gold", 60, 10, 1.15, 32)
        for y in (34, 58, 64, 70, 100): k.tube(always, [(x, y, 312, 3.6), (x, y + 1, 312, 5), (x, y + 3, 312, 5), (x, y + 4, 312, 3.6)], "g_gild", 60, 10, 1.4, 8)
        k.tube(always, [(x, 34, 312, 3.6), (x, 104, 312, 3.6), (x, 106, 312, 5.4), (x, 112, 312, 5.4), (x, 114, 312, 2), (x, 114.4, 312, .1)], "g_gold", 60, 10, 1.2, 64)
    k.box(always, 214, 361, 101, 107, R, R + 6, "g_mould", 1.25, 64, 6)
    for x in (240, 336):
        for a in range(14): u, v = a * math.tau / 14, (a + 1) * math.tau / 14; tri(always, [(x, 107, 317), (x + 9 * math.cos(u), 107 + 9 * math.sin(u), 313.5), (x + 9 * math.cos(v), 107 + 9 * math.sin(v), 313.5)], "g_gild", 1.1 if a % 2 else .8)      # the mane
        k.tube(always, [(x, 100.5, 317, 1), (x, 102.5, 317, 4), (x, 107, 316.5, 5.2), (x, 111, 316, 4), (x, 112.6, 315, .5)], "g_gild", 60, 10, 1.45, 8); k.box(always, x - 2, x + 2, 102, 106, 319, 323, "g_gild", 1.5); [k.box(always, x + e - .8, x + e + .8, 107.4, 109, 320.6, 321.9, "g_dark", 1) for e in (-2.2, 2.2)]
        for s in (-1, 1): k.tube(always, [(x + s * 13, 102, 313.5, .5), (x + s * 13, 104, 313.5, 3.6), (x + s * 13, 107, 313.5, .5)], "g_gild", 60, 8, 1.3, 8)
    # the rest of the room, on the side you only see when you are in it: a desk, two armchairs, a fire, a safe, a clock
    k.ground(inside, 170, 402, 470, 690, .5, "g_gild", 64, .9); k.ground(inside, 175, 397, 475, 685, .8, "g_red", 64, 1.3)
    k.box(inside, 226, 346, 32, 36, 596, 648, "g_wood", 1.3, 64, 32); k.box(inside, 224, 348, 30.5, 32, 594, 650, "g_mould", 1.1, 64, 4); k.box(inside, 236, 336, 36, 36.5, 604, 640, "g_teal", 1.2, 64, 16); k.box(inside, 242, 330, 4, 31, 604, 610, "g_wood", 1, 64, 32)
    for a, b in ((230, 262), (310, 342)):
        k.box(inside, a, b, 2, 31, 600, 644, "g_wood", 1.1, 64, 32); k.box(inside, a - 1, b + 1, 0, 3, 599, 645, "g_mould", 1, 64, 4)
        for y in (5, 14, 23): k.box(inside, a + 3, b - 3, y, y + 7, 644, 645.4, "g_wood", 1.4, 64, 32); k.box(inside, (a + b) / 2 - 3, (a + b) / 2 + 3, y + 3, y + 4.4, 645, 647, "g_gild", 1.5); k.box(inside, a + 3, b - 3, y, y + 7, 598.6, 600, "g_wood", 1.4, 64, 32)
    for x, z, n in ((244, 612, 4), (244, 624, 3), (262, 612, 5), (262, 625, 2), (253, 636, 1)): [k.box(inside, x - 7 + m % 2, x + 7 + m % 2, 36.5 + m * 3, 39.3 + m * 3, z - 4, z + 4, "g_cash", 1.4, 16, 8) for m in range(n)]
    for m, (x, z) in enumerate(((318, 632), (326, 632), (334, 632), (322, 632), (330, 632), (326, 632))): y = 36.5 + 4 * (0 if m < 3 else 1 if m < 5 else 2); k.box(inside, x - 3.6, x + 3.6, y, y + 3.6, z - 7, z + 7, "g_gild", 1.5)
    k.tube(inside, [(322, 36, 610, 5), (322, 38, 610, 5), (322, 39, 610, 1), (322, 50, 610, 1)], "g_gold", 60, 9, 1.3, 16); k.box(inside, 312, 332, 50, 55, 606, 614, "g_teal", 1.5, 64, 16); q(inside, [(313, 49.8, 607), (331, 49.8, 607), (331, 49.8, 613), (313, 49.8, 613)], "lamp", 2); k.halo((322, 48, 610), (1, 0), 26, 18, (200, 255, 200), .3)      # a banker's lamp
    k.box(inside, 284, 298, 36.5, 40, 610, 620, "g_dark", 2, 8, 8) if False else k.box(inside, 283, 299, 36.5, 41, 609, 620, "g_door", .7, 34, 84); k.box(inside, 280, 302, 43, 46, 612, 617, "g_door", .9, 34, 84); [k.box(inside, x - 1, x + 1, 41, 43, 613, 616, "g_gild", 1.3) for x in (286, 296)]                       # the telephone
    def chair(x, z, s):                                      # a club chair facing along x
        a, b = (x - 17, x + 17); k.box(inside, a, b, 3, 17, z - 20, z + 20, "g_hide", 1, 32, 32); k.box(inside, x - 12 + s * 3, x + 14 + s * 3, 17, 21, z - 13, z + 13, "g_hide", 1.4, 32, 32); u = x - s * 15; k.box(inside, u - 5, u + 5, 6, 42, z - 19, z + 19, "g_hide", 1.15, 32, 32); k.box(inside, u - 6, u + 6, 40, 45, z - 20, z + 20, "g_hide", 1.4, 32, 32)
        for e in (-1, 1): k.box(inside, a, b, 6, 27, z + e * 17 - 4, z + e * 17 + 4, "g_hide", 1.2, 32, 32); k.box(inside, a - 1, b + 1, 27, 30, z + e * 17 - 5, z + e * 17 + 5, "g_hide", 1.5, 32, 32); [k.tube(inside, [(v, 0, z + e * 16, 1.4), (v, 4, z + e * 16, 2.2)], "g_gild", 60, 6, 1.2, 8) for v in (a + 3, b - 3)]
    chair(196, 540, 1); chair(376, 540, -1)
    # the fireplace between the two windows on the left
    x = X0; k.box(inside, x, x + 20, 0, 58, 500, 512, "slabs", 1.3); k.box(inside, x, x + 20, 0, 58, 560, 572, "slabs", 1.3); k.box(inside, x, x + 20, 46, 58, 512, 560, "slabs", 1.2); k.box(inside, x, x + 25, 58, 63, 494, 578, "g_mould", 1.2, 64, 5); k.box(inside, x, x + 34, 0, 3, 496, 576, "slabs", 1); k.box(inside, x + .3, x + 1.5, 3, 46, 512, 560, "g_dark", 1)
    for d, sh in ((6, 2), (11, 2)): q(inside, [(x + d, 42 - d, 558), (x + d, 42 - d, 514), (x + d, 4, 514), (x + d, 4, 558)], "g_fire", sh)
    for z0, y in ((518, 4), (526, 9)): k.box(inside, x + 6, x + 15, y, y + 5, z0, z0 + 32, "g_wood", .9, 64, 32)
    for r, a in ((30, .5), (75, .26)): k.halo((x + 16, 22, 536), (0, 1), r, r * .8, (255, 140, 50), a)
    k.box(inside, x, x + 3, 72, 132, 502, 570, "g_mould", 1.1, 64, 16); q(inside, [(x + 3.4, 128, 566), (x + 3.4, 128, 506), (x + 3.4, 76, 506), (x + 3.4, 76, 566)], "g_art2", 1.3)
    for z in (504, 568): k.tube(inside, [(x + 12, 63, z, 4), (x + 12, 65, z, 5), (x + 12, 72, z, 6), (x + 12, 78, z, 3), (x + 12, 82, z, 4.4), (x + 12, 82.4, z, .5)], "g_teal", 64, 9, 1.4, 16)
    # the safe, open, and a tall clock on the right
    a, z = 470, 640; k.box(inside, a - 34, a - 1, 4, 60, z - 26, z - 23, "p_steel", .8, 32, 16); k.box(inside, a - 34, a - 1, 4, 60, z + 23, z + 26, "p_steel", .8, 32, 16); k.box(inside, a - 34, a - 1, 1, 5, z - 26, z + 26, "p_steel", .8, 32, 16); k.box(inside, a - 34, a - 1, 58, 62, z - 26, z + 26, "p_steel", 1, 32, 16); k.box(inside, a - 5, a - 1, 5, 58, z - 23, z + 23, "g_dark", 1); k.box(inside, a - 32, a - 4, 31, 33, z - 23, z + 23, "p_steel", 1, 32, 16)
    for m in range(9): v = z - 16 + (m % 3) * 16; y = (5, 9, 13)[m // 3]; k.box(inside, a - 28, a - 10, y, y + 3.6, v - 6 + (m // 3), v + 6 - (m // 3), "g_gild", 1.5)
    for m in range(8): v = z - 15 + (m % 4) * 10; y = 33 + 3 * (m // 4); k.box(inside, a - 24, a - 10, y, y + 2.8, v - 4, v + 4, "g_cash", 1.5, 16, 8)
    k.box(inside, a - 84, a - 34, 3, 61, z + 26, z + 32, "p_steel", 1.1, 32, 16); k.tube(inside, [(a - 58, 26, z + 23, 1), (a - 58, 38, z + 23, 1)], "g_gild", 60, 6, 1.4, 8); k.box(inside, a - 64, a - 52, 31, 33, z + 22, z + 24, "g_gild", 1.5); k.halo((a - 35, 26, z), (0, 1), 30, 30, (255, 214, 110), .22)
    z = 712; k.box(inside, a - 18, a - 1, 0, 14, z - 13, z + 13, "g_wood", 1.2, 64, 32); k.box(inside, a - 15, a - 1, 14, 74, z - 10, z + 10, "g_wood", 1, 64, 32); k.box(inside, a - 18, a - 1, 74, 102, z - 13, z + 13, "g_wood", 1.2, 64, 32); k.box(inside, a - 19, a - 1, 102, 106, z - 15, z + 15, "g_mould", 1.2, 64, 4); k.box(inside, a - 15.6, a - 14.8, 20, 70, z - 6, z + 6, "g_dark", 1); k.box(inside, a - 17, a - 15.6, 34, 70, z - .6, z + .6, "g_gild", 1.4)
    for r, pic, e, sh in ((11, "g_gild", 18.4, 1.3), (9, "s_white", 18.8, 1.5), (4.4, "g_gild", 17.2, 1.5)):
        cy = 88 if r > 5 else 32
        for m in range(14): u, v = m * math.tau / 14, (m + 1) * math.tau / 14; tri(inside, [(a - e, cy, z), (a - e, cy + r * math.sin(u), z + r * math.cos(u)), (a - e, cy + r * math.sin(v), z + r * math.cos(v))], pic, sh)
    k.box(inside, a - 19.6, a - 19, 88, 95, z - .6, z + .6, "g_dark", 1); k.box(inside, a - 19.6, a - 19, 87.4, 88.6, z - 5, z, "g_dark", 1)
    crown(290, 176, 540, 1.7)
    # above the cornice the wall goes on up into the dark, and past either end the room goes on, so no view meets a black hole
    for a, b, z, h, pic in ((526, X1 + 700, W - 3, H, "g_red"), (-600, 526, R - 3, T, "g_trellis")):
        wall(always, (a, z), (b, z), h, h + 128, pic, .7); k.box(always, a, b, h + 128, h + 142, z, z + 12, "g_mould", .7, 64, 14); k.ground(k.over, a, b, z, 1000, h + 142, "g_ceiling", 64, .8)
        for x in range(int(a) + 60, int(b), 256): k.box(k.over, x - 7, x + 7, h + 130, h + 142, z, 1000, "g_mould", .7, 64, 14)
    k.ground(always, -600, X1 + 700, 446, 900, -.6, "g_marble", 128, 1.45)      # and on this side of the carpet, for the widest zoom
    k.ground(always, X1, X1 + 700, W - 3, 448, -.3, "g_marble", 128, .8); k.ground(always, -600, X0, R - 3, 448, -.3, "g_marble", 128, .8)
    wall(always, (X1, W - 3), (X1 + 700, W - 3), 0, H, "g_red", .8); wall(always, (-600, R - 3), (X0, R - 3), 0, T, "g_trellis", .8)
    for y, t in ((0, 9), (129, 8), (H - 14, 14)): k.box(always, X1, X1 + 700, y, y + t, W - 3, W + 5, "g_mould", .9, 64, t)
    for y, t in ((0, 10), (40, 6), (T - 16, 16)): k.box(always, -600, X0, y, y + t, R - 3, R + 5, "g_mould", .9, 64, t)
    for x in (X1 + 120, X1 + 330, X1 + 540): pillar(always, x, W + 3, H)
    for x in (X0 - 150, X0 - 360): pillar(always, x, R + 16, T, 13)
