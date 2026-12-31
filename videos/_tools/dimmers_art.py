"""Painted shots for 'The Dimmers': SHOTS[part][frame] = [(prompt, start cue or 0, look), ...]; one or two shots a frame.

look: snow | ember | dust | none  (what floats in the air), plus "day" for the shots that are not at night
dimmers_art.py jobs <out.json> writes the job list for the painter.
"""
import json, sys

COLE = "bearded man in green parka with fur hood"
RUTH = "elderly woman with gray hair bun, round glasses, red coat"
BEAR = "gray husky dog"
DIM = "skinny black alien silhouettes, stick thin bodies, small round blank heads, very long arms reaching the ground"
ONE = "one skinny black alien silhouette, stick thin body, small round blank head, very long arms"
STYLE = "dark graphic novel illustration, ink, bold shadows, cinematic lighting, night"
DAY = "dark graphic novel illustration, ink, bold shadows, cinematic lighting"

SHOTS = {
1: [
    [(f"close up of {COLE} holding a glowing oil lantern, afraid, looking aside, snowy dark forest behind", 0, "snow"),
     (f"{DIM} standing between dark snowy pine trees, seen from far, faint warm light on snow", "dark", "snow")],
    [("tiny log cabin in vast snowy mountains of Alaska, sun setting behind peaks, purple and orange sky", 0, "snow day")],
    [(f"{COLE} sitting by a glowing wood stove in a log cabin, {BEAR} lying at his feet", 0, "ember")],
    [("old radio with glowing green dial on a wooden table, oil lantern, dark log cabin interior", 0, "dust")],
    [(f"{BEAR} seen from behind, sitting stiff in front of a black frosted window, staring out into the night, ears up, dark log cabin, faint firelight", 0, "dust")],
    [(f"back view of {COLE} with glowing lantern on a cabin porch, empty snow field, black forest", 0, "snow")],
    [("extreme close up of an old oil lantern in a gloved hand, flame bending sideways, black background", 0, "snow")],
    [(f"{DIM}, standing in a row at the edge of orange firelight on snow, black pine forest", 0, "snow")],
    [(f"{COLE} with {BEAR} on snowy porch, lantern light", 0, "snow"),
     (f"{COLE} firing a flare gun, bright red light floods snowy yard, red smoke, sparks", "fires", "ember")],
    [(f"{DIM} recoiling from bright red light, snowy yard, red smoke", 0, "snow")],
    [("long thin footprints in snow circling a log cabin, view from above, dim blue light", 0, "snow")],
    [("glowing oil lantern standing alone on snow, circle of warm light, black darkness around", 0, "snow")]],
2: [
    [("close up of a hand holding a burning match, small orange flame, black background", 0, "dust")],
    [("wooden table with matches, oil can, red flares, batteries, lantern light, view from above", 0, "dust")],
    [("lonely small snowy cabin in dark pine forest, no light in windows, cold blue moonlight", 0, "snow")],
    [(f"{COLE} with headlamp walking a snowy forest trail, {BEAR} walking ahead, white light beam", 0, "snow")],
    [(f"{COLE} touching his fading headlamp, worried face, dark snowy forest", 0, "snow")],
    [("light bulb dying, black smoke swallowing the glow, black background", 0, "dust")],
    [("dark cabin window at night seen from outside, tiny warm candle glow inside, snow", 0, "snow"),
     (f"{RUTH} sitting on the floor inside a circle of candles, dark cabin room", "circle", "ember")],
    [(f"close up portrait of one {RUTH}, whispering, scared, candle light, black window behind", 0, "ember")],
    [("four half burned candles on wooden floor, dark room, close up", 0, "ember")],
    [(f"{BEAR} whining, ears down, candles on floor, tall black shadow in dark corner", 0, "ember")],
    [("one candle flame bending sideways, dark room, thin black shadow hand reaching to it", 0, "ember"),
     ("extinguished candle with rising smoke, darkness, black shadow hand", "out", "dust")]],
3: [
    [(f"{ONE}, glowing eyes, stepping out of the darkest corner of a log cabin room, one candle on the floor", 0, "dust")],
    [(f"{COLE} setting curtains on fire, bright flames, dark cabin interior", 0, "ember")],
    [(f"{ONE}, screaming, dissolving in roaring flames, dark cabin interior", 0, "ember")],
    [("roaring fire flames, sparks, black background", 0, "ember")],
    [(f"one {RUTH}, determined face, putting on a coat, burning torch light, dark log cabin", 0, "ember")],
    [(f"{COLE} with burning torch and {RUTH} walking a snowy forest trail, {BEAR} running ahead", 0, "snow")],
    [(f"small {COLE} with torch facing a huge wall of black darkness across snowy forest trail", 0, "snow")],
    [("bright red flare flying into a wall of black smoke, splitting it open, snowy forest, sparks", 0, "ember"),
     (f"{COLE} running toward viewer through red light and black smoke, snowy forest", "run", "snow")],
    [("log cabin in snow lit by bright white floodlights, generator, black forest behind", 0, "snow")],
    [(f"close up of {RUTH} laughing with relief, white light, snowy yard", 0, "snow"),
     ("old yellow generator in snow leaking gasoline, dark drops, close up", "gasoline", "snow")],
    [("old red metal fuel canister on snow, last drop of fuel falling from the spout, weak lantern light, close up", 0, "snow")]],
4: [
    [("log cabin covered in deep snow, lit by white floodlights, snowy clearing, endless black snowy pine forest around, winter, high angle view", 0, "snow")],
    [(f"{COLE} leaning to an old radio with green dial, listening, lantern light, dark cabin", 0, "dust")],
    [("snowmobile with one bright headlight in black snowy forest, front view", 0, "snow")],
    [(f"{BEAR} sitting in a wooden sled with a glowing lantern and boxes, snowy yard, cabin behind", 0, "snow")],
    [("narrow snowy trail disappearing into pitch black forest", 0, "snow")],
    [(f"{COLE} driving snowmobile between dense black pine trees, weak headlight", 0, "snow")],
    [(f"{ONE}, sprinting fast through snowy pine forest, side view, motion blur, flying snow", 0, "snow"),
     ("deep footprints in fresh snow beside a trail, dim light, close up", "step", "snow")],
    [("dark silhouette of a stopped snowmobile in black snowy forest, no light, cold blue", 0, "snow")],
    [("gloved hands fumbling with a red flare in darkness, snow, close up", 0, "snow"),
     (f"close up of {RUTH} screaming in darkness, snow", "screams", "snow")],
    [("empty wooden sled in snow, red flare light, dog footprints leading into black forest", 0, "snow")]],
5: [
    [(f"{COLE} running into black forest holding a burning red flare, back view", 0, "snow")],
    [(f"{COLE} standing in a circle of red flare light, black snowy forest around", 0, "ember")],
    [(f"close up of {COLE} listening, head turned, red flare light, black forest", 0, "snow")],
    [(f"one {RUTH}, reaching out her hand, alarmed face, red flare light, snowy forest", 0, "snow")],
    [("vast flat sheet of smooth pale ice between black pine forests, bright moon reflecting on the ice, long winter night, cracks in ice, no open water", 0, "snow")],
    [(f"{DIM}, hiding between dark pine trees behind the edge of bright white moonlit ice, full moon", 0, "snow")],
    [(f"happy {BEAR} sitting on frozen river ice under full moon", 0, "snow")],
    [(f"two people and a dog walking on a frozen river, {DIM} on both dark banks, moonlight", 0, "snow")],
    [("huge bright green aurora borealis over snowy mountains, stars", 0, "snow")],
    [("man in green parka and woman in red coat standing side by side, back view, snow field, huge green aurora in the sky", 0, "snow")],
    [("small town with few warm lights in a dark snowy valley, black fog coming, view from hill", 0, "snow")]],
6: [
    [(f"{COLE} running over snow field toward one distant bright light, back view, dark sky", 0, "snow")],
    [("snowy airstrip hangar with floodlights, group of frightened people in winter coats", 0, "snow")],
    [(f"{DIM}, hundreds of them, standing in the dark on a snowy field around one small barn with glowing windows, seen from above", 0, "snow")],
    [(f"close up of {COLE} thinking, red flare in hand, hangar light", 0, "dust")],
    [(f"one {RUTH}, holding a red fuel canister in both hands, snowy airfield at night, hangar lights behind", 0, "snow"),
     (f"{COLE} holding a burning red flare over his head, snowy runway, red light", "lights", "ember")],
    [("gigantic bonfire explosion on snowy runway, huge orange flames, sparks", 0, "ember"),
     (f"{DIM} screaming in orange firelight, snowy runway", "scream", "ember")],
    [("small dying campfire with weak flame on snow, long thin black shadow arms with claws reaching toward it from the darkness on both sides", 0, "ember")],
    [(f"{BEAR} on four legs barking fiercely into the darkness, side view, low angle, orange firelight behind, snow, night", 0, "ember")],
    [("old wristwatch worn on a man's wrist over a green parka sleeve, macro close up, orange firelight, dark background", 0, "ember")],
    [("thin golden line of first sunrise on snowy horizon, dark blue sky", 0, "snow day")],
    [(f"golden sunrise light hitting snow, {DIM}, burning into ash and sparks", 0, "ember day")],
    [("oil lantern standing on snow in golden sunrise, snowy mountains", 0, "snow day")]],
}

