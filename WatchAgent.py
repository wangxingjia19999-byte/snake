import pygame
import torch

import config.config as basic_config
from Game import GameEnvironment
from model import QNetwork, get_network_input


BG = (11, 15, 25)
PANEL_BG = (17, 24, 39)
GRID = (31, 41, 55)
TEXT = (243, 244, 246)
MUTED = (156, 163, 175)
SNAKE_HEAD = (74, 222, 128)
SNAKE_BODY_START = (34, 197, 94)
SNAKE_BODY_END = (16, 185, 129)
APPLE = (248, 113, 113)
ACCENT = (96, 165, 250)
WARNING = (251, 191, 36)


def _mix_color(start, end, ratio):
    ratio = max(0.0, min(1.0, ratio))
    return tuple(int(start[i] + (end[i] - start[i]) * ratio) for i in range(3))


def _draw_round_rect(surface, color, rect, radius=14, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color is not None:
        pygame.draw.rect(surface, border_color, rect, width=border, border_radius=radius)


def _draw_text(surface, font, text, color, pos, bold=False):
    font.set_bold(bold)
    surface.blit(font.render(text, True, color), pos)
    font.set_bold(False)


def drawboard(win, snake, apple, block_size, windowwidth, windowheight, font, small_font, title, mode, score, reward, prev_len, game_over=False):
    board_w = windowwidth // 2
    panel_x = board_w + 14
    panel_w = windowwidth - panel_x - 14

    win.fill(BG)

    _draw_round_rect(win, (8, 12, 20), (12, 12, board_w - 24, windowheight - 24), radius=22, border=1, border_color=(30, 41, 59))
    for x in range(18, board_w - 18, block_size):
        pygame.draw.line(win, GRID, (x, 18), (x, windowheight - 18), 1)
    for y in range(18, windowheight - 18, block_size):
        pygame.draw.line(win, GRID, (18, y), (board_w - 18, y), 1)

    body = snake.prevpos[:-1]
    total = max(len(body), 1)
    for i, pos in enumerate(body):
        color = _mix_color(SNAKE_BODY_START, SNAKE_BODY_END, i / max(total - 1, 1))
        cell = pygame.Rect(pos[0] * block_size + 18, pos[1] * block_size + 18, block_size - 2, block_size - 2)
        pygame.draw.rect(win, color, cell, border_radius=max(4, block_size // 5))

    head_pos = snake.prevpos[-1]
    head_cell = pygame.Rect(head_pos[0] * block_size + 16, head_pos[1] * block_size + 16, block_size + 2, block_size + 2)
    pygame.draw.rect(win, SNAKE_HEAD, head_cell, border_radius=max(6, block_size // 4))
    eye_radius = max(2, block_size // 10)
    eye_offset = max(3, block_size // 5)
    head_center = (int(head_cell.centerx), int(head_cell.centery))
    pygame.draw.circle(win, (255, 255, 255), (head_center[0] - eye_offset, head_center[1] - eye_offset), eye_radius)
    pygame.draw.circle(win, (255, 255, 255), (head_center[0] + eye_offset, head_center[1] - eye_offset), eye_radius)

    apple_cell = pygame.Rect(apple.position[0] * block_size + 18, apple.position[1] * block_size + 18, block_size - 2, block_size - 2)
    pygame.draw.ellipse(win, APPLE, apple_cell)
    pygame.draw.ellipse(win, (255, 255, 255), apple_cell.inflate(-block_size // 2, -block_size // 2), 2)

    _draw_round_rect(win, PANEL_BG, (panel_x, 12, panel_w, windowheight - 24), radius=22, border=1, border_color=(51, 65, 85))

    _draw_text(win, font, title, TEXT, (panel_x + 20, 28), bold=True)
    _draw_round_rect(win, (30, 41, 59), (panel_x + 20, 70, panel_w - 40, 72), radius=18)
    _draw_text(win, small_font, f"模式：{mode}", TEXT, (panel_x + 36, 88), bold=True)
    _draw_text(win, small_font, f"分数：{score}", MUTED, (panel_x + 36, 114))

    stats = [
        ("当前奖励", f"{int(reward)}", ACCENT),
        ("蛇长度", str(len(snake)), SNAKE_HEAD),
        ("上局长度", str(prev_len), WARNING),
        ("苹果得分", str(apple.score), APPLE),
    ]

    y = 164
    for label, value, color in stats:
        _draw_round_rect(win, (15, 23, 42), (panel_x + 20, y, panel_w - 40, 62), radius=16, border=1, border_color=(51, 65, 85))
        _draw_text(win, small_font, label, MUTED, (panel_x + 36, y + 10))
        _draw_text(win, font, value, color, (panel_x + 36, y + 28), bold=True)
        y += 74

    help_y = windowheight - 170
    _draw_round_rect(win, (15, 23, 42), (panel_x + 20, help_y, panel_w - 40, 130), radius=16, border=1, border_color=(51, 65, 85))
    _draw_text(win, small_font, "操作提示", TEXT, (panel_x + 36, help_y + 14), bold=True)
    _draw_text(win, small_font, "↑ ↓ ← → 控制移动", MUTED, (panel_x + 36, help_y + 42))
    _draw_text(win, small_font, "ESC 退出", MUTED, (panel_x + 36, help_y + 64))
    _draw_text(win, small_font, "R 重新开始", MUTED, (panel_x + 36, help_y + 86))

    if game_over:
        overlay = pygame.Surface((board_w - 24, windowheight - 24), pygame.SRCALPHA)
        overlay.fill((8, 15, 30, 185))
        win.blit(overlay, (12, 12))
        _draw_round_rect(win, (15, 23, 42), (board_w // 2 - 120, windowheight // 2 - 70, 240, 140), radius=18, border=2, border_color=APPLE)
        _draw_text(win, font, "GAME OVER", APPLE, (board_w // 2 - 72, windowheight // 2 - 38), bold=True)
        _draw_text(win, small_font, "按任意键继续", TEXT, (board_w // 2 - 66, windowheight // 2 - 2))

    pygame.display.update()


def run_snake_game(model):
    gridsize = basic_config.GRIDSIZE
    speed = basic_config.PLAYERSPEED
    block_size = basic_config.BLOCKSIZE

    board = GameEnvironment(gridsize, nothing=0.0, dead=-10.0, apple=10.0)
    windowwidth = gridsize * block_size * 2
    windowheight = gridsize * block_size

    pygame.init()
    win = pygame.display.set_mode((windowwidth, windowheight))
    pygame.display.set_caption("Snake · AI Watch")
    font = pygame.font.SysFont("arial", 24, bold=True)
    small_font = pygame.font.SysFont("arial", 18)
    clock = pygame.time.Clock()

    prev_len_of_snake = 0
    runGame = True
    allRewards = 0
    model.eval()

    while runGame:
        clock.tick(speed)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                runGame = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                runGame = False

        state_0 = get_network_input(board.snake, board.apple)
        with torch.no_grad():
            state = model(state_0)

        action = int(torch.argmax(state).item())
        reward, done, len_of_snake = board.update_boardstate(action)
        allRewards += reward

        drawboard(
            win,
            board.snake,
            board.apple,
            block_size,
            windowwidth,
            windowheight,
            font,
            small_font,
            "Snake · AI Watch",
            "AI",
            board.apple.score,
            allRewards,
            prev_len_of_snake,
            game_over=board.game_over,
        )

        if board.game_over:
            prev_len_of_snake = len_of_snake
            allRewards = 0
            board.resetgame()

    pygame.quit()


def play_snake_game_user():
    gridsize = basic_config.GRIDSIZE
    speed = basic_config.PLAYERSPEED
    block_size = basic_config.BLOCKSIZE

    board = GameEnvironment(gridsize, nothing=0.0, dead=-10.0, apple=10.0)
    windowwidth = gridsize * block_size * 2
    windowheight = gridsize * block_size

    pygame.init()
    win = pygame.display.set_mode((windowwidth, windowheight))
    pygame.display.set_caption("Snake · Play Mode")
    font = pygame.font.SysFont("arial", 24, bold=True)
    small_font = pygame.font.SysFont("arial", 18)
    clock = pygame.time.Clock()

    runGame = True
    last_reward = 0

    while runGame:
        clock.tick(speed)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                runGame = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    runGame = False
                elif event.key == pygame.K_r:
                    board.resetgame()

        keys = pygame.key.get_pressed()

        action = None
        if keys[pygame.K_UP]:
            action = 2
        elif keys[pygame.K_DOWN]:
            action = 3
        elif keys[pygame.K_LEFT]:
            action = 0
        elif keys[pygame.K_RIGHT]:
            action = 1

        if action is not None and not board.game_over:
            reward, done, len_of_snake = board.update_boardstate(action)
            last_reward = reward

            drawboard(
                win,
                board.snake,
                board.apple,
                block_size,
                windowwidth,
                windowheight,
                font,
                small_font,
                "Snake · Play Mode",
                "PLAYER",
                board.apple.score,
                reward,
                len_of_snake,
                game_over=board.game_over,
            )

            if board.game_over:
                board.resetgame()
                last_reward = 0

        else:
            drawboard(
                win,
                board.snake,
                board.apple,
                block_size,
                windowwidth,
                windowheight,
                font,
                small_font,
                "Snake · Play Mode",
                "PLAYER",
                board.apple.score,
                last_reward,
                len(board.snake),
                game_over=board.game_over,
            )

    pygame.quit()


if __name__ == '__main__':
    use_ai = True
    if use_ai:
        model = QNetwork(input_dim=10, hidden_dim=20, output_dim=5)
        model.load_state_dict(torch.load('./dir_chk/Snake_60000', map_location='cpu'))
        run_snake_game(model)
    else:
        play_snake_game_user()