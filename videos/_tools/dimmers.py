"""The Dimmers, painted edition: painted living shots (dimmers_art + art_motion) under the same story events, HUD and cards.

build(root, part, lang) writes compositions/frames; clips(root, part, lang) lists the art_motion jobs with exact lengths.
Stills live in videos/dimmers-art/*.jpg, clips are made per project in assets/shots/ (not in git, rebuilt by pipeline_dimmers.sh).
"""
import copy, json, os, re, sys

sys.path.insert(0, "/home/user/-/videos/_tools")
import longnight_ru
from dimmers_art import SHOTS
from dimmers_move import MOVE
from hf import Project, pop, shake
from longnight_eps import EPS

ART = "/home/user/-/videos/dimmers-art"
BUBBLE = {(4, 9, 0): (400, 1230), (5, 4, 0): (250, 1200)}  # (part, frame, bubble): a place that leaves Ruth's face free in the moving shot
ANIM = os.environ.get("ANIM", "/home/user/wan/clips")
W, H = 1080, 1920
GOLD, RED = "#FFC83D", "#FF3B30"
GLOW = {"warm": "255,170,70", "red": "255,40,30", "white": "225,238,255", "green": "60,242,160", "fire": "255,120,30", "gold": "255,205,110"}
CSS = f"""
.shot{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover;}}
.top{{position:absolute;left:0;right:0;top:0;height:420px;background:linear-gradient(rgba(3,5,10,.78),rgba(3,5,10,0));}}
.low{{position:absolute;left:0;right:0;bottom:0;height:620px;background:linear-gradient(rgba(3,5,10,0),rgba(3,5,10,.82));}}
.night{{position:absolute;inset:0;background:#020308;opacity:0;}}
.hole{{position:absolute;inset:-900px;background:radial-gradient(circle at 50% 48%,rgba(2,3,8,0) 0,rgba(2,3,8,0) 30%,rgba(2,3,8,.75) 42%,rgba(2,3,8,.97) 52%);}}
.glow{{position:absolute;inset:-200px;opacity:0;mix-blend-mode:screen;}}
.loc{{position:absolute;left:0;right:0;top:74px;text-align:center;font-weight:800;font-size:30px;letter-spacing:.24em;color:#C9D2E0;text-transform:uppercase;text-shadow:0 2px 10px #000;}}
.row{{position:absolute;left:0;right:0;top:128px;display:flex;justify-content:center;gap:14px;}}
.ctr{{padding:10px 18px;border-radius:8px;background:rgba(6,9,16,.72);border-bottom:4px solid {GOLD};font-weight:900;font-size:28px;letter-spacing:.06em;color:#F2F4F8;white-space:nowrap;}}
.ctr b{{color:{GOLD};}}
.tag{{position:absolute;left:50%;padding:14px 28px;border-radius:8px;font-weight:900;font-size:42px;letter-spacing:.03em;text-transform:uppercase;color:#fff;background:{RED};white-space:nowrap;box-shadow:0 10px 40px rgba(0,0,0,.6);}}
.tag.gold{{background:{GOLD};color:#14100a;}} .tag.white{{background:#F2F4F8;color:#10131a;}} .tag.green{{background:#3CF2A0;color:#04210f;}}
.card{{position:absolute;left:60px;right:60px;text-align:center;font-weight:900;font-size:92px;line-height:1.04;color:#fff;text-transform:uppercase;text-shadow:0 6px 40px #000,0 0 90px rgba(0,0,0,.9);}}
.card em{{font-style:normal;color:{GOLD};}} .card i{{font-style:normal;color:{RED};}}
.bub{{position:absolute;padding:16px 30px;border-radius:30px;background:#fff;font-weight:900;font-size:50px;color:#111;text-transform:uppercase;white-space:nowrap;box-shadow:0 12px 50px rgba(0,0,0,.6);}}
.items{{position:absolute;left:110px;right:110px;top:560px;display:flex;flex-direction:column;gap:22px;}}
.items div{{padding:24px 34px;border-radius:10px;background:rgba(6,9,16,.8);border-left:10px solid {GOLD};font-weight:900;font-size:54px;color:#F2F4F8;text-transform:uppercase;}}
.big{{position:absolute;left:0;right:0;top:620px;text-align:center;font-weight:900;font-size:300px;line-height:1;color:{RED};text-shadow:0 10px 60px #000;}}
.big small{{display:block;font-size:64px;letter-spacing:.1em;color:#F2F4F8;}}
"""


def project(root, n, lang):
    if lang == "ru":
        P = longnight_ru.RuProject(root, n)
        return P, *longnight_ru.eps(n), longnight_ru.LABELS, longnight_ru.WORDS
    return (Project(root), *copy.deepcopy(EPS[n]), {}, {})


