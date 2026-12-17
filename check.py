import os, json, socket, hashlib, urllib.request, urllib.parse

token = os.environ["TG_TOKEN"]
chat_id = os.environ["TG_CHAT_ID"]
STATE_FILE = "state.json"

# Đọc danh sách: "Tên | IP:port" mỗi dòng
targets = []
for line in os.environ["TARGETS"].splitlines():
    line = line.strip()
    if not line:
        continue
    if "|" in line:
        name, addr = [x.strip() for x in line.split("|", 1)]
    else:
        name, addr = line, line
    host, port = addr.rsplit(":", 1)
    targets.append((name, host, int(port), addr))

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
for name, host, port, addr in targets:
    key = hashlib.sha256(addr.encode()).hexdigest()[:16]
    was_down = state.get(key, False)
    err = check(host, port)
    is_down = err is not None

    if is_down and not was_down:
        send(f"❌ {name} MẤT KẾT NỐI\n({addr})\nLỗi: {err}")
    elif not is_down and was_down:
        send(f"✅ {name} đã thông lại\n({addr})")

    new_state[key] = is_down

json.dump(new_state, open(STATE_FILE, "w"))
