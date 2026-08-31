from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from game import create_room, join_room, rooms
import os
import asyncio

app = FastAPI()

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

HTML_PATH = os.path.join(os.path.dirname(__file__), "templates", "index.html")

# room_id -> { player_id -> WebSocket }
connections: dict[str, dict[str, WebSocket]] = {}


async def broadcast(room_id: str):
    room = rooms.get(room_id)
    if not room or room_id not in connections:
        return
    for pid, ws in list(connections[room_id].items()):
        try:
            await ws.send_json(room.to_dict(for_player_id=pid))
        except Exception:
            pass


# ══════════════════════════════════════════════════════════
# تایمرهای دکتر فندرسکی
#
# سرور صاحب زمانه، نه گوشی‌ها: مهلت اینجا نگه داشته می‌شه و
# فقط «ثانیهٔ باقی‌مانده» برای کلاینت‌ها فرستاده می‌شه، تا
# اختلاف ساعت گوشی‌ها هیچ اثری نداشته باشه. هر تغییر وضعیت
# یک توکن جدید می‌سازه تا تایمرهای قدیمی بی‌اثر بشن.
# ══════════════════════════════════════════════════════════

room_timers: dict[str, asyncio.Task] = {}


def cancel_timer(room_id: str) -> None:
    task = room_timers.pop(room_id, None)
    # تسک در حال اجرا نباید خودش رو کنسل کنه
    if task is not None and task is not asyncio.current_task():
        task.cancel()


def arm_dr_timer(room_id: str) -> None:
    """بر اساس وضعیت فعلی اتاق، تایمر درست رو می‌ذاره (یا برمی‌داره)."""
    room = rooms.get(room_id)
    if room is None or room.game_mode != "dr" or room.state not in ("dr_acting", "dr_voting"):
        cancel_timer(room_id)
        return

    room.dr_timer_token += 1
    token = room.dr_timer_token
    delay = room.dr_time_left() if room.state == "dr_acting" else room.dr_turn_left()

    async def runner():
        try:
            await asyncio.sleep(max(0, delay))
        except asyncio.CancelledError:
            return
        r = rooms.get(room_id)
        # توکن عوض شده یعنی یکی زودتر وضعیت رو جلو برده
        if r is None or r.dr_timer_token != token:
            return
        if r.state == "dr_acting":
            r.dr_finish_acting()
        elif r.state == "dr_voting":
            r.dr_advance_turn()          # کسی که رأی نداد، رد می‌شه
        else:
            return
        arm_dr_timer(room_id)
        await broadcast(room_id)

    cancel_timer(room_id)
    room_timers[room_id] = asyncio.create_task(runner())


class NameBody(BaseModel):
    name: str = "بازیکن"


@app.get("/")
async def index():
    with open(HTML_PATH, encoding="utf-8") as f:
        return HTMLResponse(f.read())


@app.post("/api/create")
async def api_create(body: NameBody):
    room, player = create_room(body.name.strip() or "Player")
    return {"room_id": room.id, "player_id": player.id}


@app.post("/api/join/{room_id}")
async def api_join(room_id: str, body: NameBody):
    room, player, err = join_room(room_id, body.name.strip() or "Player")
    if err:
        return JSONResponse({"error": err}, status_code=400)
    await broadcast(room.id)
    return {"room_id": room.id, "player_id": player.id}


