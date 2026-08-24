from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json

from processor import process_answer
from rooms import room_manager

BASE_DIR = Path(__file__).parent
static_folder = BASE_DIR / "static"

app = FastAPI()
app.mount("/static", StaticFiles(directory=static_folder), name="static")


def read_page(filename: str) -> str:
    return (static_folder / filename).read_text(encoding="utf-8")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def home():
    return read_page("index.htm")


@app.get("/single-game", response_class=HTMLResponse)
async def single_game():
    return read_page("single_game.htm")


@app.post("/check-answers", response_class=JSONResponse)
async def check_answers(request: Request):
    try:
        user_answers = await request.json()
        result = process_answer(user_answers)
        return JSONResponse(content=result)
    except Exception as e:
        return JSONResponse(
            content={"error": "An error occurred while processing answers", "details": str(e)},
            status_code=500,
        )


@app.get("/multi-game", response_class=HTMLResponse)
async def multi_game():
    return read_page("multi_game.htm")


@app.post("/api/rooms", response_class=JSONResponse)
async def create_room():
    code = room_manager.create_room()
    return {"code": code}


@app.get("/api/rooms/{code}", response_class=JSONResponse)
async def get_room_info(code: str):
    room = room_manager.get_room(code)
    if not room:
        return JSONResponse(content={"error": "Room not found"}, status_code=404)
    return room.public_state()


@app.websocket("/ws/{code}")
async def websocket_endpoint(websocket: WebSocket, code: str):
    await websocket.accept()
    player_id = None
    room_code = code.upper()

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "join":
                player_id = data.get("player_id", "")
                name = data.get("name", "").strip()
                if not player_id or not name:
                    await websocket.send_json({"type": "error", "message": "الاسم مطلوب"})
                    continue

                room = await room_manager.join(room_code, player_id, name, websocket)
                if not room:
                    await websocket.send_json({"type": "error", "message": "تعذّر الانضمام — تحقق من الرمز أو أن الغرفة ممتلئة"})
                    await websocket.close()
                    return

                await websocket.send_json({"type": "joined", **room.public_state()})
                await room_manager.send_state(room)

            elif msg_type == "start":
                if not player_id:
                    continue
                room = room_manager.get_room(room_code)
                if not room:
                    continue
                ok = await room_manager.start_game(room, player_id)
                if not ok:
                    await websocket.send_json({"type": "error", "message": "لا يمكن بدء اللعبة — يجب وجود لاعبين اثنين على الأقل"})

            elif msg_type == "submit":
                if not player_id:
                    continue
                room = room_manager.get_room(room_code)
                if not room:
                    continue
                answers = data.get("answers", {})
                ok = await room_manager.submit_answers(room, player_id, answers)
                if not ok:
                    await websocket.send_json({"type": "error", "message": "تعذّر إرسال الإجابات"})

            elif msg_type == "new_round":
                if not player_id:
                    continue
                room = room_manager.get_room(room_code)
                if not room:
                    continue
                await room_manager.new_round(room, player_id)

    except WebSocketDisconnect:
        if player_id:
            room = room_manager.get_room(room_code)
            room_manager.remove_player(room_code, player_id)
            if room and room_code in room_manager.rooms:
                await room_manager.send_state(room_manager.rooms[room_code])


@app.get("/dictionary-page", response_class=HTMLResponse)
async def dictionary_page():
    return read_page("dictionary.htm")


with open(BASE_DIR / "data" / "dictionary.json", encoding="utf-8") as f:
    dictionary = json.load(f)


@app.get("/dictionary", response_class=JSONResponse)
async def get_dictionary():
    return dictionary
