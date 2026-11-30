

import sys
import math
import random
import time
import pandas as pd
import pygame

sys.setrecursionlimit(20000)   

WIDTH, HEIGHT = 1000, 700
N_PARTICLES   = 1000
RADIUS        = 3
MAX_SPEED     = 2.0
CSV_FILE      = "top_50000_coordinates.csv"

class Node:
    def __init__(self, x, y, pid):
        self.x = x
        self.y = y
        self.ids = [pid]            # particles sitting at exactly this point
        self.child = [None] * 5     # child[0] is never used


def compare(A, x, y):
    """Which quadrant of A does (x, y) fall in?  (paper's convention)"""
    if A.x == x and A.y == y:
        return 0
    if x >= A.x and y >= A.y:       
        return 1
    elif x < A.x and y > A.y:      
        return 2
    elif x <= A.x and y <= A.y:     
        return 3
    else:                           
        return 4


def insert(root, x, y, pid):
    if root is None:
        return Node(x, y, pid)

    current = root
    direction = compare(current, x, y)
    while direction != 0 and current.child[direction] is not None:
        current = current.child[direction]
        direction = compare(current, x, y)

    if direction == 0:             
        current.ids.append(pid)
        return root

    current.child[direction] = Node(x, y, pid)
    return root

def in_region(x, y, ql, qr, qb, qt):
    return (ql <= x <= qr) and (qb <= y <= qt)


def rectangle_overlaps_region(l, r, b, t, ql, qr, qb, qt):
    return (l <= qr) and (r >= ql) and (b <= qt) and (t >= qb)


def region_search(p, l, r, b, t, ql, qr, qb, qt, found=None):
    if found is None:
        found = []
    if p is None:
        return found

    xc, yc = p.x, p.y
    if in_region(xc, yc, ql, qr, qb, qt):
        found.extend(p.ids)

    #  ne
    if p.child[1] is not None and rectangle_overlaps_region(xc, r, yc, t, ql, qr, qb, qt):
        region_search(p.child[1], xc, r, yc, t, ql, qr, qb, qt, found)
    # nw
    if p.child[2] is not None and rectangle_overlaps_region(l, xc, yc, t, ql, qr, qb, qt):
        region_search(p.child[2], l, xc, yc, t, ql, qr, qb, qt, found)
    # sw
    if p.child[3] is not None and rectangle_overlaps_region(l, xc, b, yc, ql, qr, qb, qt):
        region_search(p.child[3], l, xc, b, yc, ql, qr, qb, qt, found)
    # se
    if p.child[4] is not None and rectangle_overlaps_region(xc, r, b, yc, ql, qr, qb, qt):
        region_search(p.child[4], xc, r, b, yc, ql, qr, qb, qt, found)

    return found

#simulation
def load_particles(n):
    df = pd.read_csv(CSV_FILE).sample(n, random_state=1)
    xs, ys = df["x"].values, df["y"].values
    pad = 20
    x_min, x_max, y_min, y_max = xs.min(), xs.max(), ys.min(), ys.max()

    px, py, vx, vy = [], [], [], []
    for x, y in zip(xs, ys):
        px.append(pad + (x - x_min) / (x_max - x_min) * (WIDTH - 2 * pad))
        py.append(pad + (1 - (y - y_min) / (y_max - y_min)) * (HEIGHT - 2 * pad))
        ang = random.uniform(0, 2 * math.pi)
        sp = random.uniform(0.5, MAX_SPEED)
        vx.append(math.cos(ang) * sp)
        vy.append(math.sin(ang) * sp)
    return px, py, vx, vy


def resolve(i, j, px, py, vx, vy):
    dx, dy = px[j] - px[i], py[j] - py[i]
    dist2 = dx * dx + dy * dy
    min_d = 2 * RADIUS
    if dist2 >= min_d * min_d:
        return False
    dist = math.sqrt(dist2)
    if dist == 0:                       
        dx, dy, dist = 1.0, 0.0, 1.0
    nx, ny = dx / dist, dy / dist

    overlap = (min_d - dist) / 2        
    px[i] -= nx * overlap; py[i] -= ny * overlap
    px[j] += nx * overlap; py[j] += ny * overlap

    dvn = (vx[i] - vx[j]) * nx + (vy[i] - vy[j]) * ny   
    if dvn > 0:
        vx[i] -= dvn * nx; vy[i] -= dvn * ny
        vx[j] += dvn * nx; vy[j] += dvn * ny
    return True


def move(px, py, vx, vy):
    for i in range(len(px)):
        px[i] += vx[i]; py[i] += vy[i]
        if px[i] < RADIUS:           px[i] = RADIUS;          vx[i] = abs(vx[i])
        if px[i] > WIDTH - RADIUS:   px[i] = WIDTH - RADIUS;  vx[i] = -abs(vx[i])
        if py[i] < RADIUS:           py[i] = RADIUS;          vy[i] = abs(vy[i])
        if py[i] > HEIGHT - RADIUS:  py[i] = HEIGHT - RADIUS; vy[i] = -abs(vy[i])

def brute_force(px, py, vx, vy):
    n = len(px)
    checks = hits = 0
    for i in range(n):
        for j in range(i + 1, n):
            checks += 1
            if resolve(i, j, px, py, vx, vy):
                hits += 1
    return checks, hits


def quadtree_method(px, py, vx, vy):
    n = len(px)
    root = None
    for i in range(n):
        root = insert(root, px[i], py[i], i)
    checks = hits = 0
    reach = 2 * RADIUS
    for i in range(n):
        near = region_search(root, 0, WIDTH, 0, HEIGHT,
                             px[i] - reach, px[i] + reach,
                             py[i] - reach, py[i] + reach)
        for j in near:
            if j > i:                    
                checks += 1
                if resolve(i, j, px, py, vx, vy):
                    hits += 1
    return checks, hits

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Quad Tree vs Brute Force Collisions")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 18)

    px, py, vx, vy = load_particles(N_PARTICLES)
    use_quadtree = True
    checks = hits = 0
    calc_ms = 0.0

    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_SPACE:
                    use_quadtree = not use_quadtree
                elif e.key == pygame.K_ESCAPE:
                    running = False

        move(px, py, vx, vy)

        t0 = time.perf_counter()
        if use_quadtree:
            checks, hits = quadtree_method(px, py, vx, vy)
        else:
            checks, hits = brute_force(px, py, vx, vy)
        calc_ms = (time.perf_counter() - t0) * 1000

        screen.fill((15, 15, 25))
        for i in range(N_PARTICLES):
            pygame.draw.circle(screen, (80, 200, 255) if use_quadtree else (255, 140, 80),
                               (int(px[i]), int(py[i])), RADIUS)

        full = N_PARTICLES * (N_PARTICLES - 1) // 2
        lines = [
            f"Mode: {'QUAD TREE' if use_quadtree else 'BRUTE FORCE'}   (SPACE to switch)",
            f"FPS: {clock.get_fps():.1f}",
            f"Collision time per frame: {calc_ms:.1f} ms",
            f"Pair checks: {checks:,} of {full:,}  ({100 * (1 - checks / full):.1f}% skipped)",
            f"Collisions this frame: {hits}",
        ]
        for k, text in enumerate(lines):
            screen.blit(font.render(text, True, (255, 255, 255)), (10, 10 + 22 * k))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
