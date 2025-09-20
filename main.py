import numpy as np
import pygame as pg
import sys
from objects import Cube
from camera import Camera

pg.init()

WIDTH, HEIGHT = 800, 600
SCREEN_CENTRE_X = WIDTH / 2
SCREEN_CENTRE_Y = HEIGHT / 2
SCREEN = pg.display.set_mode((WIDTH, HEIGHT))


camera = Camera(np.array([1.0, 0.0, -3.0]), 300, 0.02)
light_source = np.array([0.0, 0.0, -3.0])
cube_vertexes = np.array(
    [
        [2, 2, 2],
        [4, 2, 2],
        [2, 4, 2],
        [4, 4, 2],
        [2, 2, 4],
        [4, 2, 4],
        [2, 4, 4],
        [4, 4, 4],
    ]
)
cube1 = Cube(cube_vertexes)

running = True
show_edges = False
show_vertexes = False

while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

        if event.type == pg.KEYDOWN:
            if event.key == pg.K_e:
                show_edges = not show_edges
            if event.key == pg.K_v:
                show_vertexes = not show_vertexes

    keys = pg.key.get_pressed()
    # handle camera movement
    if keys[pg.K_w]:  # increase z value
        camera.pos[2] += camera.speed
    if keys[pg.K_a]:  # decrease x value
        camera.pos[0] -= camera.speed
    if keys[pg.K_s]:  # decrease z value
        camera.pos[2] -= camera.speed
    if keys[pg.K_d]:  # increase x value
        camera.pos[0] += camera.speed
    if keys[pg.K_LSHIFT]:  # decrease y value
        camera.pos[1] -= camera.speed
    if keys[pg.K_SPACE]:  # increase y value
        camera.pos[1] += camera.speed

    SCREEN.fill((0, 0, 0))

    cube1.render(
        SCREEN,
        camera,
        SCREEN_CENTRE_X,
        SCREEN_CENTRE_Y,
        light_source,
        show_edges,
        show_vertexes,
    )

    pg.display.update()

pg.quit()
sys.exit()
