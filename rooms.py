import random
import string
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from fastapi import WebSocket

from processor import CATS, random_letter, score_multiplayer


class Phase(str, Enum):
    LOBBY = "lobby"
    PLAYING = "playing"
    RESULTS = "results"


@dataclass
class Player:
    player_id: str
    name: str
    websocket: WebSocket
    answers: dict = field(default_factory=dict)
    submitted: bool = False


@dataclass
class Room:
    code: str
    host_id: str
    phase: Phase = Phase.LOBBY
    letter: str = ""
    players: dict[str, Player] = field(default_factory=dict)

    def public_state(self) -> dict:
        return {
            "code": self.code,
            "host_id": self.host_id,
            "phase": self.phase.value,
            "letter": self.letter if self.phase != Phase.LOBBY else "",
            "players": [
                {
                    "id": p.player_id,
                    "name": p.name,
                    "submitted": p.submitted,
                }
                for p in self.players.values()
            ],
        }


class RoomManager:
    def __init__(self):
        self.rooms: dict[str, Room] = {}

    def _generate_code(self) -> str:
        chars = string.ascii_uppercase + string.digits
        for _ in range(50):
            code = "".join(random.choices(chars, k=4))
            if code not in self.rooms:
                return code
        raise RuntimeError("Could not generate unique room code")

    def create_room(self) -> str:
        code = self._generate_code()
        self.rooms[code] = Room(code=code, host_id="")
        return code

    def get_room(self, code: str) -> Optional[Room]:
        return self.rooms.get(code.upper())

    def remove_player(self, code: str, player_id: str):
        room = self.get_room(code)
        if not room:
            return
        room.players.pop(player_id, None)
        if not room.players:
            self.rooms.pop(code.upper(), None)
            return
        if room.host_id == player_id:
            room.host_id = next(iter(room.players))

    async def broadcast(self, room: Room, message: dict, exclude: Optional[str] = None):
        dead = []
        for pid, player in room.players.items():
            if pid == exclude:
                continue
            try:
                await player.websocket.send_json(message)
            except Exception:
                dead.append(pid)
        for pid in dead:
            self.remove_player(room.code, pid)

    async def send_state(self, room: Room):
        await self.broadcast(room, {"type": "room_state", **room.public_state()})

    async def join(self, code: str, player_id: str, name: str, ws: WebSocket) -> Optional[Room]:
        room = self.get_room(code)
        if not room:
            return None
        if room.phase != Phase.LOBBY:
            return None
        if len(room.players) >= 8:
            return None
        if any(p.name == name for p in room.players.values()):
            return None

        room.players[player_id] = Player(player_id=player_id, name=name, websocket=ws)
        if not room.host_id:
            room.host_id = player_id
        return room

    async def start_game(self, room: Room, player_id: str) -> bool:
        if room.host_id != player_id or room.phase != Phase.LOBBY:
            return False
        if len(room.players) < 2:
            return False
        room.phase = Phase.PLAYING
        room.letter = random_letter()
        for p in room.players.values():
            p.answers = {}
            p.submitted = False
        await self.send_state(room)
        return True

    async def submit_answers(self, room: Room, player_id: str, answers: dict) -> bool:
        if room.phase != Phase.PLAYING:
            return False
        player = room.players.get(player_id)
        if not player or player.submitted:
            return False

        player.answers = {cat: answers.get(cat, "").strip() for cat in CATS}
        player.submitted = True
        await self.send_state(room)

        if all(p.submitted for p in room.players.values()):
            await self.finish_round(room)
        return True

    async def finish_round(self, room: Room):
        room.phase = Phase.RESULTS
        all_answers = {pid: p.answers for pid, p in room.players.items()}
        result = score_multiplayer(all_answers)

        ranked = sorted(
            result["scores"].items(),
            key=lambda x: x[1],
            reverse=True,
        )
        leaderboard = [
            {
                "id": pid,
                "name": room.players[pid].name,
                "score": score,
                "breakdown": result["breakdown"][pid],
            }
            for pid, score in ranked
        ]

        await self.broadcast(room, {
            "type": "results",
            "letter": room.letter,
            "leaderboard": leaderboard,
        })
        await self.send_state(room)

    async def new_round(self, room: Room, player_id: str) -> bool:
        if room.host_id != player_id:
            return False
        room.phase = Phase.LOBBY
        room.letter = ""
        for p in room.players.values():
            p.answers = {}
            p.submitted = False
        await self.send_state(room)
        return True


room_manager = RoomManager()
