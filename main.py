import threading
import time
from typing import Optional
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


class play_req(BaseModel):
    vid_file: str
    replace: bool = False


class status_res(BaseModel):
    state: str
    current_video: Optional[str] = None

class PlayerState:
    def __init__(self):
        self.state = "idle"
        self.current_video = None
        self._lock = threading.Lock()

    def play(self, filename: str, replace: bool) -> bool:
        with self._lock:
            if replace:
                self.state = "playing"
                self.current_video = filename
            else:
                if self.state == "playing":
                    return False
                self.state = "playing"
                self.current_video = filename

        threading.Thread(target=self.play_video, args=(filename,), daemon=True).start()
        return True

    def stop(self):
        with self._lock:
            self.state = "idle"
            self.current_video = None

    def play_video(self, filename: str):
        time.sleep(11)
        with self._lock:
            if self.current_video == filename:
                self.state = "idle"
                self.current_video = None

player = PlayerState()

@app.post("/play")
def play_video(request: play_req):
    ok = player.play(request.vid_file, request.replace)
    if not ok:
        return {"message": "already playing " + player.current_video}
    try:
        f = open(request.vid_file)
    except FileNotFoundError:
        return {"message": "file not found"}


    return {"message": "Started playing " + request.vid_file}


@app.post("/stop")
def stop_video():
    with player._lock:
        if player.state == "idle":
            return {"message": "allready idle."}
    player.stop()
    return {"message": "play stopped now it is idle."}


@app.get("/status", response_model=status_res)
def get_status():
    return status_res( state=player.state, current_video=player.current_video )
@app.get("/test", response_model=str)
def test():
    return "test"