@app.websocket("/ws/{room_id}/{player_id}")
async def ws_endpoint(ws: WebSocket, room_id: str, player_id: str):
    await ws.accept()
    room = rooms.get(room_id)
    if not room:
        await ws.send_json({"error": "room_not_found"})
        await ws.close()
        return

    # عضویت را بررسی کن. بدون این، یک شناسهٔ قدیمی به‌عنوان «روح» وصل
    # می‌شد: وضعیت را می‌گرفت ولی در فهرست بازیکن‌ها نبود و راهی هم
    # نداشت بفهمد باید دوباره با اسمش وارد شود.
    player = next((p for p in room.players if p.id == player_id), None)
    if player is None:
        await ws.send_json({"error": "not_in_room", "room_id": room.id})
        await ws.close()
        return

    connections.setdefault(room_id, {})[player_id] = ws

    # برگشت از قطعی — بقیه باید ببینند که برگشته
    was_offline = not player.connected
    player.connected = True
    await ws.send_json(room.to_dict(for_player_id=player_id))
    if was_offline:
        await broadcast(room_id)

    try:
        while True:
            data = await ws.receive_json()
            action = data.get("action")

            if action == "set_mode":
                if room.state == "lobby" and player_id == room.host_id():
                    room.game_mode = data.get("mode", "faztoumim")
                    await broadcast(room_id)

            elif action == "start":
                if room.state == "lobby" and len(room.players) >= 2 and player_id == room.host_id():
                    if room.game_mode == "who":
                        room.start_who(int(data.get("rounds", 10)))
                    elif room.game_mode == "wl":
                        room.start_wl(int(data.get("rounds", 8)))
                    elif room.game_mode == "dr":
                        room.start_dr(int(data.get("seconds", 180)))
                    else:
                        room.game_mode = "faztoumim"
                        rpp = int(data.get("rounds_per_player", 1))
                        room.begin_game(rpp)
                    await broadcast(room_id)

            elif action == "actor_done":
                actor = room.current_actor()
                if room.state == "acting" and actor and actor.id == player_id:
                    room.actor_done()
                    await broadcast(room_id)

            elif action == "guess":
                if room.state == "guessing":
                    all_in = room.submit_guess(player_id, data.get("mood", ""))
                    if all_in:
                        room.do_reveal()
                    await broadcast(room_id)

            elif action == "next_round":
                if room.state == "reveal" and player_id == room.host_id():
                    room.next_round()
                    await broadcast(room_id)

            elif action == "play_again":
                if room.state == "ended" and player_id == room.host_id():
                    rpp = int(data.get("rounds_per_player", 1))
                    room.play_again(rpp)
                    await broadcast(room_id)

            # ── کدوم‌تون بیشتر actions ────────────────
            elif action == "who_launch":
                if room.state == "who_preparing" and player_id == room.host_id():
                    room.who_launch(data.get("custom_q", ""))
                    await broadcast(room_id)

            elif action == "who_vote":
                if room.state == "who_voting":
                    all_in = room.who_vote(player_id, data.get("target_id", ""))
                    if all_in:
                        room.who_reveal()
                    await broadcast(room_id)

            elif action == "who_tiebreak_vote":
                if room.state == "who_tiebreak":
                    all_in = room.who_tiebreak_vote(player_id, data.get("target_id", ""))
                    if all_in:
                        room.who_tiebreak_reveal()
                    await broadcast(room_id)

            elif action == "who_next":
                if room.state == "who_reveal" and player_id == room.host_id():
                    room.who_next()
                    await broadcast(room_id)

            elif action == "who_play_again":
                if room.state == "who_ended" and player_id == room.host_id():
                    room.who_play_again(int(data.get("rounds", 10)))
                    await broadcast(room_id)

            # ── خط کیه؟ actions ──────────────────────────
            elif action == "wl_submit_answer":
                if room.state == "wl_writing":
                    all_in = room.wl_submit(player_id, data.get("answer", ""))
                    if all_in:
                        room.wl_move_to_vote()
                    await broadcast(room_id)

            elif action == "wl_move_to_vote":
                if room.state == "wl_writing" and player_id == room.host_id():
                    if room.wl_answers:
                        room.wl_move_to_vote()
                    else:
                        room.wl_next()
                    await broadcast(room_id)

            elif action == "wl_vote":
                if room.state == "wl_voting":
                    all_in = room.wl_vote(player_id, data.get("target_id", ""))
                    if all_in:
                        room.wl_do_reveal()
                    await broadcast(room_id)

            elif action == "wl_tiebreak_vote":
                if room.state == "wl_tiebreak":
                    all_in = room.wl_tiebreak_vote(player_id, data.get("target_id", ""))
                    if all_in:
                        room.wl_tiebreak_reveal()
                    await broadcast(room_id)

            elif action == "wl_next":
                if room.state == "wl_reveal" and player_id == room.host_id():
                    room.wl_next()
                    await broadcast(room_id)

            elif action == "wl_play_again":
                if room.state == "wl_ended" and player_id == room.host_id():
                    room.wl_play_again(int(data.get("rounds", 8)))
                    await broadcast(room_id)

            # ── دکتر فندرسکی ──────────────────────────
            elif action == "dr_launch":
                doctor = room.current_doctor()
                is_doctor = doctor is not None and doctor.id == player_id
                if room.state == "dr_intro" and (is_doctor or player_id == room.host_id()):
                    room.dr_launch()
                    arm_dr_timer(room_id)
                    await broadcast(room_id)

            elif action == "dr_finish":
                doctor = room.current_doctor()
                is_doctor = doctor is not None and doctor.id == player_id
                if room.state == "dr_acting" and (is_doctor or player_id == room.host_id()):
                    room.dr_finish_acting()
                    arm_dr_timer(room_id)
                    await broadcast(room_id)

            elif action == "dr_rate":
                if room.state == "dr_voting":
                    try:
                        rating = int(data.get("rating", 0))
                    except (TypeError, ValueError):
                        rating = 0
                    if 1 <= rating <= 10 and room.dr_rate(player_id, rating):
                        pass                      # آخرین رأی — دور تموم شد
                    arm_dr_timer(room_id)
                    await broadcast(room_id)

            elif action == "dr_next":
                if room.state == "dr_reveal" and player_id == room.host_id():
                    room.dr_next()
                    arm_dr_timer(room_id)
                    await broadcast(room_id)

            elif action == "dr_play_again":
                if room.state == "dr_ended" and player_id == room.host_id():
                    room.dr_play_again(int(data.get("seconds", 180)))
                    arm_dr_timer(room_id)
                    await broadcast(room_id)

            elif action == "return_to_lobby":
                room.reset_to_lobby()
                cancel_timer(room_id)
                await broadcast(room_id)

            elif action == "exit":
                # Explicit leave — remove player from room
                connections.get(room_id, {}).pop(player_id, None)
                room.players = [p for p in room.players if p.id != player_id]
                if not room.players:
                    cancel_timer(room_id)
                    connections.pop(room_id, None)
                    rooms.pop(room_id, None)
                else:
                    # اگه نوبتِ رأیِ همین نفر بود، نوبت باید جلو بره
                    arm_dr_timer(room_id)
                    await broadcast(room_id)
                return

    except WebSocketDisconnect:
        # قطعی اتصال هرگز بازیکن را از اتاق حذف نمی‌کند — فقط علامت
        # می‌خورد که آفلاین است. حذف واقعی فقط با اکشن exit اتفاق می‌افتد.
        connections.get(room_id, {}).pop(player_id, None)
        if not connections.get(room_id):
            connections.pop(room_id, None)
        current = rooms.get(room_id)
        if current is not None:
            gone = next((p for p in current.players if p.id == player_id), None)
            if gone is not None and gone.connected:
                gone.connected = False
                await broadcast(room_id)
