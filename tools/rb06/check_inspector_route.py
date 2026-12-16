"""Run generated inspector route/bridge with local HTTP and stub CLI.
This is independent of the full Studio/SQLite acceptance suite.
"""
from contextlib import nullcontext
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import sqlite3
import sys
import threading
from typing import Any
import urllib.error
import urllib.parse
import urllib.request

SESSION_RE = re.compile(r"^[A-Za-z0-9_-]{32,64}$")
class EngineError(RuntimeError):
    pass


def extract(source, start, end):
    i = source.index(start)
    return source[i:source.index(end, i+len(start))]


def probe(stage):
    portal = (stage / "tools/nexus-studio/app.py").read_text(encoding="utf-8")
    bridge_source = (stage / "tools/nexus-studio/rm09_bridge.py").read_text(encoding="utf-8")
    route = extract(portal, '        if path.startswith("/api/v1/a01/sessions/") and path.endswith("/inspector"):', '        if path.startswith("/api/v1/a01/sessions/"):')
    bridge = extract(bridge_source, "    def a01_inspect(", "    def a01_action(")
    ns = dict(globals())
    exec(compile("class Bridge:\n" + bridge, "<generated bridge>", "exec"), ns)
    b = ns["Bridge"]()
    calls = []
    sid = "a"*40
    valid = {"status":"verified","namespace":"a01","revision":1,"campaign_write":False,
             "summary":{"knowledge":["fixture"]},"events":[]}
    reply = {"status":"ok","inspector":valid}
    def cli(*args):
        calls.append(args)
        return reply
    b.call = cli

    class App:
        bridge = b
        def session_lock(self, _sid):
            return nullcontext()
        def a01_session_row(self, value):
            return value == sid

    class Handler(BaseHTTPRequestHandler):
        app = App()
        def log_message(self, *_args):
            pass
        def send_json(self, status, payload):
            self.send_response(status)
            self.send_header("Content-Type","application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())

    # Authentication is outside this extracted block; full portal suite covers it.
    exec(compile("def do_GET(self):\n    path=urllib.parse.urlsplit(self.path).path\n    if True:\n"+route+"    self.send_json(404,{})\n", "<generated route>", "exec"), ns)
    Handler.do_GET = ns["do_GET"]
    server = ThreadingHTTPServer(("127.0.0.1",0),Handler)
    thread = threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}/api/v1/a01/sessions/"
    def get(s=sid,q="revision=1",path="/inspector"):
        try:
            with urllib.request.urlopen(url+s+path+"?"+q,timeout=3) as r:
                return r.status,json.load(r)
        except urllib.error.HTTPError as e:
            return e.code,json.load(e)
    checks = {}
    try:
        status,data = get()
        checks["valid_get"] = status==200 and data["session_id"]==sid and data["inspector"]==valid and calls[-1]==(sid,"a01-inspect","--revision","1")
        before = len(calls)
        for name,q in (("duplicate","revision=1&revision=2"),("negative","revision=-1"),
                       ("no_revision",""),("path_injection","revision=1&path=evil"),
                       ("long","revision=1234567890123"),("blank","revision=")):
            checks[name] = get(q=q)[0]==400
        checks["unknown_session"] = get("b"*40)[0]==404
        checks["bad_session_id"] = get("short")[0]==404
        checks["malformed_route"] = get(path="/bad/inspector")[0]==404
        checks["no_cli_on_invalid"] = len(calls)==before
        for name,v in (("wrong_revision",{**valid,"revision":2}),
                       ("wrong_namespace",{**valid,"namespace":"a20_quest"}),
                       ("campaign_true",{**valid,"campaign_write":True}),("invalid_type",None)):
            reply = {"status":"ok","inspector":v}
            status,data = get()
            checks[name] = status==200 and data["inspector"]["status"]=="unconfirmed" and data["inspector"]["summary"] is None
        reply = {"status":"rejected","inspector":{"status":"unconfirmed","summary":None,"events":[]}}
        checks["unconfirmed_passthrough"] = get()[1]["inspector"]==reply["inspector"]
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=3)
    return checks


if __name__ == "__main__":
    result = probe(Path(sys.argv[1]))
    print(json.dumps({"passed":sum(result.values()),"total":len(result),"checks":result},indent=2))
    raise SystemExit(0 if all(result.values()) else 1)
