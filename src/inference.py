from barebones_neat import InferenceVisualization, PreTrainedNEAT
import pygame
import argparse
from pathlib import Path

from agent_env import AgentEnv
from master_env import MasterEnv

pygame.init()
screen = pygame.display.set_mode((700, 400 + 140), pygame.SCALED | pygame.RESIZABLE)
pygame.display.set_caption("NEAT Model Inference")
clock = pygame.Clock()

parser = argparse.ArgumentParser(
        description="qdmsfjqmdslkfj"
    )

parser.add_index = parser.add_argument(
        "model_path", 
        type=str, 
        help="Where is the model you want to use?"
    )

parser.add_argument("--spedup", action="store_true", help="Speed up the game, the AI can handle it.")

args = parser.parse_args()
model_path = Path(args.model_path)
spedup = args.spedup

master_env = MasterEnv()
master_env.agent_envs.append(AgentEnv(master_env))

vis = InferenceVisualization(master_env.window_width, master_env.window_height, screen, ["obstacle x", "obstacle y", "game speed"], ["run", "duck", "jump"])

game_surface = pygame.Surface((master_env.window_width, master_env.window_height))

network = PreTrainedNEAT(model_path)

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    game_surface.fill((255, 255, 255))

    master_env.step()

    if master_env.agent_envs[0].done:
        master_env.agent_envs[0] = AgentEnv(master_env)
        master_env.reset()

    outputs = network.forward(master_env.agent_envs[0].get_state())
    action = outputs.index(max(outputs))
    master_env.agent_envs[0].step(action)

    master_env.render(game_surface)
    master_env.render_score_text(game_surface)
    master_env.agent_envs[0].render(game_surface)
    vis.full_draw(network.compiled_genome, network, network_hor_padding=80, left_names_offset=68, right_names_offset=8, vert_names_offset=8, network_weight_mult=10, max_line_thickness=15)
    screen.blit(game_surface, (0, 0))

    pygame.display.update()
    if not spedup:
        clock.tick(60)