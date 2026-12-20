import pygame
import os
import sys
import random
import time

class MasterEnv:
    def __init__(self):
        self.window_width = 700
        self.window_height = 400
        self.base_speed = 5
        self.game_speed = self.base_speed
        self.speed_increase_rate = 0.0005
        self.distance = 0
        self.small_cactus_images = [pygame.transform.scale_by(pygame.image.load(self.resource_path(f"../assets/cactus{i}.png")).convert_alpha(), 0.5) for i in range(1, 5)]
        self.big_cactus_images = [pygame.transform.scale_by(pygame.image.load(self.resource_path(f"../assets/cactus{i}.png")).convert_alpha(), 0.5) for i in range(5, 11)]
        self.dino_leftrun =  pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/dino_left_run.png")), 0.5)
        self.dino_rightrun = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/dino_right_run.png")), 0.5)
        self.dino_leftduck = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/dino_left_duck.png")), 0.5)
        self.dino_rightduck = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/dino_right_duck.png")), 0.5)
        self.dino_jump = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/dino_jump.png")), 0.5)
        self.cloud_img = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/cloud.png")), 1)
        self.bird_image_up = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/bird_up.png")).convert_alpha(), 0.25)
        self.bird_image_down = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/bird_down.png")).convert_alpha(), 0.25)
        self.running_hitbox = pygame.Rect(0,0,40,42)
        self.ducking_hitbox = pygame.Rect(0,0,55,24)
        self.floor1 = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/floor.png")).convert_alpha(), 1.5)
        self.floor2 = pygame.transform.scale_by(pygame.image.load(self.resource_path("../assets/floor.png")).convert_alpha(), 1.5)
        self.font = pygame.font.Font(self.resource_path("../assets/PressStart2P-Regular.ttf"), 13)
        self.big_font = pygame.font.Font(self.resource_path("../assets/PressStart2P-Regular.ttf"), 16)
        self.floor_width = self.floor1.get_width()
        self.floor_y = 340
        self.floor_1x = 0
        self.floor_2x = self.floor_width
        self.objects = []
        self.clouds = []
        self.next_spawn_distance = 0
        self.min_spawn_gap = 250
        self.max_spawn_gap = 450
        self.launch_speed = 13
        self.gravity = 0.75
        self.rand_num = 0
        self.keys = pygame.key.get_pressed()
        self.score = 0
        self.highscore = 0
        self.frames = 0
        self.max_game_speed = 8
        self.agent_envs = []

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
        self.objects = []
        self.distance = 0
        self.next_spawn_distance = 0
        self.frames = 0
    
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
            self.objects.append({"image": image, "rect": rect, "x": self.window_width, "image_y": y, "rect_y": y + y_offset, "type": object_type})
            self.last_spawn = time.time() * 1000

    def step(self):

        self.game_speed += self.speed_increase_rate
        self.game_speed = min(self.game_speed, self.max_game_speed)

        self.distance += self.game_speed
        self.score = int(self.distance // 30)

        self.floor_1x -= self.game_speed
        self.floor_2x -= self.game_speed

        if self.floor_1x <= -self.floor_width:
            self.floor_1x = self.floor_2x + self.floor_width
        if self.floor_2x <= -self.floor_width:
            self.floor_2x = self.floor_1x + self.floor_width
        
        for obj in self.objects[:]:
            obj["x"] -= self.game_speed
            obj["rect"].x = int(obj["x"])

            obj["rect"].y = obj["rect_y"]

            if obj["rect"].right < 0:
                self.objects.remove(obj)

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

    def render(self, screen):
        screen.blit(self.floor1, (self.floor_1x, self.floor_y))
        screen.blit(self.floor2, (self.floor_2x, self.floor_y))

        for cloud in self.clouds:
            cloud["rect"].x -= cloud["speed"]
            screen.blit(self.cloud_img, cloud["rect"])
            if cloud["rect"].right < 0:
                self.clouds.remove(cloud)

        for obj in self.objects[:]:
            if obj["type"] == "small_cactus" or obj["type"] == "big_cactus":
                screen.blit(obj["image"], (obj["rect"].x, obj["image_y"]))
            else:
                if self.frames % 20 < 11:
                    screen.blit(self.bird_image_up, (obj["rect"].x, obj["image_y"]))
                else:
                    screen.blit(self.bird_image_down, (obj["rect"].x, obj["image_y"]))
            #pygame.draw.rect(screen, (255, 0, 0), obj["rect"], 1)
         
         #pygame.draw.rect(screen, (255, 0, 0), game.hitbox, 1)

    def render_score_text(self, screen):
        score_text = self.font.render(f"HI {self.highscore:0>{5}} {self.score:0>{5}}", True, (82, 82, 82))
        screen.blit(score_text, (self.window_width / 2 - score_text.get_width() / 2, 5))
    
    def render_neat_text(self, screen, generation, alive):
        generation_text = self.big_font.render(f"Generation: {generation}", True, (0, 0, 0))
        screen.blit(generation_text, (self.window_width / 2 - generation_text.get_width() / 2, 120))
        alive_text = self.big_font.render(f"Alive: {alive}", True, (0, 0, 0))
        screen.blit(alive_text, (self.window_width / 2 - alive_text.get_width() / 2, 120 + generation_text.get_height() + 10))