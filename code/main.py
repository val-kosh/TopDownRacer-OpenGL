import os
import random
import pygame
from pygame.locals import *
from game import Game


def create_placeholders():
    """Создаёт PNG и txt-треки, если пользователь не положил свои."""
    os.makedirs("sprites", exist_ok=True)
    os.makedirs("tracks", exist_ok=True)

    if not os.path.exists("sprites/track.png"):
        s = pygame.Surface((64, 64))
        s.fill((70, 70, 80))                              # асфальт
        pygame.draw.rect(s, (120, 120, 130), (0, 0, 64, 64), 3)  # бортик
        pygame.image.save(s, "sprites/track.png")

    if not os.path.exists("sprites/ground.png"):
        s = pygame.Surface((64, 64))
        s.fill((40, 100, 40))
        random.seed(42)
        for _ in range(30):
            s.set_at((random.randint(0, 63), random.randint(0, 63)),
                     (60, 120, 60))
        pygame.image.save(s, "sprites/ground.png")

    if not os.path.exists("sprites/car.png"):
        s = pygame.Surface((64, 64), pygame.SRCALPHA)
        pygame.draw.rect(s, (200, 40, 40),  (8, 16, 48, 32), border_radius=6)   # кузов
        pygame.draw.rect(s, (80, 120, 180), (30, 20, 18, 24), border_radius=3)  # стёкла
        pygame.draw.rect(s, (255, 255, 180), (48, 20, 6, 8))                    # фары
        pygame.draw.rect(s, (255, 255, 180), (48, 36, 6, 8))
        pygame.image.save(s, "sprites/car.png")

    if not os.path.exists("tracks/track1.txt"):
        with open("tracks/track1.txt", "w") as f:
            f.write(
                "Oval\n"
                "...............\n"
                ".#S###########.\n"
                ".#...........#.\n"
                ".#...........#.\n"
                ".#...........#.\n"
                ".#...........#.\n"
                ".#...........#.\n"
                ".#############.\n"
                "...............\n"
            )

    if not os.path.exists("tracks/track2.txt"):
        with open("tracks/track2.txt", "w") as f:
            f.write(
                "S-Curve\n"
                "............\n"
                "..#S###.....\n"
                "..#...#.....\n"
                "..#...#####.\n"
                "..#.......#.\n"
                "..#####...#.\n"
                "......#...#.\n"
                "......#####.\n"
                "............\n"
            )


def main():
    pygame.init()
    W, H = 1024, 768
    pygame.display.set_mode((W, H), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Top-Down Racer")

    create_placeholders()
    game = Game(W, H)
    clock = pygame.time.Clock()

    running = True
    while running:
        dt = min(clock.tick(60) / 1000.0, 0.05)  # cap dt на лаг-спайк

        for event in pygame.event.get():
            if event.type == QUIT:
                running = False
            elif event.type == KEYDOWN and event.key == K_ESCAPE:
                running = False
            else:
                game.handle_event(event)

        game.update(dt)
        game.render()
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()