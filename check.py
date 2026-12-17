import os, json, socket, hashlib, urllib.request, urllib.parse

token = os.environ["TG_TOKEN"]
chat_id = os.environ["TG_CHAT_ID"]
targets = os.environ["TARGETS"].split()
STATE_FILE = "state.json"

def send(msg):
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": msg}).encode()
    urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data)

def check(host, port):
    err = None
    for _ in range(2):  # thử lại 1 lần để tránh báo nhầm
        try:
            socket.create_connection((host, port), timeout=5).close()
            return None
        except Exception as e:
            err = e
    return str(err)

try:
    state = json.load(open(STATE_FILE))
except Exception:
    state = {}

new_state = {}
for t in targets:
    host, port = t.rsplit(":", 1)
    key = hashlib.sha256(t.encode()).hexdigest()[:16]  # không lưu IP thật
    was_down = state.get(key, False)
    err = check(host, int(port))
    is_down = err is not None

    if is_down and not was_down:
        send(f"❌ {host}:{port} MẤT KẾT NỐI\nLỗi: {err}")
    elif not is_down and was_down:
        send(f"✅ {host}:{port} đã thông lại")

    new_state[key] = is_down

json.dump(new_state, open(STATE_FILE, "w"))
