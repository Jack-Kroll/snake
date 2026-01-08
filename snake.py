import curses
import random
import time  

width, height = 20, 20
FRAME_DELAY = 0.10  # seconds per tick


# Pick a random food position not colliding with snake
def _random_food(snake):
    food = (random.randint(0, height - 1), random.randint(0, width - 1))
    while food in snake:
        food = (random.randint(0, height - 1), random.randint(0, width - 1))
    return food


# Compute where to draw the board so it's centered
def _origin(stdscr):
    term_h, term_w = stdscr.getmaxyx()
    board_h = height + 2
    board_w = width + 2
    origin_y = max(0, (term_h - board_h) // 2)
    origin_x = max(0, (term_w - board_w) // 2)
    return origin_y, origin_x, board_h, board_w


def _safe_addch(stdscr, y, x, ch):
    try:
        stdscr.addch(y, x, ch)
    except curses.error:
        pass


def _safe_addstr(stdscr, y, x, s):
    try:
        stdscr.addstr(y, x, s)
    except curses.error:
        pass


# Draw the border box using curses line characters
def _draw_border(stdscr, origin_y, origin_x, board_h, board_w):
    _safe_addch(stdscr, origin_y, origin_x, curses.ACS_ULCORNER)
    _safe_addch(stdscr, origin_y, origin_x + board_w - 1, curses.ACS_URCORNER)
    _safe_addch(stdscr, origin_y + board_h - 1, origin_x, curses.ACS_LLCORNER)
    _safe_addch(stdscr, origin_y + board_h - 1, origin_x + board_w - 1, curses.ACS_LRCORNER)

    for x in range(1, board_w - 1):
        _safe_addch(stdscr, origin_y, origin_x + x, curses.ACS_HLINE)
        _safe_addch(stdscr, origin_y + board_h - 1, origin_x + x, curses.ACS_HLINE)

    for y in range(1, board_h - 1):
        _safe_addch(stdscr, origin_y + y, origin_x, curses.ACS_VLINE)
        _safe_addch(stdscr, origin_y + y, origin_x + board_w - 1, curses.ACS_VLINE)


def _render(stdscr, snake, food, score):
    origin_y, origin_x, board_h, board_w = _origin(stdscr)
    stdscr.clear()
    _draw_border(stdscr, origin_y, origin_x, board_h, board_w)

    for y, x in snake:
        _safe_addch(stdscr, origin_y + y + 1, origin_x + x + 1, curses.ACS_CKBOARD)
    _safe_addch(stdscr, origin_y + food[0] + 1, origin_x + food[1] + 1, '*')

    score_text = f'Score: {score}'
    score_y = origin_y - 1 if origin_y > 0 else origin_y
    score_x = origin_x + max(0, (board_w - len(score_text)) // 2)
    _safe_addstr(stdscr, score_y, score_x, score_text)

    stdscr.refresh()


def game_loop(stdscr):
    curses.curs_set(0)

    stdscr.nodelay(True)
    stdscr.timeout(0)

    while True:
        # Start centered, length 3, moving right
        cy = height // 2
        cx = width // 2
        snake = [(cy, cx), (cy, cx - 1), (cy, cx - 2)]

        dy, dx = 0, 1
        score = 0

        food = _random_food(snake)

        game_over = False

        while not game_over:
            tick_start = time.monotonic()

            key = stdscr.getch()
            if key == ord('q'):
                return

            # Change direction (no immediate reversal)
            if key == ord('w') and (dy, dx) != (1, 0):
                dy, dx = -1, 0
            elif key == ord('s') and (dy, dx) != (-1, 0):
                dy, dx = 1, 0
            elif key == ord('a') and (dy, dx) != (0, 1):
                dy, dx = 0, -1
            elif key == ord('d') and (dy, dx) != (0, -1):
                dy, dx = 0, 1

            head_y, head_x = snake[0]
            new_head = (head_y + dy, head_x + dx)

            # Collisions: walls or self
            if new_head[0] < 0 or new_head[0] >= height or new_head[1] < 0 or new_head[1] >= width:
                game_over = True
            elif new_head in snake[1:]:
                game_over = True
            if game_over:
                break

            snake.insert(0, new_head)

            # Eat food or move tail
            if new_head == food:
                score += 1
                food = _random_food(snake)
            else:
                snake.pop()

            _render(stdscr, snake, food, score)

            # Fixed tick rate so key spam doesn't speed the game
            elapsed = time.monotonic() - tick_start
            remaining = FRAME_DELAY - elapsed
            if remaining > 0:
                time.sleep(remaining)

        stdscr.nodelay(False)
        stdscr.timeout(-1)

        while True:
            origin_y, origin_x, board_h, board_w = _origin(stdscr)
            stdscr.clear()

            _safe_addstr(stdscr, origin_y + board_h // 2 - 1, origin_x + max(0, board_w // 2 - 5), 'Game Over!')
            _safe_addstr(stdscr, origin_y + board_h // 2, origin_x + max(0, board_w // 2 - 8), f'Final Score: {score}')
            _safe_addstr(stdscr, origin_y + board_h // 2 + 2, origin_x + max(0, board_w // 2 - 12), '(Q) Quit or (R) Play Again')
            stdscr.refresh()

            key = stdscr.getch()
            if key == ord('q'):
                return
            if key == ord('r'):
                break

        stdscr.nodelay(True)
        stdscr.timeout(0)

curses.wrapper(game_loop)