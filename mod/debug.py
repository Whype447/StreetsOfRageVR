"""The debug menu's helpers: who and what can be put in the street. Each round only keeps its own
fighters' pictures ready, so for a guest from another round they are unpacked straight from your ROM."""
import numpy as np

SKIN = (0x000, 0x1FF, 0x049, 0x00B, 0x05E, 0x0EF)            # the six colours all fighters share (3 bits each)
CLOTHES = (0x00B, 0x017, 0x124, 0x092, 0x00D, 0x003)
PUNKS, FIGHTERS = (0x014, 0x077, 0x025, 0x0CE, 0x0D3, 0x059, 0x112, 0x012, 0x02F, 0x049), (0x12D, 0x0DB, 0x152, 0x109, 0x08A, 0x051, 0x112, 0x02F, 0x012, 0x049)
# who: object kind, then packed pictures as (place in the ROM, place in video memory), colours (a list, or where the ROM keeps them)
WHO = dict(thug=(0x20, ((0x20172, 0x4B80),), (0x162, 0x0D1, 0x017, 0) + CLOTHES), punk=(0x24, ((0x21708, 0x4B80),), PUNKS),
           fighter=(0x25, ((0x22BFE, 0x4B80),), FIGHTERS), nora=(0x26, ((0x245E0, 0x4B80),), (0x162, 0x0D1, 0x017, 0) + CLOTHES),
           juggler=(0x27, ((0x258F8, 0x4B80),), (0x162, 0x0D1, 0x017, 0) + CLOTHES),
           antonio=(0x56, ((0x29264, 0x4B80),), 0x2F4A2), souther=(0x55, ((0x27162, 0x4B80),), 0x2F44E),
           abadede=(0x30, ((0x31DC4, 0x4B80), (0x32CD6, 0x6860), (0x339EA, 0x7FC0)), 0x3513C), bigben=(0x57, ((0x2BC48, 0x4B80),), 0x2F4DE), twin=(0x58, (), 0x2F532),
           mrx=(0x35, ((0x2F55A, 0x4B80), (0x2FFC0, 0x5D80), (0x30FD8, 0x76C0)), 0x35172))
PLAIN = ("thug", "punk", "fighter", "nora", "juggler")       # ordinary enemies: one block of pictures, wherever the round put it
PARTS = {0x31: "abadede", 0x36: "mrx", 0x37: "mrx", 0x38: "mrx", 0x96: "antonio", 0x97: "bigben", 0x28: "juggler"}     # what they bring along
ENEMIES = (("THUG", "thug"), ("PUNK", "punk"), ("MARTIAL ARTIST", "fighter"), ("WHIP WOMAN", "nora"), ("JUGGLER", "juggler"))
BOSSES = (("ANTONIO", "antonio"), ("SOUTHER", "souther"), ("ABADEDE", "abadede"), ("BIG BEN", "bigben"), ("TWIN SISTER", "twin"), ("MR X", "mrx"))
ITEMS = (("APPLE", 0x4B), ("ROAST BEEF", 0x47), ("KNIFE", 0x08), ("BOTTLE", 0x09), ("BAT", 0x0A), ("PIPE", 0x0B), ("PEPPER", 0x0C),
         ("MONEY BAG", 0x3F), ("GOLD", 0x40), ("EXTRA LIFE", 0x4C))
LISTS = dict(item=ITEMS, enemy=ENEMIES, boss=BOSSES)


def nemesis(r, p):
    """Unpack one of the ROM's packed tile sets: (tiles, 8, 8) of colour numbers."""
    head = r[p] << 8 | r[p + 1]; p += 2; xor, n = head >> 15, head & 0x7FFF
    codes, pal = {}, 0
    b = r[p]; p += 1
    while b != 0xFF:
        if b & 0x80: pal = b & 15; b = r[p]; p += 1
        size, run = b & 15, (b >> 4 & 7) + 1; codes[size, r[p]] = pal, run; p += 1; b = r[p]; p += 1
    out, need = bytearray(), n * 64; bits = have = 0
    code = size = 0
    while len(out) < need:
        if have < 1: bits, have, p = r[p], 8, p + 1
        have -= 1; code = code << 1 | bits >> have & 1; size += 1
        if size == 6 and code == 0x3F:
            v = 0
            for _ in range(7):
                if have < 1: bits, have, p = r[p], 8, p + 1
                have -= 1; v = v << 1 | bits >> have & 1
            out += bytes([v & 15]) * ((v >> 4) + 1); code = size = 0
        elif (size, code) in codes: c, k = codes[size, code]; out += bytes([c]) * k; code = size = 0
        elif size > 8: raise ValueError("bad picture data")
    a = np.frombuffer(bytes(out[:need]), np.uint8).reshape(-1, 8, 8).copy()
    if xor: a = np.bitwise_xor.accumulate(a.reshape(-1, 8), 0).reshape(-1, 8, 8)
    return a


def colours(rom, how):
    """Sixteen colours, red green blue."""
    if isinstance(how, tuple): v = (SKIN + how + (0,) * 16)[:16]
    else:
        v = [0] * 32
        while True:                                          # the ROM's own colour lists: place and colour in one word
            w = rom[how] << 8 | rom[how + 1]; how += 2
            v[w & 0x10 | w >> 12] = (w >> 1 & 7) | (w >> 5 & 7) << 3 | (w >> 9 & 7) << 6
            if w & 1: break
        v = v[:16] if any(v[:16]) else v[16:]
    return np.array([[(c >> s & 7) * 36 for s in (0, 3, 6)] for c in v], np.uint8)


class Wardrobe:
    """Pictures and colours for guests, unpacked when first needed."""
    def __init__(self, rom):
        self.rom, self.made = rom, {}
        self.pal = np.concatenate([colours(rom, w[2]) for w in WHO.values()]); self.row = {n: 64 + 16 * k for k, n in enumerate(WHO)}
    def tiles(self, who):
        if who not in self.made:
            t = np.zeros((2048, 8, 8), np.uint8)
            for at, to in WHO[who][1]: a = nemesis(self.rom, at); t[to >> 5:(to >> 5) + len(a)] = a
            self.made[who] = t
        return self.made[who]
