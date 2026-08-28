import pygame
import random
import time
import sys
import os

class DinoGame:
    def __init__(self):
        self.window_width = 650
        self.window_height = 400
        self.base_speed = 5
        self.game_speed = self.base_speed
        self.speed_increase_rate = 0.0005
        self.distance = 0
        self.small_cactus_images = [pygame.transform.scale_by(pygame.image.load(self.resource_path(f"assets/cactus{i}.png")).convert_alpha(), 0.5) for i in range(1, 5)]
        self.big_cactus_images = [pygame.transform.scale_by(pygame.image.load(self.resource_path(f"assets/cactus{i}.png")).convert_alpha(), 0.5) for i in range(5, 11)]
        self.dino_leftrun =  pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/dino_left_run.png")), 0.5)
        self.dino_rightrun = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/dino_right_run.png")), 0.5)
        self.dino_leftduck = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/dino_left_duck.png")), 0.5)
        self.dino_rightduck = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/dino_right_duck.png")), 0.5)
        self.dino_jump = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/dino_jump.png")), 0.5)
        self.cloud_img = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/cloud.png")), 1)
        self.bird_image_up = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/bird_up.png")).convert_alpha(), 0.25)
        self.bird_image_down = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/bird_down.png")).convert_alpha(), 0.25)
        self.running_hitbox = pygame.Rect(0,0,40,42)
        self.ducking_hitbox = pygame.Rect(0,0,55,24)
        self.floor1 = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/floor.png")).convert_alpha(), 1.5)
        self.floor2 = pygame.transform.scale_by(pygame.image.load(self.resource_path("assets/floor.png")).convert_alpha(), 1.5)
        self.font = pygame.font.Font(self.resource_path("assets/PressStart2P-Regular.ttf"), 13)
        self.floor_width = self.floor1.get_width()
        self.floor_y = 340
        self.floor_1x = 0
        self.floor_2x = self.floor_width
        self.jumping = False
        self.objects = []
        self.clouds = []
        self.next_spawn_distance = 0
        self.min_spawn_gap = 250
        self.max_spawn_gap = 450
        self.launch_speed = 13
        self.gravity = 0.75
        self.fly_vel = -self.launch_speed
        self.rand_num = 0
        self.dino_y = 304
        self.dino_x = 40
        self.keys = pygame.key.get_pressed()
        self.hitbox = self.running_hitbox.copy()
        self.state = "run"
        self.action = 0
        self.hitbox_y = self.dino_y
        self.done = False
        self.text = 0
        self.score = 0
        self.highscore = 3601
        self.frames = 0

    def resource_path(self, relative):
        try:
            base = sys._MEIPASS
        except Exception:
            base = os.path.abspath(".")
        return os.path.join(base, relative)
    
    def reset(self):
        self.game_speed = 5
        if self.score > self.highscore:
            self.highscore = self.score
        self.score = 0
        self.jumping = False
        self.objects = []
        self.fly_vel = -self.launch_speed
        self.dino_y = 304
        self.hitbox_y = self.dino_y
        self.distance = 0
        self.next_spawn_distance = 0
        self.done = False
        self.frames = 0

    def get_state(self):
        pass
    
    def spawn(self):
            rect = 0
            object_type = 0
            rand_num = random.randint(1,12)
            if rand_num < 5:
                image = random.choice(self.small_cactus_images)
                y = 300
                y_offset = 19
                rect = image.get_rect(bottomleft=(650, y))
                rect.height -= y_offset
                object_type = "small_cactus"
            elif rand_num < 11:
                image = image = random.choice(self.big_cactus_images)
                y = 300
                rect = image.get_rect(bottomleft=(650, y))
                y_offset = 0
                object_type = "big_cactus"
            else:
                image = self.bird_image_up
                y = random.randint(260,305)
                rect = image.get_rect(bottomleft=(650, y))
                y_offset = 0
                object_type = "bird"
            self.objects.append({"image": image, "rect": rect, "image_y": y, "rect_y": y + y_offset, "type": object_type})
            self.last_spawn = time.time() * 1000

    def step(self):

        self.game_speed += self.speed_increase_rate
        self.game_speed = min(self.game_speed, 8)

        self.distance += self.game_speed
        self.score = int(self.distance // 30)

        self.text = self.font.render(f"HI {self.highscore:0>{5}} {self.score:0>{5}}", True, (82, 82, 82))

        if not self.jumping:
            if self.action == 1:
                self.state = "duck"
                self.hitbox = self.ducking_hitbox.copy()
                self.hitbox_y = self.dino_y + 18
            elif self.action == 2 :
                self.jumping = True
                self.state = "jump"
                self.hitbox = self.running_hitbox.copy()
                self.hitbox_y = self.dino_y
            else:
                self.state = "run"
                self.hitbox = self.running_hitbox.copy()
                self.hitbox_y = self.dino_y
        
        if self.jumping:
            self.dino_y += self.fly_vel
            self.hitbox_y += self.fly_vel
            self.fly_vel += self.gravity
            if self.dino_y > 304:
                self.dino_y = 304
                self.jumping = False
                self.fly_vel = -self.launch_speed
                self.state = "run"
            
        
        self.hitbox.y = self.hitbox_y
        self.hitbox.x = self.dino_x

        self.floor_1x -= self.game_speed
        self.floor_2x -= self.game_speed

        if self.floor_1x <= -self.floor_width:
            self.floor_1x = self.floor_2x + self.floor_width
        if self.floor_2x <= -self.floor_width:
            self.floor_2x = self.floor_1x + self.floor_width
        
        screen.blit(self.floor1, (self.floor_1x, self.floor_y))
        screen.blit(self.floor2, (self.floor_2x, self.floor_y))

        for obj in game.objects[:]:
            obj["rect"].x -= self.game_speed

            obj["rect"].y = obj["rect_y"]

            #pygame.draw.rect(screen, (255, 0, 0), obj["rect"], 1)

            for cloud in self.clouds:
                cloud["rect"].x -= cloud["speed"]
                screen.blit(self.cloud_img, cloud["rect"])
                if cloud["rect"].right < 0:
                    self.clouds.remove(cloud)
            
            if obj["rect"].right < 0:
                self.objects.remove(obj)

            if obj["type"] == "small_cactus" or obj["type"] == "big_cactus":
                screen.blit(obj["image"], (obj["rect"].x, obj["image_y"]))
            else:
                if self.frames % 20 < 11:
                    screen.blit(self.bird_image_up, (obj["rect"].x, obj["image_y"]))
                else:
                    screen.blit(self.bird_image_down, (obj["rect"].x, obj["image_y"]))
        for obj in self.objects[:]:
            if self.hitbox.colliderect(obj["rect"]):
                self.done = True
                self.reset()
                break

        if self.distance >= self.next_spawn_distance:
            self.spawn()
            gap = random.randint(self.min_spawn_gap, self.max_spawn_gap)
            self.next_spawn_distance = self.distance + gap

        if random.randint(1,250) == 1:
            rect = self.cloud_img.get_rect(bottomleft=(650, random.randint(50,300)))
            self.clouds.append({"rect": rect, "speed": random.randint(1,3)})

        self.frames += 1

        if self.frames == 1400:
            self.frames = 0

pygame.init()
screen = pygame.display.set_mode((650, 400))
clock = pygame.time.Clock()
pygame.display.set_caption("dino game")

running = True
game = DinoGame()

while running:
    keys = pygame.key.get_pressed()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    if keys[pygame.K_DOWN]:
        game.action = 1
    elif keys[pygame.K_UP]:
        game.action = 2
    else:
        game.action = 0
    
    screen.fill((255,255,255))

    game.step()
    
    #pygame.draw.rect(screen, (255, 0, 0), game.hitbox, 1)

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