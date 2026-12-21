# krnl snake

A customizable terminal-based Snake game with an Arch Linux-inspired **Nord aesthetic**.

Play solo, compete against bots, challenge a friend on one keyboard, or simply watch the bots play. Customize the board, colors, snake, food, and more.

![krnl snake preview](assets/screenshots/main-menu.png)

> **Screenshots:** The image above is a placeholder path. Add your own screenshots to `assets/screenshots/` and keep the filenames below, or change the image paths to match your files.

## Features

- **11 game modes:** Classic, Portal, Maze, Time Attack, Poison, Zen, Vs. Bot, Bot Arena, 2-Player Duel, Watch Bots, and Bot vs Bot.
- **Three bot difficulty levels:** Easy, Normal, and Hard.
- **Local multiplayer:** Two players can play using one keyboard.
- **Power-ups:** Slow motion, double score, shrink, and ghost effects, alongside food and bonus items.
- **Customizable appearance:** Four themes (Nord, Nord Deep, Arch Blue, and Nord Light), multiple snake colors and styles, food symbols, grid styles, and borders.
- **Gameplay settings:** Starting speed, acceleration, board size, food count, power-ups, and more.
- **Leaderboard and saved settings:** Your scores and configuration are stored locally.

## Screenshots

Add screenshots of the game to `assets/screenshots/` in your repository. Suggested shots:

| Main menu | Gameplay |
| --- | --- |
| ![Main menu](assets/screenshots/main-menu.png) | ![Gameplay](assets/screenshots/gameplay.png) |

| Game modes | Settings |
| --- | --- |
| ![Game modes](assets/screenshots/game-modes.png) | ![Settings](assets/screenshots/settings.png) |

You can capture screenshots in your terminal and save them with these filenames, or replace the paths above with your own image names.

## Requirements

- Python **3.8 or newer**
- A UTF-8 terminal with color support
- Recommended terminal size: **50 columns × 16 rows** or larger

The game uses Python's standard library, including `curses`. No third-party Python packages are required.

## Installation

Clone the repository:

```bash
git clone https://github.com/YOUR-USERNAME/krnl-snake.git
cd krnl-snake
```

Run the game:

```bash
python3 krnl_snake_english.py
```

If you rename the Python file to `krnl_snake.py`, use:

```bash
python3 krnl_snake.py
```

## Controls

| Key | Action |
| --- | --- |
| `↑` `↓` `←` `→` | Move the snake |
| `W` `A` `S` `D` | Alternative movement controls |
| `H` `J` `K` `L` | Vim-style movement controls |
| `P` or `Esc` | Pause / open the in-game menu |
| `R` | Play again |
| `+` / `-` | Change playback speed in **Watch Bots** |

### 2-player duel

Both players share one keyboard:

- **Player 1:** Arrow keys
- **Player 2:** `W` `A` `S` `D`

## Game modes

| Mode | Description |
| --- | --- |
| Classic | Eat food, grow, and avoid walls and your own body. |
| Portal | Leave one side of the board and enter from the opposite side. |
| Maze | Navigate a board filled with obstacles. |
| Time Attack | Get the highest score before the 90-second timer ends. |
| Poison | Avoid disguised poisoned food that reduces your score and snake length. |
| Zen | Relax with no fatal collisions or score pressure. |
| Vs. Bot | Compete against one bot. |
| Bot Arena | Survive against three bots in a wall-free arena. |
| 2-Player Duel | Two players compete on one keyboard. |
| Watch Bots | Watch a bot play and adjust playback speed. |
| Bot vs Bot | Watch two bots compete. |

## Settings and saved data

The game automatically saves settings and leaderboard data in your home directory:

- Configuration: `~/.config/krnl-snake/config.json`
- Scores: `~/.local/share/krnl-snake/scores.json`

You can change gameplay and visual options from the in-game **Settings** menu.

## Command-line options

```bash
python3 krnl_snake_english.py --help
python3 krnl_snake_english.py --version
python3 krnl_snake_english.py --no-remap
```

- `--help`: Show command-line help.
- `--version`: Show the game version.
- `--no-remap`: Disable terminal palette remapping. Colors may be approximated using the 256-color palette.

## Project structure

```text
krnl-snake/
├── assets/
│   └── screenshots/
│       ├── main-menu.png
│       ├── gameplay.png
│       ├── game-modes.png
│       └── settings.png
├── krnl_snake_english.py
└── README.md
```

The screenshot files are optional, but adding them will make the README preview look much better on GitHub.

## License

No license has been specified yet. Add a `LICENSE` file before publishing the project if you want to define how others may use, modify, and distribute it.
