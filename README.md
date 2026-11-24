# Snake RL Arena

A professional web application for playing Snake in Human mode or watching a trained Deep Q-Network (DQN) agent play automatically.

## Features

- Human player mode with on-screen direction controls.
- AI player mode using the existing trained DQN checkpoint.
- Automatic snake movement in both modes.
- Real-time score tracking and game-over detection.
- PostgreSQL persistence for completed games.
- Analytics and game history pages.
- Personal best, average score, and game counts.

## Technology Stack

- Python 3.12.7
- Streamlit 1.67.0
- Pygame 2.6.1
- PyTorch 2.15.0+cpu
- SQLAlchemy + psycopg
- PostgreSQL
- NumPy, Pandas, python-dotenv

## DQN Architecture

- Input: 11 features
- Hidden 1: 256 neurons (ReLU)
- Hidden 2: 256 neurons (ReLU)
- Output: 3 Q-values (Straight, Turn Right, Turn Left)

Default checkpoint: `models/improved_final_snake_dqn.pth`

## Game Rules

- Grid: 20 x 20, block size 20 pixels.
- Snake starts at center with length 3.
- Food spawns on an unoccupied cell.
- Snake grows when eating food.
- Collision with wall or body ends the game.
- Timeout ends the game.

## Database Schema

Tables:

- `game_sessions` (id, session_type, model_name, episodes_played, average_score, best_score, worst_score, created_at)
- `episode_scores` (id, session_id, episode_number, score, created_at)

## Project Structure

```
Snake_RL_Project/
├── app.py
├── pages/
│   ├── 1_AI_Game.py
│   ├── 2_Analytics.py
│   └── 3_Game_History.py
├── game/
│   └── snake_game.py
├── agent/
│   ├── model.py
│   └── helper.py
├── database/
│   ├── connection.py
│   ├── models.py
│   ├── init_db.py
│   └── score_service.py
├── models/
├── tests/
├── .env
├── .env.example
├── requirements.txt
└── README.md
```

## Installation

1. Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

3. Configure `.env` (copy from `.env.example` and set your password).

4. Initialize the database:

```powershell
python -m database.init_db
```

5. Start the application:

```powershell
streamlit run app.py
```

## Testing

Run all tests:

```powershell
python -m unittest discover -s tests
```

## Notes

- The trained model is loaded once with `@st.cache_resource`.
- Only completed games are saved to PostgreSQL.
- Stopping a game manually does not create a completed session record.
