from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json
from processor import process_answer
# Initialize the app
app = FastAPI()

# Serve static files (e.g., index.html)
static_folder = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_folder), name="static")



@app.get("/", response_class=HTMLResponse)
async def home():
    html_file = static_folder / "index.htm"
    return html_file.read_text(encoding='utf-8')



# Route for single Player
@app.get("/single-game", response_class=HTMLResponse)
async def single_game():
    with open("static/single_game.htm", encoding="utf-8") as html_file:
        return html_file.read()


@app.post("/check-answers", response_class=JSONResponse)
async def check_answers(request: Request):
    """
    Route to check the user's answers for the single-player game.
    
    Args:
        request (Request): The incoming POST request containing user's answers.
        
    Returns:
        JSONResponse: A JSON object with the user's score and computer's answers.
    """
    try:
        # Parse the JSON body from the request
        user_answers = await request.json()

        # Process the answers using the processor logic
        result = process_answer(user_answers)

        # Return the processed result as JSON
        return JSONResponse(content=result)

    except Exception as e:
        # Handle unexpected errors
        return JSONResponse(
            content={"error": "An error occurred while processing answers", "details": str(e)},
            status_code=500
        )









# Route for Multiplayer Game
@app.get("/multi-game", response_class=HTMLResponse)
async def multi_game():
    with open("static/multi_game.htm", encoding="utf-8") as html_file:
        return html_file.read()


# Route for Dictionary page
@app.get("/dictionary-page", response_class=HTMLResponse)
async def dictionary_page():
    with open("static/dictionary.htm", encoding="utf-8") as html_file:
        return html_file.read()


# Load the dictionary.json file
with open("data/dictionary.json", encoding="utf-8") as f:
    dictionary = json.load(f)

@app.get("/dictionary", response_class=JSONResponse)
async def get_dictionary():
    return dictionary
