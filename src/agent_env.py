class AgentEnv:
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
        self.fitness_score = 0

    def step(self, action):
        if not self.jumping:
            if action == 1:
                self.state = "duck"
                self.hitbox = self.ducking_hitbox.copy()
                self.hitbox_y = self.dino_y + 18
            elif action == 2:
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
                self.fitness_score += self.master_env.score
                break
                
        self.fitness_score += 0.1

        closest_obst_x = 0
        for obj in self.master_env.objects:
            if not obj["rect"].x < self.dino_x:
                closest_obst_x = obj["rect"].x
                break
        if action == "jump":
            if self.master_env.objects["type"] == "big_cactus" or self.master_env.objects["type"] == "small_cactus":
                if closest_obst_x - self.dino_x < self.master_env.big_cactus_images[-1].get_width() * 1.5:
                    self.fitness_score += 10
                else:
                    self.fitness_score -= 10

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

    def get_state(self):
        chosen_item = 0
        closest_item_x = 1
        closest_item_top = 1
        for thing in self.master_env.objects:
            if thing["x"] >= self.dino_x:
                chosen_item = thing
                break
        if chosen_item:
            closest_item_x = chosen_item["x"]
            closest_item_top = chosen_item["rect"].y
        state = [closest_item_x / self.master_env.window_width, closest_item_top / self.master_env.window_height, self.master_env.game_speed / self.master_env.max_game_speed]
        return state