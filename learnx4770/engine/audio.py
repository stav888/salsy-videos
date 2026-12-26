"""Voiceover with word timings, plus a light synthetic music bed and sound effects."""
import asyncio, json, re, subprocess, sys
from pathlib import Path
import numpy as np
import edge_tts

D = Path(__file__).resolve().parent
VID = sys.argv[1]
OUT = D / "build" / VID; OUT.mkdir(parents=True, exist_ok=True)
CONT = [v for v in json.load(open(D/"content.json",encoding="utf-8")) if v["id"]==VID][0]
RATE, SR = "+9%", 48000
# "|" splits headline phrases, *word* is a red accent word
LINES = [l["t"] for l in CONT["lines"]]
GAP, LEAD, TAIL = 0.22, 0.15, 1.6
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())

SEM = asyncio.Semaphore(3)
async def say(i, text):
    async with SEM:
        for n in range(4):
            try: return await say1(i, text)
            except edge_tts.exceptions.NoAudioReceived:
                if n == 3: raise
                await asyncio.sleep(1+n)

async def say1(i, text):
    audio, words = b"", []
    async for c in edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary").stream():
        if c["type"] == "audio": audio += c["data"]
        elif c["type"] == "WordBoundary": words.append((c["text"], c["offset"]/1e7, c["duration"]/1e7))
    (OUT / f"l{i}.mp3").write_bytes(audio)
    raw = subprocess.run(["ffmpeg","-v","error","-i",str(OUT/f"l{i}.mp3"),"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw, np.float32).copy(), words

# The resolved visual style determines the presenter, even on manual overrides.
styles = ("mint", "midnight", "apricot")
number = int(VID.split("-")[0])
style = CONT.get("style", styles[(number - 16) % len(styles)] if number >= 16 else "classic")
presenter_voices = {
    "mint": "en-US-EmmaNeural",
    "midnight": "en-US-AndrewNeural",
    "apricot": "en-US-AndrewNeural",
    "classic": "en-US-AndrewNeural",
}
if style not in presenter_voices:
    raise ValueError("Unknown LearnX style: " + style)
VOICE = presenter_voices[style]


def classic(n):
    dur = n / SR
    # music bed: soft chords, quiet pulse
    t = np.arange(n)/SR; m = np.zeros(n)
    beat = 60/96
    chords = [(220,261.6,329.6),(174.6,220,261.6),(130.8*2,329.6,392),(196,246.9,293.7)]
    for c in range(int(dur/(beat*4))+1):
        s, e = int(c*beat*4*SR), min(n, int((c+1)*beat*4*SR))
        if s >= n: break
        tt = np.arange(e-s)/SR; w = np.minimum(1, tt/.2)*np.minimum(1, (tt[-1]-tt)/.3)
        m[s:e] += sum(np.sin(2*np.pi*f*tt)+.3*np.sin(4*np.pi*f*tt) for f in chords[c%4])*w*.035
    for b in range(int(dur/beat)):
        s = int(b*beat*SR); tt = np.arange(min(int(.18*SR), n-s))/SR
        m[s:s+len(tt)] += np.sin(2*np.pi*(52*tt+3*(1-np.exp(-tt*40))))*np.exp(-tt*22)*.13
        s2 = int((b+.5)*beat*SR); q = min(int(.03*SR), n-s2)
        if q > 0: m[s2:s2+q] += np.random.default_rng(b).normal(0,.02,q)*np.exp(-np.arange(q)/SR*150)
    return m


def music(n, style):
    if style == "classic":
        return classic(n)
    # Quiet, original instrumental beds. Durations and offsets are in beats.
    # Different pulse, chord colours, articulation and percussion in each cue.
    bpm, roots, offsets = {
        "mint": (108, (62, 57, 60, 55), (0, .75, 1.5, 2.75, 3.5)),
        "midnight": (82, (55, 59, 57, 60), (0, 1.66, 3)),
        "apricot": (122, (60, 65, 62, 67), (0, .5, 1.5, 2, 2.5, 3.5)),
    }[style]
    beat = 60 / bpm
    out = np.zeros(n)
    rng = np.random.default_rng(bpm)

    def hit(at, length, key, gain, sound):
        a = round(at * beat * SR)
        if a >= n:
            return
        t = np.arange(min(n-a, round(length*beat*SR))) / SR
        phase = 2*np.pi*440*2**((key-69)/12)*t
        attack, decay = .008, 4
        if sound == "wood":
            wave = np.sin(phase) + .32*np.sin(3.97*phase)*np.exp(-28*t)
            attack, decay = .003, 10
        elif sound == "keys":
            wave = np.sin(phase + .5*np.sin(2*phase)*np.exp(-4*t)) + .19*np.sin(phase*1.006)
            attack, decay = .026, 1.65
        elif sound == "pluck":
            wave = np.sin(phase)+.42*np.sin(phase*2)+.2*np.sin(phase*3)
            attack, decay = .004, 14
        elif sound == "brush":
            wave = np.diff(rng.normal(size=len(t)+1))
            attack, decay = .003, 42
        elif sound == "kick":
            wave = np.sin(phase+6*(1-np.exp(-48*t)))
            attack, decay = .002, 20
        else:
            wave = np.sin(phase)+.15*np.sin(2*phase)
        env = np.minimum(t/attack, 1)*np.exp(-decay*t)*np.minimum(1, (t[-1]-t)/.035)
        out[a:a+len(t)] += gain*env*wave

    for bar in range(int(n/SR/(beat*4))+1):
        start = 4*bar
        root = roots[bar % len(roots)]
        third = 3 if root in (57, 59, 62) else 4
        hit(start, 2, root-24, .08, "bass")
        if style == "midnight":
            for step in (0, 2.66):
                for note in (0, third, 7, 10 if third == 3 else 11):
                    hit(start+step, 2.4, root+note, .025, "keys")
            for step in (1, 3):
                hit(start+step, .3, 0, .016, "brush")
        else:
            hit(start+2.5, 1, root-17, .055, "bass")
            for step in ((0, 2) if style == "mint" else (0, 1, 2, 3)):
                hit(start+step, .4, 34, .085, "kick")
                hit(start+step+.5, .18, 0, .016, "brush")
        for j, step in enumerate(offsets):
            tone = (7, 12, third, 7, 14, 12)[(j+bar)%6]
            hit(start+step, .85, root+tone, .052,
                {"mint":"wood", "midnight":"keys", "apricot":"pluck"}[style])
    out *= min(2, .034/max(1e-8, np.sqrt(np.mean(out**2))))
    fade = min(n, int(.38*SR))
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


async def main():
    print("presenter", style, "voice", VOICE)
    res = await asyncio.gather(*(say(i, l.replace("*","").replace("|"," ")) for i, l in enumerate(LINES)))
    pos, voice, lines, missed = LEAD, [np.zeros(int(LEAD*SR), np.float32)], [], 0
    for src, (pcm, wb) in zip(LINES, res):
        loud = np.flatnonzero(np.abs(pcm) > 0.004)
        a, b = max(0, loud[0]-int(.03*SR)), min(len(pcm), loud[-1]+int(.08*SR))
        pcm, off = pcm[a:b], a/SR
        k, phrases = 0, []
        for ph in src.split("|"):
            ws, accent = [], False
            for tok in ph.split():
                if tok.startswith("*"): accent = True
                t = None
                for j in range(k, min(k+4, len(wb))):
                    if norm(wb[j][0]) and (norm(wb[j][0]).startswith(norm(tok)) or norm(tok).startswith(norm(wb[j][0]))):
                        t, k = wb[j][1], j+1; break
                if t is None: missed += 1; t = wb[min(k, len(wb)-1)][1]
                ws.append({"w": tok.replace("*",""), "a": accent, "t": round(pos+t-off, 3)})
                if tok.endswith("*"): accent = False
            phrases.append(ws)
        lines.append({"s": round(pos,3), "e": round(pos+len(pcm)/SR,3), "p": phrases})
        voice += [pcm, np.zeros(int(GAP*SR), np.float32)]
        pos += len(pcm)/SR + GAP
    voice.append(np.zeros(int(TAIL*SR), np.float32))
    v = np.concatenate(voice); v *= 0.85/np.abs(v).max()
    n = len(v); dur = n/SR
    # mouth opening envelope, 100 values per second
    hop = SR//100
    env = np.sqrt(np.array([np.mean(v[i:i+hop*3]**2) for i in range(0, n, hop)]))
    env = np.clip(env/np.percentile(env[env>.01], 88), 0, 1)
    m = music(n, style)
    duck = np.convolve(np.repeat(env, hop)[:n] if len(env)*hop>=n else np.pad(np.repeat(env,hop),(0,n-len(env)*hop)), np.ones(4800)/4800, "same")
    mix = v + m*(1-.45*np.clip(duck,0,1))
    def pop(at, f=620, g=.16):
        s = int(at*SR); tt = np.arange(int(.09*SR))/SR
        if s+len(tt) < n: mix[s:s+len(tt)] += np.sin(2*np.pi*(f*tt+900*tt**2))*np.exp(-tt*48)*g
    for i, l in enumerate(lines): pop(max(0,l["s"]-.05))
    mix = np.clip(mix/np.abs(mix).max()*.93, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-af","loudnorm=I=-15:TP=-1.5:LRA=9","-ar","48000",str(OUT/"mix.wav")],input=mix.tobytes(),check=True)
    # Only label the mix after FFmpeg has finished successfully.
    timing = json.dumps({"style": style, "voice": VOICE, "dur": dur,
                         "cards": [l["card"] for l in CONT["lines"]], "lines": lines,
                         "env": [round(float(x), 2) for x in env]})
    (OUT/"timing.json").write_text(timing)
    (OUT/"timing.js").write_text("window.T="+timing)
    print("duration", round(dur,2), "unmatched words", missed)
    for l in lines: print(l["s"], l["e"], " / ".join(" ".join(f'{w["w"]}@{w["t"]}' for w in p) for p in l["p"]))
if __name__ == "__main__":
    if "--cover-preview" in sys.argv:
        # One silent presenter and the actual score. No paid or remote voice call.
        title = LINES[0].split("|")[0].replace("*", "").split()
        if not CONT["lines"][0]["card"].get("cover"):
            raise ValueError("Cover preview requires a title card")
        preview = {"style": style, "dur": 4, "cards": [CONT["lines"][0]["card"]],
                   "lines": [{"s": 0, "e": 4, "p": [[{"w": w, "t": 0} for w in title]]}],
                   "env": [0]}
        target = OUT / "preview"
        target.mkdir(exist_ok=True)
        (target/"timing.json").write_text(json.dumps(preview))
        (target/"timing.js").write_text("window.T="+json.dumps(preview))
        import wave
        with wave.open(str(target/"bed.wav"), "wb") as wav:
            wav.setparams((1, 2, SR, 0, "NONE", ""))
            wav.writeframes((music(4*SR, style)*32767).clip(-32767,32767).astype("<i2").tobytes())
    else:
        asyncio.run(main())
