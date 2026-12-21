from master_env import MasterEnv
from agent_env import AgentEnv
from barebones_neat import NEAT, TrainingVisualization
import pygame
import argparse
from pathlib import Path
import sys

parser = argparse.ArgumentParser(
        description="Train a NEAT model."
    )

parser.add_index = parser.add_argument(
        "model_path", 
        type=str, 
        help="The relative path to the folder where the resulting trained model will be saved (e.g., ../models/v1)."
    )

args = parser.parse_args()
model_path = Path(args.model_path)

pygame.init()
screen = pygame.display.set_mode((700, 400 + 140), pygame.SCALED | pygame.RESIZABLE)
clock = pygame.time.Clock()
pygame.display.set_caption("NEAT Chrome Dino Game")

game_surface = pygame.Surface((700, 400))
vis = TrainingVisualization(700, 400, screen, ["obstacle x", "obstacle y", "game speed"], ["run", "duck", "jump"])

generation = 1
population_size = 300
alive = population_size

neat = NEAT(population_size=population_size, 
            input_size=3,
            output_size=3, 
            crossover_chance=60, 
            new_node_chance=2, 
            new_connection_chance=23, 
            change_weight_chance=50, 
            change_bias_chance=25, 
            mutation_power=0.5, 
            similarity_treshold=2.3, 
            excess_mult=1.0, 
            disjoint_mult=1.0, 
            weight_dif_mult=0.4, 
            use_softmax=True)
neat.compile_genomes()

master_env = MasterEnv()
for i, specie in enumerate(neat.species):
    master_env.agent_envs.append([])
    for q, genome in enumerate(specie):
        master_env.agent_envs[i].append([])
        master_env.agent_envs[i][q] = AgentEnv(master_env)

running = True

while running:

    try:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        game_surface.fill((255,255,255))

        for i, specie in enumerate(master_env.agent_envs):
            for q, env in enumerate(specie):
                if env.done:
                    if not env.handled_death:
                        alive -= 1
                        neat.species[i][q]["fitness_score"] = env.fitness_score
                        env.handled_death = True
                    else:
                        continue
                else:
                    outputs = neat.species[i][q]["compiled_genome_class"].forward(env.get_state())    
                    action = outputs.index(max(outputs))
                    env.step(action)
                    env.render(game_surface)
        
        master_env.step()
        master_env.render(game_surface)
        master_env.render_score_text(game_surface)
        master_env.render_neat_text(game_surface, generation, alive)
        
        if alive == 0:
            best_genome_class = neat.get_best_agent()["compiled_genome_class"]
            screen.fill((255, 255, 255))
            vis.full_draw_no_graph(best_genome_class, neat, network_hor_padding=80, left_names_offset=69, right_names_offset=8, vert_names_offset=8, max_line_thickness=11)
            neat.create_new_generation()
            neat.sort_into_species()
            neat.genome_pool.clear()
            master_env.agent_envs.clear()
            master_env.reset()
            alive = population_size
            for i, specie in enumerate(neat.species):
                master_env.agent_envs.append([])
                for genome in specie:
                    master_env.agent_envs[i].append(AgentEnv(master_env))
            generation += 1
            neat.compile_genomes()

        screen.blit(game_surface, (0, 0))
        pygame.display.update()
    except KeyboardInterrupt:
        neat.save_model(model_path)
        sys.exit()