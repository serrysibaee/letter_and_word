# Game "word and letter"

Arabic word game — single player and real-time multiplayer.

## Run locally

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://localhost:8000

## Deploy free (Render)

1. Push this repo to GitHub
2. Go to [Render Dashboard](https://dashboard.render.com/) → **New** → **Blueprint**
3. Connect repo `serrysibaee/letter_and_word`
4. Deploy — you get a public URL like `https://letter-and-word.onrender.com`

Or one-click: [![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/serrysibaee/letter_and_word)

**Note:** Free tier sleeps after ~15 min idle (first visit may take ~30s to wake up).
