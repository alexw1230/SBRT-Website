import json
import socket
import threading
from flask import Flask, Response, render_template

WEB_PORT = 3000
SOCKET_HOST, SOCKET_PORT = "0.0.0.0", 5001
NUM_LIGHTS = 15  # 0 = lab open/closed, 1-14 = grid

app = Flask(__name__)
state = [0] * NUM_LIGHTS
version = 0
changed = threading.Condition()


def handle_client(conn):
    global state, version
    with conn, conn.makefile() as f:
        for line in f:
            with changed:
                state = [int(v) for v in line.strip().split(",")]
                version += 1
                changed.notify_all()


def socket_server():
    with socket.create_server((SOCKET_HOST, SOCKET_PORT)) as server:
        while True:
            conn, _ = server.accept()
            threading.Thread(target=handle_client, args=(conn,), daemon=True).start()


@app.route("/")
def index():
    with open("names.txt") as f:
        names = f.read().splitlines()
    return render_template("index.html", names=names)


@app.route("/stream")
def stream():
    def events():
        seen = -1
        while True:
            with changed:
                changed.wait_for(lambda: version != seen, timeout=15)
                seen = version
                data = json.dumps(state)
            yield f"data: {data}\n\n"

    return Response(events(), mimetype="text/event-stream", headers={"Cache-Control": "no-cache"})


if __name__ == "__main__":
    threading.Thread(target=socket_server, daemon=True).start()
    app.run(host="127.0.0.1", port=WEB_PORT, threaded=True)
