"""Black-box test of the shipping Mac executable, with an isolated music library."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave


def run(*args, data=None, ok=True):
    result = subprocess.run([exe, *args], env=env, input=data, capture_output=True, text=True, timeout=140)
    assert (result.returncode == 0) == ok, (args, result.stderr, result.stdout[:120])
    return result.stdout if ok else result.stderr


def rpc(*calls):
    messages = [dict(jsonrpc="2.0", method=method, id=n, params=params)
                for n, (method, params) in enumerate(calls)]
    raw = run("mcp", data="".join(json.dumps(m)+"\n" for m in messages))
    rows = list(map(json.loads, raw.splitlines()))
    assert [r["id"] for r in rows] == list(range(len(messages))), rows
    return [r["result"] for r in rows]


def call(name, fail=False, **kwargs):
    result, = rpc(("tools/call", dict(name=name, arguments=kwargs)))
    assert result["isError"] == fail, result
    return result["content"][0]["text"]


exe = str(Path(sys.argv[1]).resolve())
with tempfile.TemporaryDirectory() as temp:
    home = Path(temp)
    env = dict(os.environ, OVERVOICE_HOME=temp)
    run("starter")
    s = home/"Studio"/"Starter"
    wav = home/"test.wav"
    run("export", s, wav)
    with wave.open(str(wav)) as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()) == (2, 3, 48000, 816000)
        assert any(f.readframes(48000))
    assert (s/"song.mid").read_bytes().startswith(b"MThd")
    init, tools = rpc(("initialize", {}), ("tools/list", {}))
    assert init["serverInfo"]["name"] == "overvoice-studio"
    assert {t["name"] for t in tools["tools"]} >= {"notes", "mixer", "write_song", "songs", "print_mix"}
    assert json.loads(call("songs")) == ["Starter"]
    mixer = json.loads(call("mixer", song="Starter"))
    assert len(mixer["lanes"]) == 13
    assert all(l["source"]["engine"] != "VCSL" for l in mixer["lanes"])
    (home/"Bank").rename(home/"Disabled")
    (home/"Bank").mkdir()
    assert mixer["lanes"][3]["source"]["patch"] == "Opal"
    assert Path(call("print_mix", song="Starter")).read_bytes() == wav.read_bytes()
    assert Path(call("print_mix", song="Starter", solo="Signal")).read_bytes() != wav.read_bytes()
    call("print_mix", song="../Starter", fail=True)
    call("print_mix", song="Starter", solo="Missing", fail=True)
    chart = json.loads(call("notes", song="Starter", bar=1, count=1))
    chart["bars"] = 1
    patch = chart["tracks"][3]
    assert patch["notes"]
    original = patch.pop("instrument")
    assert "error" in json.loads(run("mcp", data=json.dumps(dict(jsonrpc="2.0", method="tools/call", id=6,
        params=dict(name="write_song", arguments=dict(song="Mistake", chart=chart))))+"\n"))
    patch["instrument"] = "Grand"
    call("write_song", song="Mistake", chart=chart, fail=True)
    patch["instrument"] = original
    call("write_song", song="Take", chart=chart, stack={"spread": 99}, fail=True)
    assert not (home/"Studio"/".Take").exists()
    a = Path(call("write_song", song="Take", chart=chart, stack={}, finish={}))
    patch["instrument"] = "Reed"
    b = Path(call("write_song", song="Alternate", chart=chart, stack={}, finish={}))
    changed = [p.name for p in a.glob("*.wav") if p.read_bytes() != (b/p.name).read_bytes()]
    assert changed == ["lane3.wav"], changed
    recipe = (b/"stack.json").read_bytes()
    (b/"stack.json").write_text('{"spread":0.3}')
    assert "Unison settings" in run("export", b, wav, ok=False)
    (b/"stack.json").write_bytes(recipe)
    (a/"chart.json").write_text(json.dumps(chart))
    assert "Patch changed" in run("export", a, wav, ok=False)
    (b/"lane3.wav").write_bytes((a/"lane3.wav").read_bytes())
    assert "Stale" in run("export", b, wav, ok=False)
    for style, bars, bpm in [("House", 4, 128), ("Half", 6, 136), ("Broken", 8, 130)]:
        path = Path(call("write_song", song=style, groove=style, bars=bars, bpm=bpm, finish={}))
        printed = Path(call("print_mix", song=style))
        with wave.open(str(printed)) as w:
            assert w.getnframes() == int(bars * 11520000 / bpm) + 96000
        assert json.loads((path/"chart.json").read_text())["bars"] == bars
        if os.environ.get("OVERVOICE_AUDITIONS"):
            Path(os.environ["OVERVOICE_AUDITIONS"], style+".wav").write_bytes(printed.read_bytes())
        print(style, bars, bpm, printed.stat().st_size)
        import shutil
        shutil.rmtree(path)
    print("PASS • isolated install, WAV, MIDI, MCP, solo, unison, patch routing, stale chart and swapped PCM")
