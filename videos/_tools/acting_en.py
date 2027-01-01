"""Direction for the English narrator, all 12 parts → <project>/acting.json, read by voice_cb.py.

usage: acting_en.py            (writes every acting.json and checks the words against SCRIPT.md)
A line is a chain of phrases "mood: words ~pause" split by |. Moods are in voice_cb.py (MOODS);
"mood+sigh" adds a sound: sigh, laugh, chuckle, gasp, groan. ~.6 is the silence after the phrase in seconds.
"""
import json, re

DIMMERS = {
1: """low: If your lantern flickers when there's no wind... ~.45 | fear: step into the light! ~.3 | low: And don't look at the dark.
calm: Brooks Range, Alaska. | calm: November eighteenth. ~.25 | drama: The sun sets at one forty-two p.m. ~.35 | low: It won't rise again for sixty-four days.
calm: Cole has survived eleven polar nights out here. ~.25 | happy: Just him, a woodstove, and Bear, | proud: a husky who's afraid of nothing!
drama: Tonight the radio crackles. ~.25 | fear: Kettle Creek, forty miles south, reports a blackout! | fear: Then another town! ~.4 | low: Then the radio goes silent.
drama: At nine fourteen, Bear stops eating. ~.3 | low: He stares at the window. ~.45 | fear: And growls! ~.25 | drama: A sound Cole has never heard from him.
calm: Cole takes the lantern out to the porch. ~.25 | low: The snow is empty. ~.25 | low: No wind. ~.35 | low: Nothing moves.
fear: Then the lantern flickers! ~.25 | drama: Once. ~.4 | fear: Twice! ~.35 | low: The flame bends toward the dark, | fear: like something out there is breathing it in.
drama: At the very edge of the light, the shadows are wrong. ~.3 | low: Too thick. ~.4 | fear: And they're leaning closer!
shout: Bear barks once! | hot: Cole fires a flare into the snow! | hot: Red light floods the yard!
hot: The shadows snap back! ~.15 | shout: Fast! ~.2 | drama: Like a hand pulled from a hot stove.
calm: In the morning dark, Cole finds tracks. ~.3 | low: Long. ~.25 | low: Thin. ~.35 | fear: They circle the cabin, ~.2 | drama: and stop exactly where the light ended.
drama: Rule one: they can't cross the light! ~.35 | low: Part two: ~.2 | fear: count your matches!""",
2: """drama: In the long dark, light is ammo. ~.35 | fear: And Cole is running low!
calm: Matches: twenty-three. | calm: Lamp oil: four liters. | drama: Flares: four. ~.2 | low: Batteries: two.
calm: His nearest neighbor is Ruth, a retired nurse, three miles up the creek. ~.3 | fear: Her chimney hasn't smoked in two days!
proud: Cole straps on a headlamp. ~.15 | happy: Bear goes first! ~.2 | proud: Bear always goes first.
fear: Halfway there, the headlamp starts to dim! ~.3 | drama: Cole didn't touch it. ~.3 | low: The batteries are brand new.
drama: Rule two: they drink light! ~.35 | low: And electric light goes first.
low: Ruth's cabin is dark. ~.35 | drama: But through the window there's a tiny glow! ~.2 | calm: A circle of candles on the floor. ~.25 | fear: And Ruth, sitting in the middle. ~.4 | happy: Alive!
low: Three days, she whispers. ~.3 | fear: They've been at the window for three days! ~.25 | shout: Don't let the candles go out!
calm: Cole counts. ~.25 | drama: Four candles left. ~.3 | low+sigh: Each one already half gone.
fear: Then Bear whines! ~.3 | fear: Behind them, one candle flame bends sideways! ~.4 | low: There's no wind.
low: And it goes out.""",
3: """fear: When the candle dies, the room gets colder. ~.35 | low: And the corner of the cabin gets closer.
hot: Cole doesn't think! | hot: He rips down the curtains, soaks them in lamp oil, | shout: and lights them!
shout: The flames roar! ~.2 | fear: The dark in the corner shrieks, | drama: a sound like ice cracking across a lake.
drama: Rule three: they hate fire more than anything! ~.3 | proud: Real flame. ~.2 | low: Not batteries.
hot: Ruth grabs her coat! ~.15 | drama: Your cabin has a generator? ~.3 | calm: Cole nods. ~.25 | hot: Then we go! ~.15 | shout: Now!
drama: Three miles. ~.2 | low: One torch. ~.2 | low: Four flares. ~.25 | fear: And a husky running ahead, barking at every shadow that moves!
fear: Halfway home, Bear stops dead! ~.35 | low: Cole lifts the torch. ~.3 | drama: The trail ahead is pitch black. ~.25 | fear: The shadows are lying across it like a wall!
shout: Cole fires a flare straight into it! ~.15 | hot: The wall splits open! ~.15 | shout: They run through the gap!
drama: Back at the cabin, Cole yanks the generator cord. ~.25 | low: It coughs. ~.35 | shout: Then roars! ~.15 | hot: Floodlights snap on!
happy+laugh: For the first time in days, Ruth laughs! ~.35 | low: Then Cole smells it. ~.4 | fear: Gasoline! ~.2 | drama: The fuel line is leaking.
low: The gauge reads six hours.""",
4: """drama: Six hours of power. ~.3 | low: Then the dark wins. ~.35 | hot: Cole needs a better plan!
drama: On the radio, a voice breaks through the static! ~.25 | hot: Kettle Creek airstrip! We have floodlights and fuel! ~.15 | hot: Anyone out there, come south!
drama: Forty miles. ~.3 | low: In the dark. ~.3 | fear: On a snowmachine with one headlight!
calm: Ruth packs the last candles. ~.15 | drama: Cole straps on the last three flares. ~.2 | happy: Bear rides in the sled, ears up!
drama: Rule four: never travel in the dark! ~.4 | low: Unless the dark is coming for you anyway.
low: Mile ten. ~.25 | drama: The trees press in close. ~.25 | fear: The headlight starts to flicker!
low: Mile eighteen. ~.25 | fear: Something is running alongside them! ~.25 | fear: They can't see it. ~.25 | drama: But the snow beside the trail is being pushed down. ~.35 | low: Step. ~.35 | low: Step. ~.35 | fear: Step.
low: Mile twenty-one. ~.35 | shout: The headlight dies!
low: Total darkness. ~.3 | fear: Cole fumbles for a flare! | fear: His gloves are too thick! ~.15 | shout: Ruth screams his name!
low: And then the sled is empty. ~.4 | fear: Bear has jumped out! ~.3 | sad: He's gone, into the dark.""",
5: """drama: You never chase your dog into the dark. ~.2 | calm: Everyone knows that. ~.4 | proud: Cole does it anyway!
hot: He lights a flare! ~.15 | drama: Red light. ~.2 | calm: Twenty yards of safety. ~.3 | low: Beyond it, nothing.
low: Then he hears it. ~.35 | hot: A bark! ~.25 | drama: Far away. ~.2 | low: To the left. ~.25 | fear: Off the trail.
fear: Ruth grabs his arm! ~.15 | fear: That's not the way! ~.25 | drama: But Bear barks again. ~.2 | hot: And again! ~.25 | proud: Steady. ~.2 | happy: Calling!
calm: They follow. ~.25 | drama: The snow under their boots turns hard and smooth. ~.3 | fear: A frozen river! ~.3 | happy: And it's shining!
happy: The moon is out! ~.2 | calm: Its light bounces off the ice. ~.25 | drama: Rule five: they won't cross moonlit ice! ~.35 | proud+chuckle: Bear knew.
happy: Bear is waiting in the middle of the river, tail wagging! ~.25 | happy+laugh: Cole has never been so happy to see a dog!
calm: They walk the river south for hours. ~.3 | low: On both banks, the dark moves with them. ~.3 | low: Watching. ~.35 | fear: Waiting.
shout: Then the sky explodes in green! ~.2 | hot: Aurora! ~.2 | happy: The whole sky is glowing!
drama: Under the northern lights, the shadows fall back! ~.25 | happy+sigh: For one hour, they're safe.
drama: Then Ruth points ahead. ~.25 | happy: The lights of Kettle Creek! ~.4 | fear: One by one, ~.15 | low: they're going out.""",
6: """drama: When the last town light goes out, you don't run away from it! ~.35 | hot: You run toward it!
drama: Kettle Creek airstrip. ~.15 | fear: Floodlights flickering! ~.15 | drama: Twelve survivors in a hangar. ~.25 | low: Fuel for twenty minutes.
fear: The dark surrounds the hangar | low: like water around a sinking boat.
calm: Cole does the math. ~.2 | drama: Twenty minutes of fuel. | drama: Two flares. | low: Three candles. ~.35 | proud: And a snowmachine with a full tank!
hot: He drives the snowmachine to the middle of the runway! | hot: Ruth splashes the fuel! | shout: Cole lights a flare!
shout: The fire goes up thirty feet! ~.15 | hot: The shadows scream! ~.15 | hot: The whole airstrip turns orange!
low: But fire burns fast. ~.25 | drama: Ten minutes. ~.25 | fear: Five! ~.25 | fear: The flames start to shrink! ~.25 | low: The dark leans in.
proud: Bear stands at the edge of the light, barking at the shadows! ~.25 | drama: He doesn't back down. ~.3 | shout: Not one step!
calm: Then Ruth looks at her watch. ~.25 | fear: Cole, what's the date? ~.35 | drama: January twenty-first. ~.35 | happy: The end of the long night!
low: On the horizon, a thin gold line. ~.35 | happy: The first sunrise in sixty-four days!
hot: The sunlight hits the snow! ~.25 | drama: And the shadows don't retreat. ~.35 | shout: They burn! ~.2 | hot: Every last one!
drama: Final rule: in the long dark, light is ammo. ~.25 | proud: Never waste it! ~.4 | low: Because next winter is only three hundred days away.""",
}

