"""What moves in every painted shot of 'The Dimmers': MOVE[shot] = (kind, action).

kind  act   a character plays the scene once, stretched over the shot
      loop  fire, snow, smoke, light: a short clip that repeats without a visible seam
dimmers_move.py <out_dir> <durations.json> <jobs.json> [shot ...] writes the job list for animate.py.
"""
import json, os, sys

HEAD = "Hand-drawn 2D animated film, dark ink graphic novel style, thin rim light. "
TAIL = " Smooth full character animation, static camera."
COLE, RUTH, BEAR = "a bearded man in a green parka", "an elderly woman with glasses, a grey hair bun and a red coat", "a grey husky dog"
DIM, ONE = "Skinny black shadow creatures with very long arms", "A tall skinny black shadow creature with glowing eyes and very long arms"

MOVE = {
"p1f01a": ("act", f"Close up of {COLE} holding up a lantern in a snowy night forest. He turns his head sharply to the side, blinks, his mouth opens in fear and he lifts the lantern higher, its light trembles on his face."),
"p1f01b": ("act", f"{ONE} stands between snowy pines in fog. It slowly tilts its head to one side, lifts both long arms from its body and takes a step towards the viewer."),
"p1f02a": ("loop", "A small log cabin in snowy mountains at sunset. Smoke rises from the chimney, clouds drift over the peaks, the light in the windows flickers, snow blows over the ground."),
"p1f03a": ("act", f"{COLE.capitalize()} sits by a wood stove in a log cabin, {BEAR} at his feet. The man lowers his hand and strokes the dog's head, the dog looks up at him and wags its tail, the fire flickers."),
"p1f04a": ("loop", "An old radio with a glowing green dial on a wooden table beside an oil lantern. The green dial pulses and its needle jumps, the lantern flame flickers, dust floats in the light."),
"p1f05a": ("act", f"{BEAR.capitalize()} seen from behind sits in front of a black window. Its ears twitch and stand up, it stretches its neck to the glass, turns its head and its fur bristles."),
"p1f06a": ("act", f"{COLE.capitalize()} seen from behind walks over a snow field towards the black forest, the lantern swings in his hand, his coat moves in the wind, he leaves footprints."),
"p1f07a": ("loop", "Extreme close up of an old oil lantern. The flame bends sideways as if something pulls it, flutters, stretches long and shivers, the light trembles on the man's face."),
"p1f08a": ("act", f"{DIM} stand in a row at the edge of firelight on snow. They sway, lift their long arms, the first one bends forward and steps closer, the others follow."),
"p1f09a": ("act", f"{COLE.capitalize()} stands on a snowy porch with {BEAR}. The man turns his head and stares into the dark, puts his hand on the dog, the dog stands up and growls, snow falls."),
"p1f09b": ("act", f"{COLE.capitalize()} seen from behind fires a flare gun up into the sky, red sparks burst from the barrel, bright red light floods the snowy yard, red smoke rolls, his arm jerks back."),
"p1f10a": ("act", f"{DIM} recoil from bright red light on a snowy field. They throw their long arms over their heads, bend backwards and stagger away."),
"p1f11a": ("loop", "Long footprints in the snow lead to a log cabin at night. Wind blows snow over the tracks, the light in the windows flickers, pine branches sway."),
"p1f12a": ("loop", "A glowing oil lantern stands alone on the snow in black darkness. The flame flickers and shrinks, the circle of light breathes, snow falls."),
"p2f01a": ("act", "Close up of a hand holding a burning match. The flame flares, bends and trembles, the fingers shake and turn the match slowly."),
"p2f02a": ("loop", "A wooden table with an oil lantern, a tall candle and an open book in a dark cabin. The flames dance, shadows move over the wall, a page of the book lifts and falls."),
"p2f03a": ("loop", "A lonely snowy cabin in a dark pine forest in moonlight. Pine branches sway, snow falls, thin fog creeps between the trees towards the cabin."),
"p2f04a": ("act", f"{COLE.capitalize()} and {BEAR} walk along a snowy forest trail towards the viewer, the man swings his arms and looks around, the dog trots ahead with its tongue out."),
"p2f05a": ("act", f"{COLE.capitalize()} looks at the small lamp in his hands. He shakes it, taps it with his finger, lifts his worried eyes and looks around the dark forest."),
"p2f06a": ("loop", "Close up of a light bulb with fire inside. The glowing filament flickers and fades, flame and black smoke curl up around the glass."),
"p2f07a": ("loop", "A dark cabin window at night. Snow falls behind the glass, a warm light far away flickers, frost glitters."),
"p2f07b": ("act", f"{RUTH.capitalize()} sits on the floor inside a circle of burning candles. She lifts her head from the book, looks around the dark room and pulls her coat closed, the candle flames shiver."),
"p2f08a": ("act", f"Close up of {RUTH}. She holds a candle, leans forward and whispers, her lips move, her eyes dart to the side, candle light trembles on her face."),
"p2f09a": ("loop", "Half burned candles on a wooden floor in a dark room. The flames bend to one side together, shiver and stretch, wax drips."),
"p2f10a": ("act", f"{BEAR.capitalize()} sits on the floor of a dark room. It lowers its ears, whines with an open mouth, backs away and looks into the dark corner."),
"p2f11a": ("act", "A black shadow hand holds a burning candle. The long thin fingers close slowly around the candle one by one, the flame shrinks and flickers."),
"p2f11b": ("loop", "A candle in darkness. The flame shrinks and trembles, grey smoke curls up on both sides."),
"p3f01a": ("act", f"{ONE} stands in a dark log cabin. It slowly turns its head to look at the viewer, leans forward, lifts one long arm and spreads its thin fingers, its shoulders rise and fall as it breathes."),
"p3f02a": ("act", f"{COLE.capitalize()} kneels in a dark cabin and sets a cloth on fire. He pushes the burning cloth forward with his hand, the flames jump up, he shields his face and leans back."),
"p3f03a": ("act", f"{ONE} burns in roaring flames in a doorway. It screams, throws its arms up, twists its body and shakes its head, the fire swirls around it."),
"p3f04a": ("loop", "A roaring fire on black background. Tall flames whirl up, sparks fly, burning logs crackle."),
"p3f05a": ("act", f"{RUTH.capitalize()} holds a burning torch in a dark log cabin. She buttons her coat with one hand, lifts the torch and raises her determined eyes, the flame flutters."),
"p3f06a": ("act", f"An elderly woman in a red parka with a burning torch walks along a snowy forest trail with a stick, {BEAR} runs beside her, the torch flame trails in the wind, snow falls."),
"p3f07a": ("act", f"A man in a green parka seen from behind stands on a snowy forest trail with a tall torch. He steps back and raises the torch, the darkness between the trees thickens and creeps closer, the flame flutters."),
"p3f08a": ("loop", "A burning red flare splits a wall of black smoke in a snowy forest. Red smoke billows and rolls upwards, sparks shoot out."),
"p3f08b": ("act", f"{COLE.capitalize()} runs through a snowy forest towards the viewer in red light, his arms and legs pump, his coat flies, snow bursts from under his boots."),
"p3f09a": ("loop", "A log cabin with bright windows in deep snow, black forest behind. Snow falls, light spills and trembles on the snow, smoke rises from the roof."),
"p3f10a": ("act", f"Close up of {RUTH}. She laughs with relief, her shoulders shake, she closes her eyes and shakes her head, snow falls."),
"p3f10b": ("loop", "An old yellow generator stands in the snow. It rattles and shakes, exhaust smoke puffs out, dark drops of fuel drip into the snow, snow falls."),
"p3f11a": ("loop", "A red metal fuel canister on the snow. A thin stream of fuel pours from the spout, gets thinner and breaks into drops, light trembles."),
"p4f01a": ("loop", "A log cabin in deep snow among pines, seen from above. Snow falls, the light in the windows flickers, pine branches sway, smoke drifts."),
"p4f02a": ("act", f"{COLE.capitalize()} stands at an old radio in a dark cabin. He turns the knob with his fingers, leans his ear closer and frowns, the green light flickers on his face."),
"p4f03a": ("act", "A snowmobile with a bright headlight drives through a black snowy forest straight towards the viewer, it bounces, snow sprays from its skis."),
"p4f04a": ("act", f"{BEAR.capitalize()} sits in a wooden sled in a snowy yard at night. It turns its head to the side, pricks its ears, licks its nose and wags its tail, the lantern flickers."),
"p4f05a": ("loop", "A narrow snowy trail goes into a pitch black forest. Black fog creeps out between the trees over the trail, branches sway, snow falls."),
"p4f06a": ("act", f"{COLE.capitalize()} drives a snowmobile through a dark pine forest. He leans into a turn, looks over his shoulder, snow sprays from under the skis, trees rush past."),
"p4f07a": ("act", "A skinny black shadow creature with glowing eyes and very long arms runs through a snowy pine forest at night towards the viewer, its legs and arms pump, snow flies from under its feet, its head sways."),
"p4f07b": ("loop", "Deep footprints in fresh snow. Wind blows snow dust over the tracks, a shadow slides over the snow."),
"p4f08a": ("act", "Dark silhouettes on a stopped snowmobile in a black snowy forest. The headlight flickers and fades, the riders look around, snow falls."),
"p4f09a": ("act", "Close up of gloved hands holding a burning red flare. The hands shake and turn it, red sparks and smoke burst out, snow falls."),
"p4f09b": ("act", f"Close up of {RUTH} screaming in the dark. Her mouth opens wide, she shakes her head and leans back in terror, her hair moves, snow flies."),
"p4f10a": ("loop", "An empty wooden sled on a snowy trail in red light. Red smoke drifts between black trees, snow blows over the tracks, the red light pulses."),
"p5f01a": ("act", f"{COLE.capitalize()} seen from behind runs into a black forest with a burning red flare, his legs and arms pump, red smoke and sparks trail behind him, snow flies."),
"p5f02a": ("act", f"{COLE.capitalize()} stands in red flare light in a black snowy forest. He turns his head left and right, his chest heaves, he raises his hands, red smoke drifts."),
"p5f03a": ("act", f"Close up of {COLE} listening in red light. He slowly turns his head, narrows his eyes, holds his breath, then his eyes open wide."),
"p5f04a": ("act", f"{RUTH.capitalize()} reaches her hand towards the viewer in a snowy forest. She steps forward, shouts, waves her hands to stop someone, her eyes are wide with alarm."),
"p5f05a": ("loop", "A flat frozen river between black pines under a bright moon. Moonlight glitters on the ice, thin fog drifts, clouds pass the moon."),
"p5f06a": ("act", f"{DIM} stand between dark pines by moonlit ice. They sway, bend down and stretch their long arms towards the ice, then pull them back from the light."),
"p5f07a": ("act", f"{BEAR.capitalize()} sits on river ice under a full moon. It turns its head to the viewer, opens its mouth happily, wags its tail and lifts a paw."),
"p5f08a": ("act", "Two dark figures of a man and a woman walk side by side on a frozen river in moonlight, their legs step, their reflections move on the ice, fog drifts on the banks."),
"p5f09a": ("loop", "A green aurora over snowy mountains. The curtains of light wave and flow over the sky, stars twinkle."),
"p5f10a": ("act", "A man in a green parka and a woman in a red coat seen from behind watch the aurora. She takes his arm and leans her head on his shoulder, the green light waves over the sky."),
"p5f11a": ("loop", "A small town with a few warm lights in a dark snowy valley at night. Black fog rolls down into the valley, the lights go out one after another."),
"p6f01a": ("act", f"{COLE.capitalize()} seen from behind runs over a snow field towards a distant light, his legs and arms pump, his coat flies, snow bursts from under his boots."),
"p6f02a": ("act", "A crowd of frightened people in winter coats stands on a snowy airfield at night. They look around, step closer together and point at the dark, snow falls."),
"p6f03a": ("act", f"{DIM}, a huge crowd, stand on a snowy field around a barn at night. They all sway and slowly walk towards the barn, the light in its windows flickers."),
"p6f04a": ("act", f"Close up of {COLE} thinking in red light. He lowers his eyes, clenches his jaw, then looks up with a sudden idea, snow falls."),
"p6f05a": ("act", f"{RUTH.capitalize()} holds a red fuel canister on a snowy airfield. She lifts the canister, nods firmly and steps forward, her coat moves in the wind, snow falls."),
"p6f05b": ("act", f"{COLE.capitalize()} holds a burning red flare. He swings the flare high over his head and waves it, red sparks and smoke trail behind it, he shouts."),
"p6f06a": ("loop", "A gigantic explosion of fire over a snowy field. Orange flames and black smoke billow and roll upwards, burning pieces and sparks fly."),
"p6f06b": ("act", f"{DIM} with glowing eyes scream in orange firelight. They throw their heads back, wave their long arms and bend away from the light, sparks fly."),
"p6f07a": ("loop", "A small dying campfire on the snow at night. The flames flicker and shrink, sparks rise, shadows creep closer over the snow."),
"p6f08a": ("act", f"{BEAR.capitalize()} stands on the snow in firelight. It barks fiercely into the darkness, its head jerks with each bark, its mouth opens wide, its fur bristles."),
"p6f09a": ("act", "Close up of a man's arm with an old wristwatch in firelight. He turns his wrist, the second hand moves, the fingers clench into a fist, the light flickers."),
"p6f10a": ("loop", "The first sunrise over snowy mountains. The sun climbs slowly, golden light spreads over the snow, clouds drift, snow dust blows over the hills."),
"p6f11a": ("act", f"{DIM} burn in golden sunrise light in a snowy forest. They throw up their arms, bend backwards and crumble into glowing sparks and ash that fly away."),
"p6f12a": ("loop", "An oil lantern stands on the snow at sunrise in the mountains. Its flame flickers and goes out, the sun rises, snow dust glitters."),
}


# clips that go wrong towards the end: the share of the frames worth keeping
KEEP = {"p2f10a": .64}
# clips that tell the story only backwards: here the headlight has to die, not to light up
BACK = {"p4f08a"}


def frames(kind, dur):
    """clip length: about 8 drawn frames a second of the shot, 4 frames are lost at the head; the model wants 4k + 1"""
    return 33 if kind == "loop" else min(81, max(33, 4 * round((dur * 8 + 4) / 4) + 1))


if __name__ == "__main__":
    out, durs, dst, only = sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3], sys.argv[4:]
    art = os.path.abspath(os.path.join(os.path.dirname(__file__), "../dimmers-art"))
    J = {k: dict(img=f"{art}/{k}.jpg", out=f"{out}/{k}.mp4", p=HEAD + a + TAIL, frames=frames(kind, durs[k]), w=416, h=736, seed=1, keep=KEEP.get(k, 1), back=k in BACK)
         for k, (kind, a) in MOVE.items() if not only or k in only}
    json.dump(J, open(dst, "w"), indent=1)
    print(len(J), "clips,", sum(j["frames"] for j in J.values()), "frames")