NEG = "daylight, daytime, sun, photo, text, watermark, signature, logo, frame, border, blurry, deformed, extra limbs, extra fingers, bad anatomy, street lamp"


# shots drawn again to sit next to p3f01a, the picture the whole series is matched to: fine ink lines, thin rim light, deep black, muted sepia
FINE = "dark ink graphic novel illustration, fine ink linework, thin rim light, deep black shadows, muted sepia palette, night"
REDO = {
    "p1f02a": "tiny log cabin under huge snowy mountains, last pale light of sunset behind the peaks, long shadows",
    "p1f09b": f"{COLE}, back view, one arm stretched straight up holding a flare gun, bright red flare rising high in the black sky, red smoke, snowy yard",
    "p2f02a": "wooden table with matchbox, candles, old oil lantern and batteries, warm lantern light, dark cabin",
    "p2f08a": f"drawn comic close up of one {RUTH}, whispering, scared, lit from below by a candle, black window behind",
    "p3f10a": f"drawn comic close up of one {RUTH}, laughing with relief, pale floodlight, snowy yard",
    "p4f07a": f"{ONE}, glowing eyes, running between black pine trees in a snowy forest, side view, pale moonlight fog behind",
    "p4f09b": f"drawn comic close up of one {RUTH}, screaming in terror, wide open mouth, darkness, falling snow",
    "p5f04a": f"drawn comic portrait of one {RUTH}, reaching out one hand to stop someone, alarmed, dim red light, black snowy forest",
    "p6f09a": "old wristwatch on a man's wrist, green parka sleeve, warm firelight, black background, close up",
    "p6f06a": "gigantic fireball explosion over an empty snowy field, huge flames and black smoke, sparks, wide shot, nobody",
    "p6f10a": "first sliver of sunrise behind snowy mountains, empty snow field with long shadows, golden light on the ridge, wide shot",
}


def jobs():
    out = {}
    for part, frames in SHOTS.items():
        for i, shots in enumerate(frames, 1):
            for k, (p, _, look) in enumerate(shots):
                day = "day" in look
                j = dict(p=f"{p}, {DAY if day else STYLE}", seed=part * 1000 + i * 10 + k)
                if day:
                    j["neg"] = "photo, text, watermark, signature, logo, frame, border, blurry, deformed, people"
                elif "alien silhouette" in p and not any(who in p for who in (BEAR, RUTH, COLE)):
                    j["neg"] = "clothes, suit, jacket, trousers, shoes, robe, hood, veil, dress, eyes, animal, horns, " + NEG
                name = f"p{part}f{i:02d}{'ab'[k]}"
                if name in REDO:
                    j["p"], j["seed"] = f"{REDO[name]}, {FINE}", j["seed"] + 9000
                out[name] = j
    return out


if __name__ == "__main__":
    J = jobs()
    json.dump(J, open(sys.argv[2], "w"), indent=1)
    print(len(J), "shots")