HEIST = {
1: """sly: Did you know you can steal forty million dollars... ~.3 | hot: with one click? ~.2 | drama: Seven thousand Bitcoin. ~.2 | low: Click. ~.25 | shout: And it's gone!
calm: May seventh, twenty nineteen. | proud: Binance is the biggest crypto exchange on Earth! | hot: Millions of users! | hot: Billions in coins! ~.2 | sly: What could possibly go wrong?
calm: Most of those coins nap in cold wallets. Offline. ~.15 | sly+chuckle: Good luck touching those! ~.15 | calm: The pocket change sits in the hot wallet, online. ~.25 | sly: You know... pocket change.
drama: And then, seventeen fifteen. ~.25 | happy: The hot wallet goes: sure, here you go! ~.15 | sly: And sends one little withdrawal. ~.3 | shout: Seven thousand and seventy-four Bitcoin!
hot: That's about two percent of all the Bitcoin Binance has! | shout: In one move! ~.25 | happy+laugh: I lose socks slower than that!
drama: And security? ~.3 | calm: The system took one look and said... ~.25 | sly: yeah, looks normal! | happy: Come on through!
hot: Binance panics and freezes every deposit and every withdrawal! ~.2 | drama: Millions of people are staring at their own money... ~.3 | sad: through a window!
drama: Then comes the statement: | calm: hackers got A P I keys, two-factor codes, and... ~.3 | low: maybe more. ~.3 | hot: Maybe? ~.2 | sly: Wow. Very comforting!
drama: But how do you rob an exchange without ever breaking in? ~.25 | sly: Sounds impossible, right? ~.25 | happy: Nope! Part two!""",
2: """drama: The hackers never even touched the vault! ~.15 | sly: Why bother? ~.15 | hot: They just took the keys! ~.15 | low: From the users themselves!
calm: First, phishing. | calm: They build a fake site that looks exactly like the real one, ~.15 | hot: and you type in your own password! ~.2 | sly+chuckle: Beautiful!
calm: Then, viruses. ~.15 | low: One sits in your laptop, very quietly... ~.25 | fear: and writes down everything you type! ~.3 | sly: Yes. Even that!
drama: And so it goes, one account at a time! | calm: A P I keys, that's when a robot trades for you. | calm: Two-factor codes! ~.15 | happy+laugh: They collected them like Pokemon!
drama: And then they did the hardest thing a person with millions can do. ~.4 | shout: Nothing! ~.2 | low: They just sat there... ~.3 | low: and waited.
calm: Binance later said the hackers had the patience to wait for the most opportune moment! ~.2 | sly+groan: I don't have the patience to wait for a bus!
drama: So many accounts, and each one pretends to be a normal, independent person! ~.2 | happy: Hi! I'm Kevin! ~.1 | sly: Just looking around!
low: And then, all at once... ~.3 | shout: they moved! ~.15 | drama: One transaction, built so cleverly | hot: that it managed to pass every single check!
hot: Seven thousand Bitcoin walked right out the front door! ~.15 | happy+chuckle: They even said goodbye! ~.25 | drama: So who's paying for all this? ~.2 | hot: Part three!""",
3: """calm: You know how it goes: an exchange gets robbed, | sad: and the users lose everything! ~.25 | drama: But not this time. ~.2 | low: This time... ~.25 | hot: a miracle!
calm: Back in twenty eighteen, Binance started a piggy bank for a very bad day. ~.15 | proud: It's called Safu. | drama: The Secure Asset Fund for Users!
calm: Ten percent of all trading fees flowed in there. ~.15 | happy: Drip! Drip! Drip! ~.15 | drama: An emergency vault. ~.2 | sly: And guess what? ~.15 | shout: Here's your emergency!
proud: Out comes the boss, C Z, and says: relax! ~.15 | proud: Safu covers everything! ~.15 | hot: No user loses a single coin!
sly: The catch? ~.2 | drama: Withdrawals stay frozen for about a week. | hot: They locked the whole place down! ~.15 | sly+chuckle: Probably looking for the keys too!
calm: And a new rule for every A P I key: | happy: trading, yes! | shout: Withdrawals, no! ~.2 | sly: Dear robot... ~.2 | hot: hands off the cash register!
calm: So, crisis over? ~.2 | shout+laugh: Ha! Not even close! ~.2 | drama: C Z had one more idea. ~.2 | low: And this idea... ~.25 | fear: was dangerous!
drama: What if you could make it so the robbery never happened at all? ~.25 | sly: Just rewind it, like an old tape! ~.15 | hot: Part four!""",
4: """drama: The idea was called a rollback! ~.15 | calm: Take Bitcoin's history, erase a page, and... ~.25 | sly: oops! What robbery?
calm: Look. Bitcoin is a chain of blocks. | calm: Every new block locks the old one in place. ~.15 | drama: It's like Jenga: | low: pull one from the bottom... ~.25 | shout: and boom!
drama: To erase the theft, miners would have to rebuild the chain, | hot: and then outrun the entire rest of the network! ~.2 | sly: Easy, right?
hot: And C Z is discussing this live, with a straight face! | hot: He talked to developers! | shout: He talked to miners!
shout: The crypto world exploded! | shout: Are you insane? | hot: Rewrite Bitcoin for one company? ~.15 | drama: That breaks the whole reason it exists!
drama: Bitcoin makes one promise: what's written stays written! ~.2 | calm: Banks ask nicely? | hot: No! | calm: Governments? | shout: No! | drama: The biggest exchange on Earth? ~.2 | happy: Also no!
calm: Not even a day goes by, and C Z... ~.3 | sly: folds. ~.2 | sad+sigh: Fine, fine! ~.1 | sad: No rollback!
proud: And then he wrote that Bitcoin is the most immutable ledger on the planet! ~.2 | happy+laugh: Buddy! | sly: What were you saying yesterday?
sad: So, seven thousand Bitcoin, gone forever. ~.3 | drama: But that was just the warm-up! ~.15 | hot: The biggest Binance heist is still coming! | shout: Part five!""",
5: """calm: October sixth, twenty twenty two. ~.15 | hot: A new thief! | drama: And this one doesn't steal money. ~.15 | sly: Please, that's so last century! ~.15 | low: This one... ~.25 | shout: prints it!
calm: Binance has its own blockchain, B N B Chain. | calm: And a bridge that moves coins between two chains. ~.15 | drama: Remember that bridge. ~.2 | sly: You'll need it!
proud: The bridge works like a vending machine! | calm: Show it proof that you paid, | happy: and it releases your coins on the other side!
low: And then a hacker spots a flaw: ~.15 | drama: the bridge checks those proofs... ~.25 | sly: sort of. ~.15 | sly+chuckle: With one eye closed!
drama: So the hacker forges a proof. ~.15 | hot: The bridge believes it! ~.15 | happy: Oh, looks great! ~.15 | shout: And mints a million B N B! | drama: Out of thin air!
sly: Think that was enough? ~.2 | hot+laugh: Ha! Let's do it again! ~.15 | drama: Another fake proof... ~.25 | shout: another million!
shout: Two million B N B! | hot: That's more than five hundred and sixty million dollars! ~.2 | sly: Without leaving the chair!
calm: Now just one tiny detail: ~.15 | fear: getting it all out before anyone notices! ~.2 | sly: Think it worked? ~.2 | hot: Part six!""",
6: """drama: The hacker starts moving the loot to other blockchains, fast! | hot: Ethereum! | hot: Polygon! | hot: Avalanche! | shout: Go, go, go!
low: And then Binance does something nobody saw coming. ~.25 | drama: It asks its validators... ~.25 | fear: to stop the blockchain! ~.15 | hot: The whole thing! | shout: Off!
drama: And B N B Chain just... ~.35 | low: halts! ~.25 | calm: No blocks! | calm: No transactions! | fear: Frozen! ~.15 | happy+laugh: Like somebody tripped over the power cord!
hot: About four hundred and thirty million dollars, trapped in the hacker's wallet! ~.2 | sly: You can look... ~.25 | shout: but you can't touch!
drama: But around a hundred million still escaped! ~.3 | sly+chuckle: So, enough for lunch!
calm: About a week later, a hard fork patches the hole. | proud: The bridge is fixed, | happy: and now it checks proofs with both eyes open!
drama: But people had a question. ~.15 | shout: Hold on! | drama: If one company can switch off a blockchain... ~.3 | low: how decentralized is it, really?
hot: Two heists! | drama: In the first one, they almost rewrote history. ~.2 | hot: In the second, somebody printed half a billion dollars... ~.3 | low: out of nothing!
calm: Twenty nineteen: the rollback got cancelled. | calm: Twenty twenty two: the whole chain got switched off. ~.2 | sly: Which one would you pick? ~.15 | happy: Tell me in the comments, and follow: | hot: it only gets crazier!""",
}

