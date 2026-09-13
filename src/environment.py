import pygame
import random
import time
import sys
import os

class PlayerDinoEnv:
    def __init__(self, master_env):
        self.dino_y = 304
        self.dino_x = 40
        self.jumping = False
        self.master_env = master_env
        self.state = "run"
        self.running_hitbox = master_env.running_hitbox.copy()
        self.ducking_hitbox = master_env.ducking_hitbox.copy()
        self.hitbox = self.running_hitbox.copy()
        self.hitbox_y = self.dino_y
        self.done = False
        self.handled_death = False
        self.fly_vel = -master_env.launch_speed
        self.master_env = master_env

    def step(self, action):
        if not self.jumping:
            if action == 1:
                self.state = "duck"
                self.hitbox = self.ducking_hitbox.copy()
                self.hitbox_y = self.dino_y + 18
            elif action == 2 :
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
            self.fly_vel += self.master_env.gravity
            if self.dino_y > 304:
                self.dino_y = 304
                self.jumping = False
                self.fly_vel = -self.master_env.launch_speed
                self.state = "run"
        
        self.hitbox.y = self.hitbox_y
        self.hitbox.x = self.dino_x

        for obj in self.master_env.objects[:]:
                if self.hitbox.colliderect(obj["rect"]):
                    self.done = True
                    break

    def reset(self):
        self.jumping = False
        self.fly_vel = -self.launch_speed
        self.dino_x = 40
        self.dino_y = 304
        self.hitbox_y = self.dino_y
        self.done = False
    
    def render(self, screen):
        if self.state == "jump":
            screen.blit(self.master_env.dino_jump, (self.dino_x, self.dino_y))
        else:
            if self.master_env.frames % 14 < 8:
                if self.state == "run":
                    screen.blit(self.master_env.dino_leftrun, (self.dino_x, self.dino_y))
                else:
                    screen.blit(self.master_env.dino_leftduck, (self.dino_x, self.dino_y))
            else:
                if self.state == "run":
                    screen.blit(self.master_env.dino_rightrun, (self.dino_x, self.dino_y))
                else:
                    screen.blit(self.master_env.dino_rightduck, (self.dino_x, self.dino_y))

class MasterDinoEnv:
    def __init__(self, amount_players):
        self.window_width = 650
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
        self.big_font = pygame.font.Font(self.resource_path("../assets/PressStart2P-Regular.ttf"), 20)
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
        self.text = 0
        self.score = 0
        self.highscore = 0
        self.frames = 0
        self.max_game_speed = 8
        self.player_envs = []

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

    def get_state(self):
        chosen_item = 0
        closest_item_x = 1
        closest_item_top = 1
        for thing in self.objects:
            if thing["rect"].x > self.window_width / 2:
                chosen_item = thing
                break
        if chosen_item:
            closest_item_x = chosen_item["rect"].x
            closest_item_top = chosen_item["rect"].y
            closest_item_bottom = chosen_item["rect"].bottom
        return [closest_item_x / self.window_width, closest_item_top / self.window_height, self.game_speed / self.max_game_speed]
    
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
            obj["rect"].x -= self.game_speed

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
        self.text = self.font.render(f"HI {self.highscore:0>{5}} {self.score:0>{5}}", True, (82, 82, 82))
        screen.blit(self.text, (self.window_width / 2 - self.text.get_width() / 2, 5))