def at(P, n, w):
    return P.cue(n, w) if isinstance(w, str) and w else float(w)


def spans(P, part, n):
    """[(name, start, length, look, seed)] of the shots in a frame"""
    shots, d = SHOTS[part][n - 1], P.dur(n)
    t = [0.0] + [min(max(at(P, n, s[1]), .8), d - .8) for s in shots[1:]]
    return [(f"p{part}f{n:02d}{'ab'[k]}", t[k], (t[k + 1] if k + 1 < len(t) else d) - t[k], s[2].split()[0], part * 1000 + n * 10 + k)
            for k, s in enumerate(shots)]


def clips(root, part, lang):
    P, out = project(root, part, lang)[0], []
    for n in P.frames:
        for name, _, length, look, seed in spans(P, part, n):
            j = {"img": f"{ART}/{name}.jpg", "out": f"{root}/assets/shots/{name}.mp4", "dur": round(length + .7, 2), "look": look, "seed": seed}
            if os.path.exists(f"{ANIM}/{name}.mp4"):  # the moving picture from animate.py; without it the still gets a parallax
                j.update(anim=f"{ANIM}/{name}.mp4", kind=MOVE[name][0])
            out.append(j)
    return out


def burst(p, t, colour, peak=.75, rest=.22, d=.9):
    g = f"radial-gradient(circle at 50% 46%,rgba({GLOW[colour]},.95),rgba({GLOW[colour]},.35) 45%,rgba({GLOW[colour]},0) 75%)"
    return [f'tl.set("#{p}-glow",{{background:"{g}"}},{t:.2f});', f'tl.fromTo("#{p}-glow",{{opacity:0}},{{opacity:{peak},duration:.09}},{t:.2f});',
            f'tl.to("#{p}-glow",{{opacity:{rest},duration:{d}}},{t + .1:.2f});']


def flicker(p, t, times=6, depth=.7):
    return [f'tl.to("#{p}-night",{{opacity:{depth if i % 2 == 0 else (.0 if i < times - 1 else .0)},duration:.06}},{t + i * .09:.2f});' for i in range(times)]


def action(p, d, t, act, arg):
    night = lambda o, s: [f'tl.to("#{p}-night",{{opacity:{o},duration:{s}}},{t:.2f});']
    close = lambda s, dur: [f'tl.to("#{p}-hole",{{scale:{s},opacity:1,duration:{dur},ease:"power2.in"}},{t:.2f});']
    if act in ("flicker", "hl_dim"):
        return flicker(p, t, 6 if act == "flicker" else 8)
    if act == "bend":
        return flicker(p, t, 4, .45)
    if act in ("shrink", "beam_dim"):
        return close(.62 if act == "beam_dim" else max(.5, (arg or .6) + .05), 1.6)
    if act == "lean":
        return close(.78, 1.4)
    if act == "darkout":
        return [f'tl.to("#{p}-night",{{opacity:.93,duration:.12}},{t:.2f});']
    if act == "candle_out":
        return night(.62, .3)
    if act == "sun_set":
        return night(.55, max(1.2, d - t - .4))
    if act == "town_out":
        return [f'tl.to("#{p}-night",{{opacity:{.13 * (i + 1):.2f},duration:.05}},{t + i * .35:.2f});' for i in range(6) if t + i * .35 < d - .1]
    if act == "flare":
        return burst(p, t, "red") + [shake(f"#{p}-cam", t, 16)]
    if act in ("fire", "wall_split"):
        return burst(p, t, "fire" if act == "fire" else "red") + [shake(f"#{p}-cam", t, 12)]
    if act in ("white", "grow"):
        return burst(p, t, "white" if act == "white" else "warm", .8 if act == "white" else .45, .1)
    if act == "retreat":
        return burst(p, t, "warm", .35, .1) + [f'tl.to("#{p}-hole",{{scale:1.7,duration:.35,ease:"power3.out"}},{t:.2f});']
    if act == "burn":
        return burst(p, t, "gold", .85, .35, 1.6)
    if act == "show":
        return burst(p, t, dict(au="green", sl="gold").get(arg, "white"), .5, .12, 1.4)
    if act in ("shake", "step"):
        return [shake(f"#{p}-cam", t, 7 if act == "step" else arg or 14)]
    if act == "counter":
        k, v = arg
        return [f'tl.to("#{p}-cv-{k}",{{color:"{RED}",duration:.05}},{t:.2f});', f'tl.set("#{p}-cv-{k}",{{textContent:"{v}"}},{t:.2f});',
                f'tl.fromTo("#{p}-c-{k}",{{scale:1.45}},{{scale:1,duration:.5,ease:"back.out(3)"}},{t:.2f});']
    if act == "pop" and arg and arg.startswith("it-"):
        return [f'tl.fromTo("#{p}-{arg}",{{x:-90,opacity:0}},{{x:0,opacity:1,duration:.35,ease:"power3.out"}},{t:.2f});']
    if act == "pop" and arg in ("g", "w"):
        return [pop(f"#{p}-big", t)]
    return []  # moves of the old drawn props: the painted shot already shows them