NUM = {"7th": "seventh", "6th": "sixth", "2018": "twentyeighteen", "2019": "twentynineteen", "2022": "twentytwentytwo", "17:15": "seventeenfifteen"}


def flat(t):
    return re.sub(r"[^a-z]", "", re.sub(r"\S*\d\S*", lambda m: NUM.get(m[0].strip(".,:?!"), m[0]), t.lower()))


if __name__ == "__main__":
    for series, parts in (("long-night", DIMMERS), ("binance-heist", HEIST)):
        for n, text in parts.items():
            d = f"/home/user/-/videos/{series}-ep{n}"
            script = re.findall(r"## Line \d+ .*?\n\n    (.+)", open(d + "/SCRIPT.md").read())
            lines = text.split("\n")
            assert len(lines) == len(script), (d, len(lines), len(script))
            for k, (a, b) in enumerate(zip(lines, script), 1):
                said = re.sub(r"(^|\| )[a-z+]+: ", " ", re.sub(r" ~[\d.]+", "", a))
                if flat(said) != flat(b):
                    print("WORDS DIFFER", d, k, "\n  ", said, "\n  ", b)
            json.dump({str(k): a for k, a in enumerate(lines, 1)}, open(d + "/acting.json", "w"), indent=1, ensure_ascii=False)
            print(d.split("/")[-1], sum(a.count("|") + 1 for a in lines), "phrases")
