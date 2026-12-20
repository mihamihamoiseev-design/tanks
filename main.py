import pygame, random, sys

pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
W, H = screen.get_size()
clock = pygame.time.Clock()
font = pygame.font.Font(None, max(32, W // 18))
big_font = pygame.font.Font(None, max(48, W // 11))

GRID = 13
TILE = min(W - 20, H - int(H * 0.34)) // GRID
OX, OY = (W - TILE * GRID) // 2, 15

LEVELS = (
    ("0000000000000","0101010101010","0101012101010","0101000001010","0000010100000","2011000001102","0000012100000","0101010101010","0101000001010","0100011100010","0000013100000","0101011101010","0000000000000"),
    ("0002000002000","0112011102110","0100010100010","0001110111000","2201444441022","0000422240000","0110444440110","0100010100010","0101110111010","0000011100000","0201013101020","0101011101010","0000000000000"),
    ("0000000000000","0220111110220","0200144410020","0001142411000","0111442441110","0100000000010","2201120211022","0001000001000","0111011101110","0100013100010","0101011101010","0001000001000","0000000000000"),
    ("0000200020000","0110201020110","0120001000210","0022112112200","4400144410044","4220042400224","4400144410044","0022110112200","0120000000210","0110011100110","0000013100000","0201011101020","0000000000000"),
)

bs = min(W // 4, int(H * 0.11))
B_LT = pygame.Rect(12, H - int(bs * 1.55) - 12, bs, bs)
B_RT = pygame.Rect(36 + bs * 2, H - int(bs * 1.55) - 12, bs, bs)
B_UP = pygame.Rect(24 + bs, H - bs * 2 - 24, bs, bs)
B_DN = pygame.Rect(24 + bs, H - bs - 12, bs, bs)
fs = int(bs * 1.35)
B_FR = pygame.Rect(W - fs - 24, H - fs - int(bs * 0.35) - 12, fs, fs)
B_MN = pygame.Rect(W - int(bs * 1.1) - 12, 10, int(bs * 1.1), int(bs * 0.6))
B_RS = pygame.Rect(W // 2 - 140, H // 2 - 60, 280, 65)
B_QT = pygame.Rect(W // 2 - 140, H // 2 + 25, 280, 65)

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
fingers = {}

def load_lvl(idx, hp=3, sc=0):
    walls, bushes = {}, set()
    for r, row in enumerate(LEVELS[idx % len(LEVELS)]):
        for c, ch in enumerate(row):
            v = int(ch)
            if v == 4: bushes.add((c, r))
            elif v > 0: walls[(c, r)] = v
    pl = {'x': 4.0, 'y': 12.0, 'dir': 'U', 'cd': 0, 'hp': hp}
    rem = 8 + idx * 4
    ens = []
    for sx in (0.0, 6.0, 12.0):
        ens.append({'x': sx, 'y': 0.0, 'dir': 'D', 'cd': 45, 't': 30, 'hp': 2 if (idx >= 1 and sx == 6.0) or idx >= 3 else 1})
        rem -= 1
    return walls, bushes, pl, ens, rem, [], sc, False, False

lvl = 0
walls, bushes, pl, ens, rem, buls, sc, over, win = load_lvl(lvl)
paused = False

def can_move(nx, ny, ign=None):
    if nx < 0 or ny < 0 or nx > GRID - 1 or ny > GRID - 1: return False
    m = 0.12
    for cx, cy in ((nx + m, ny + m), (nx + 1 - m, ny + m), (nx + m, ny + 1 - m), (nx + 1 - m, ny + 1 - m)):
        if (int(cx), int(cy)) in walls: return False
    for t in ([pl] + ens if pl['hp'] > 0 else ens):
        if t is not ign and abs(t['x'] - nx) < 0.85 and abs(t['y'] - ny) < 0.85: return False
    return True

def fire(t, isp):
    dx, dy = DIRS[t['dir']]
    spd = 0.25 if isp else 0.20
    buls.append({'x': t['x'] + 0.5 + dx * 0.55, 'y': t['y'] + 0.5 + dy * 0.55, 'dx': dx * spd, 'dy': dy * spd, 'p': isp})

def draw_tank(t, c1, c2):
    tx, ty = int(OX + t['x'] * TILE), int(OY + t['y'] * TILE)
    p = max(2, TILE // 10)
    pygame.draw.rect(screen, c1, (tx + p, ty + p, TILE - p * 2, TILE - p * 2))
    cx, cy = tx + TILE // 2, ty + TILE // 2
    dx, dy = DIRS[t['dir']]
    pygame.draw.line(screen, c2, (cx, cy), (cx + dx * (TILE // 2), cy + dy * (TILE // 2)), max(4, TILE // 7))
    pygame.draw.circle(screen, c2, (cx, cy), TILE // 5)

def tap(pos):
    global paused, lvl, walls, bushes, pl, ens, rem, buls, sc, over, win
    if paused:
        if B_RS.collidepoint(pos): paused = False
        elif B_QT.collidepoint(pos): pygame.quit(); sys.exit()
    elif over or win:
        if B_QT.collidepoint(pos): pygame.quit(); sys.exit()
        else: lvl = 0; walls, bushes, pl, ens, rem, buls, sc, over, win = load_lvl(0)
    else:
        if B_MN.collidepoint(pos): paused = True
        elif B_FR.collidepoint(pos) and pl['cd'] == 0 and pl['hp'] > 0: fire(pl, True); pl['cd'] = 16

while True:
    clock.tick(60)
    for e in pygame.event.get():
        if e.type == pygame.QUIT: pygame.quit(); sys.exit()
        elif e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_AC_BACK): paused = not paused
        elif e.type == pygame.FINGERDOWN: pos = (int(e.x * W), int(e.y * H)); fingers[e.finger_id] = pos; tap(pos)
        elif e.type == pygame.FINGERMOTION: fingers[e.finger_id] = (int(e.x * W), int(e.y * H))
        elif e.type == pygame.FINGERUP: fingers.pop(e.finger_id, None)
        elif e.type == pygame.MOUSEBUTTONDOWN: tap(e.pos)

    if not paused and not over and not win:
        if pl['cd'] > 0: pl['cd'] -= 1
        pts = list(fingers.values()) + ([pygame.mouse.get_pos()] if pygame.mouse.get_pressed()[0] else [])
        md, wf = None, False
        for pt in pts:
            if B_UP.collidepoint(pt): md = 'U'
            elif B_DN.collidepoint(pt): md = 'D'
            elif B_LT.collidepoint(pt): md = 'L'
            elif B_RT.collidepoint(pt): md = 'R'
            if B_FR.collidepoint(pt): wf = True
        if wf and pl['cd'] == 0 and pl['hp'] > 0: fire(pl, True); pl['cd'] = 16
        if md:
            pl['dir'] = md
            dx, dy = DIRS[md]
            if can_move(pl['x'] + dx * 0.085, pl['y'] + dy * 0.085, pl): pl['x'] += dx * 0.085; pl['y'] += dy * 0.085

        for en in ens:
            if en['cd'] > 0: en['cd'] -= 1
            else: fire(en, False); en['cd'] = random.randint(40, 85)
            en['t'] -= 1
            dx, dy = DIRS[en['dir']]
            spd = 0.05 + lvl * 0.005
            if en['t'] > 0 and can_move(en['x'] + dx * spd, en['y'] + dy * spd, en): en['x'] += dx * spd; en['y'] += dy * spd
            else: en['dir'] = random.choice(('U', 'D', 'L', 'R')); en['t'] = random.randint(25, 65)

        nb = []
        for b in buls:
            b['x'] += b['dx']; b['y'] += b['dy']
            bx, by = int(b['x']), int(b['y'])
            if b['x'] < 0 or b['y'] < 0 or b['x'] >= GRID or b['y'] >= GRID: continue
            if (bx, by) in walls:
                if walls[(bx, by)] == 1: del walls[(bx, by)]
                elif walls[(bx, by)] == 3: del walls[(bx, by)]; over = True
                continue
            hit = False
            if b['p']:
                for en in ens:
                    if en['x'] <= b['x'] <= en['x'] + 1 and en['y'] <= b['y'] <= en['y'] + 1:
                        en['hp'] -= 1
                        if en['hp'] <= 0: ens.remove(en); sc += 100
                        hit = True; break
            elif pl['x'] <= b['x'] <= pl['x'] + 1 and pl['y'] <= b['y'] <= pl['y'] + 1:
                pl['hp'] -= 1; hit = True
                if pl['hp'] <= 0: over = True
            if not hit: nb.append(b)
        buls = nb

        if len(ens) < 3 and rem > 0:
            sx = random.choice((0.0, 6.0, 12.0))
            if can_move(sx, 0.0):
                ens.append({'x': sx, 'y': 0.0, 'dir': 'D', 'cd': 45, 't': 35, 'hp': 2 if (lvl >= 1 and random.random() < 0.4) or lvl >= 3 else 1})
                rem -= 1
        elif len(ens) == 0 and rem == 0:
            lvl += 1
            if lvl < len(LEVELS): walls, bushes, pl, ens, rem, buls, sc, over, win = load_lvl(lvl, min(5, pl['hp'] + 1), sc)
            else: win = True

    screen.fill((20, 22, 28))
    pygame.draw.rect(screen, (0, 0, 0), (OX, OY, TILE * GRID, TILE * GRID))
    pygame.draw.rect(screen, (110, 110, 120), (OX - 2, OY - 2, TILE * GRID + 4, TILE * GRID + 4), 2)

    for (cx, cy), wt in walls.items():
        rx, ry = OX + cx * TILE, OY + cy * TILE
        if wt == 1: pygame.draw.rect(screen, (185, 75, 40), (rx + 1, ry + 1, TILE - 2, TILE - 2))
        elif wt == 2: pygame.draw.rect(screen, (175, 180, 190), (rx + 1, ry + 1, TILE - 2, TILE - 2))
        elif wt == 3: pygame.draw.rect(screen, (235, 195, 30), (rx + 3, ry + 3, TILE - 6, TILE - 6))

    if pl['hp'] > 0: draw_tank(pl, (230, 190, 40), (255, 240, 120))
    for en in ens: draw_tank(en, (180, 60, 210) if en['hp'] > 1 else (185, 195, 205), (255, 70, 70))
    for b in buls: pygame.draw.circle(screen, (255, 255, 255), (int(OX + b['x'] * TILE), int(OY + b['y'] * TILE)), max(4, TILE // 9))
    for (cx, cy) in bushes: pygame.draw.rect(screen, (35, 135, 45), (OX + cx * TILE + 2, OY + cy * TILE + 2, TILE - 4, TILE - 4))

    screen.blit(font.render(f"УР:{lvl + 1}/{len(LEVELS)} HP:{pl['hp']} ВРАГИ:{rem + len(ens)} ОЧКИ:{sc}", True, (255, 255, 255)), (OX, OY + TILE * GRID + 8))

    for rect, lbl, bg in ((B_UP, "▲", (50, 55, 65)), (B_DN, "▼", (50, 55, 65)), (B_LT, "◄", (50, 55, 65)), (B_RT, "►", (50, 55, 65)), (B_FR, "ОГОНЬ", (160, 40, 40)), (B_MN, "МЕНЮ", (60, 60, 75))):
        pygame.draw.rect(screen, bg, rect, border_radius=12)
        pygame.draw.rect(screen, (210, 210, 220), rect, 3, border_radius=12)
        t = font.render(lbl, True, (255, 255, 255))
        screen.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))

    if paused or over or win:
        ov = pygame.Surface((W, H), pygame.SRCALPHA); ov.fill((0, 0, 0, 190)); screen.blit(ov, (0, 0))
        title = big_font.render("ПАУЗА" if paused else ("ПОБЕДА!" if win else "ИГРА ОКОНЧЕНА"), True, (255, 255, 255))
        screen.blit(title, (W // 2 - title.get_width() // 2, H // 2 - 140))
        if paused:
            pygame.draw.rect(screen, (40, 140, 60), B_RS, border_radius=12)
            t1 = font.render("ПРОДОЛЖИТЬ", True, (255, 255, 255))
            screen.blit(t1, (B_RS.centerx - t1.get_width() // 2, B_RS.centery - t1.get_height() // 2))
        pygame.draw.rect(screen, (180, 45, 45), B_QT, border_radius=12)
        t2 = font.render("ВЫЙТИ ИЗ ИГРЫ", True, (255, 255, 255))
        screen.blit(t2, (B_QT.centerx - t2.get_width() // 2, B_QT.centery - t2.get_height() // 2))

    pygame.display.flip()
