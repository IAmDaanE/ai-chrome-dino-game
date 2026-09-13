import pygame
import random
from environment import DinoGameEnv

pygame.init()
screen = pygame.display.set_mode((650, 400))
clock = pygame.time.Clock()
pygame.display.set_caption("Chrome Dino Game")

running = True
game = DinoGameEnv()
action = 0

while running:
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    if keys[pygame.K_DOWN]:
        action = 1
    elif keys[pygame.K_UP]:
        action = 2
    else:
        action = 0
    
    screen.fill((255,255,255))
    game.step(screen, action)
    game.render(screen)

    if game.state == "jump":
        screen.blit(game.dino_jump, (game.dino_x, game.dino_y))
    else:
        if game.frames % 14 < 8:
            if game.state == "run":
                screen.blit(game.dino_leftrun, (game.dino_x, game.dino_y))
            else:
                screen.blit(game.dino_leftduck, (game.dino_x, game.dino_y))
        else:
            if game.state == "run":
                screen.blit(game.dino_rightrun, (game.dino_x, game.dino_y))
            else:
                screen.blit(game.dino_rightduck, (game.dino_x, game.dino_y))

    screen.blit(game.text, (463, 7))
    
    pygame.display.update()
    clock.tick(60)