# 🚢 Escape The Disaster

**A choice-driven survival story built with Python, Streamlit, and Gemini.**

![Escape The Disaster start screen](images/Start-Screen.jpeg)

> 🌊 The ship is in trouble. Your choices matter. Can you make it to safety?

## 🎮 About the game

Explore seven scenes aboard a sinking ship. Each decision can affect your health, inventory, and chances of survival. Gemini can add atmospheric story text, while built-in fallback text keeps the game playable without an API key.

### ✨ What you can do

- Make choices across seven story scenes.
- Manage your health and collect useful items.
- Choose between two different lifeboat endings.
- Roll a six-sided die for a final chance to survive: **4, 5, or 6 means escape**.
- Restart after a game over and try a different path.

> 🛠️ **Tip:** The Lifeboat 2 ending requires the Hammer. Keep an eye on your inventory!

## 🚀 Run it locally

Open a terminal in the project folder and run:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run game.py
```

Streamlit opens the game in your browser, usually at `http://localhost:8501`. Press **Ctrl+C** in the terminal to stop it.

**Windows PowerShell:** activate the environment with `.venv\Scripts\Activate.ps1` instead of `source .venv/bin/activate`.

## 🔑 Gemini story configuration

Gemini story generation is optional. Without a key, the game uses its fallback story text.

For local development, create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_api_key_here
```

Keep your key private. `.env` is ignored by Git—never commit it or paste the key into this README.

## ☁️ Deploy to Streamlit Community Cloud

1. Push the project to GitHub, including `game.py`, `requirements.txt`, and the `images/` folder.
2. In Streamlit Community Cloud, create an app from your repository and select the `main` branch.
3. Set the **Main file path** to `game.py`.
4. Add `GEMINI_API_KEY` in the app’s **Secrets** settings if you want Gemini-generated story text.

Use the secret format:

```toml
GEMINI_API_KEY = "your_api_key_here"
```

Do not upload `.env` or commit API keys to GitHub.

## 🗂️ Project files

```text
.
├── game.py            # Streamlit app and game logic
├── requirements.txt   # Python package dependencies
└── images/            # Scene and ending artwork
```

## 🧰 Built with

- [Python](https://www.python.org/)
- [Streamlit](https://streamlit.io/)
- [Google Gen AI SDK](https://googleapis.github.io/python-genai/)