def build(root, part, lang):
    P, base, frames, labels, words = project(root, part, lang)
    for n, f in enumerate(frames, 1):
        p, d, js, hud, vids = f"f{n:02d}", P.dur(n), [], [], []
        for k, (name, t0, length, _, _) in enumerate(spans(P, part, n)):
            vids.append(f'<video id="{p}-v{k}" class="shot clip" src="assets/shots/{name}.mp4" muted playsinline data-start="{t0:.2f}" data-duration="{length:.2f}" data-track-index="{2 + k}"></video>')
            if k:
                js += flicker(p, t0 - .06, 2, .5)
        hole = any(e[1] in ("shrink", "beam_dim", "lean", "retreat") for e in f.get("ev", []))
        cam = (f'<div id="{p}-cam" style="position:absolute;inset:0">{"".join(vids)}<div class="glow" id="{p}-glow"></div>'
               + (f'<div class="hole" id="{p}-hole" style="opacity:0;transform:scale(1.5)"></div>' if hole else "") + f'<div class="night" id="{p}-night"></div></div><div class="top"></div><div class="low"></div>')
        if hole:
            js.append(f'tl.set("#{p}-hole",{{scale:1.5,opacity:0}},0);')
        if f.get("loc"):
            hud.append(f'<div class="loc">{f["loc"]}</div>')
        ctr = {**base, **f.get("counters", {})}
        if ctr and not f.get("nohud"):
            small = ' style="transform:scale(.8)"' if labels and len(ctr) >= 5 else ""
            hud.append(f'<div class="row"{small}>' + "".join(f'<div class="ctr" id="{p}-c-{k}">{labels.get(k, k)} <b id="{p}-cv-{k}">{v}</b></div>' for k, v in ctr.items()) + "</div>")
        for kind, _, _, _, o in f.get("props", []):
            if kind == "items":
                hud.append('<div class="items">' + "".join(f'<div id="{p}-it-{i}">{x}</div>' for i, x in enumerate(o["items"])) + "</div>")
            if kind == "gauge":
                hud.append(f'<div class="big" id="{p}-big"><small>{words.get("FUEL", "FUEL")}</small>{o["v"]}</div>')
            if kind == "watch":
                hud.append(f'<div class="big" id="{p}-big" style="color:{GOLD}"><small>{words.get("JAN", "JAN")}</small>21</div>')
        for i, (text, w, col) in enumerate(f.get("tags", [])):
            hud.append(f'<div class="tag {col}" id="{p}-tag{i}" style="top:{240 + i * 104}px">{text}</div>')
            js.append(f'tl.fromTo("#{p}-tag{i}",{{scale:.4,opacity:0,xPercent:-50,x:0}},{{scale:1,opacity:1,xPercent:-50,duration:.35,ease:"back.out(2.5)"}},{at(P, n, w):.2f});')
        if f.get("card"):
            text, w, top = (*f["card"], 600)[:3]
            hud.append(f'<div class="card" id="{p}-card" style="top:{top}px">{text}</div>')
            js += [f'tl.fromTo("#{p}-card",{{scale:1.5,opacity:0}},{{scale:1,opacity:1,duration:.28,ease:"power4.in"}},{at(P, n, w):.2f});', shake(f"#{p}-cam", at(P, n, w) + .28, 14)]
        for i, (text, x, y, w) in enumerate(f.get("bubbles", [])):
            x, y = BUBBLE.get((part, n, i), (x, y))
            hud.append(f'<div class="bub" id="{p}-b{i}" style="left:{min(x, 620)}px;top:{y}px">{text}</div>')
            js.append(pop(f"#{p}-b{i}", at(P, n, w)))
        for ev in f.get("ev", []):
            js += action(p, d, at(P, n, ev[0]), ev[1], ev[2] if len(ev) > 2 else None)
        P.write(n, CSS, cam + "".join(hud), js)
    return len(frames)


if __name__ == "__main__":
    cmd, root, part, lang = sys.argv[1], os.path.abspath(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    if cmd == "clips":
        os.makedirs(f"{root}/assets/shots", exist_ok=True)
        json.dump(clips(root, part, lang), open(f"{root}/assets/shots/jobs.json", "w"), indent=1)
    else:
        print("ok", build(root, part, lang))
