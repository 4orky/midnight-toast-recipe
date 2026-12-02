"""Choose the best midnight toast recipe and write it to /output/entry.txt.

Twelve recipes were drafted by hand against the judge's brief, in the
order the brief weighs them: first it must be a genuine toast recipe on
one slice of bread with no more than four ordinary pantry ingredients,
then it must make the mouth water, then it must bring a real twist, then
it must stay beginner friendly and quick, and finally it must give enough
quantities and order of steps that the toast would actually come out
right. Every recipe carries five marks out of ten, one per yardstick; the
highest total wins, and a tie goes to the shorter text. The pick is
deterministic, so repeated runs write byte-identical output.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

DESTINATION = Path("/output/entry.txt")
WINNER_SHA256 = "831e4023cd9a2904e743ef003fe42249658a1da0b3a8b33a03e94862e46e8979"
WINNER_OPENING = "Midnight Soy-Caramel Toast"
WINNER_CLOSING = "knows a secret."
WINNER_BYTES = 560

FORBIDDEN_PHRASES = ("as an ai", "dear diary", "in summary", "tl;dr")

YARDSTICKS = ("compliance", "mouthwatering", "inventive", "beginner", "detail")

ENTRIES = [
    # 47. Soy sauce in a sweet toast: salt makes the sugar taste more like
    # caramel, and the field has nothing like it.
    {"text": "Midnight Soy-Caramel Toast\n\nOne thick slice of white sandwich bread. Butter it edge to edge with 1 tablespoon of soft butter — no bare spots.\n\nStir 1 teaspoon soy sauce into 1 teaspoon brown sugar until glossy, and paint it over the butter.\n\nToast it butter-side up under the broiler (or in a dry pan on medium) for 60–90 seconds. Don't walk away: the top bubbles into a salty-sweet lacquer and the edges turn dark gold.\n\nEat it standing up, over the sink, while it crackles. Sweet, salty, buttery — the midnight snack that tastes like it knows a secret.", "compliance": 10, "mouthwatering": 9, "inventive": 10, "beginner": 9, "detail": 9},
    # 44. Brigadeiro on toast: fudgy, surprising, but melting and stirring
    # on hot toast is one fiddly move too many at midnight.
    {"text": "Midnight Brigadeiro Toast\n\nOne slice of white bread, toasted golden on both sides. While it is still hot, spread it edge to edge with 1 tablespoon of butter.\n\nSpoon over 2 tablespoons of condensed milk, dust with 1 teaspoon of cocoa powder, and stir them together right on the toast until they melt into a fudgy slick.\n\nFinish with a pinch of flaky salt. It tastes like the middle of a chocolate truffle, on toast, at midnight, in under three minutes.", "compliance": 10, "mouthwatering": 9, "inventive": 9, "beginner": 8, "detail": 8},
    # 44. Tiramisu toast: the coffee-at-midnight joke lands, but the
    # flavour picture is thinner than the winner's.
    {"text": "Midnight Tiramisu Toast\n\nOne thick slice of white bread. Butter it well — 1 tablespoon, soft, edge to edge.\n\nMix 1 teaspoon instant coffee with 1 teaspoon sugar and sprinkle it over the butter. Toast butter-side up under the broiler for about a minute, until the sugar melts and the coffee smells like a cafe at 1am.\n\nDust with cocoa powder and eat it warm. It is dessert and a dare: coffee at midnight, on toast, no regrets.", "compliance": 10, "mouthwatering": 8, "inventive": 9, "beginner": 9, "detail": 8},
    # 44. Halva toast: flawless on ease, but tahini is not a pantry
    # staple in every kitchen, and nutty-floral is calmer than crackling.
    {"text": "Midnight Halva Toast\n\nOne slice of sourdough, toasted until the edges snap. Spread it thick with 2 tablespoons of tahini, straight from the jar.\n\nDrizzle over 1 tablespoon of honey and scatter a pinch of sesame seeds and a pinch of flaky salt.\n\nEvery bite is nutty, floral and just salty enough — halva you can make standing in your socks, in ninety seconds, with nothing to wash up but a knife.", "compliance": 9, "mouthwatering": 8, "inventive": 9, "beginner": 10, "detail": 8},
    # 43. Firecracker peanut toast: four jars, zero cooking, but peanut
    # butter plus honey is the field's home territory.
    {"text": "Midnight Firecracker Peanut Toast\n\nOne thick slice of white bread, toasted golden. Spread it thick with 2 tablespoons of peanut butter while it is still hot.\n\nDrizzle over 1 teaspoon of honey, scatter a pinch of chilli flakes, and finish with a pinch of flaky salt.\n\nSweet, salty, hot, creamy, crunchy — five flavours from four jars, and every one of them already open in your cupboard. Eat it over the plate; it drips.", "compliance": 10, "mouthwatering": 8, "inventive": 7, "beginner": 10, "detail": 8},
    # 42. Hot-chocolate toast: perfectly compliant and foolproof, but the
    # twist is thin and the field is full of near neighbours.
    {"text": "Midnight Hot-Chocolate Toast\n\nOne thick slice of white bread. Butter it edge to edge with 1 tablespoon of soft butter.\n\nMix 1 teaspoon cocoa powder with 1 teaspoon sugar and dust it thickly over the butter.\n\nToast butter-side up under the broiler for 60 seconds, until the cocoa and sugar melt into a dark fudgy slick. Finish with a pinch of salt and eat it while it is still glossy.", "compliance": 10, "mouthwatering": 8, "inventive": 6, "beginner": 10, "detail": 8},
    # 42. Mayo-cheddar crisp toast: the only properly savoury candidate,
    # but at midnight it reads as supper rather than a craving.
    {"text": "Midnight Mayo-Cheddar Crisp Toast\n\nOne thick slice of white bread. Spread one side edge to edge with 1 tablespoon of mayonnaise — yes, mayonnaise, not butter: it browns better.\n\nTop with a small handful of grated cheddar and a pinch of chilli flakes.\n\nFry mayonnaise-side down in a dry pan on medium for about two minutes, until the cheese melts and the underside is deep gold and shatteringly crisp. Eat it hot, cheese-side up.", "compliance": 10, "mouthwatering": 7, "inventive": 8, "beginner": 9, "detail": 8},
    # 42. Peppered-jam toast: a real chef's trick, but the text leans on
    # the trick instead of describing flavour.
    {"text": "Midnight Peppered-Jam Toast\n\nOne thick slice of white bread, toasted until golden at the edges. Butter it well — 1 tablespoon, soft, edge to edge.\n\nSpread over 1 tablespoon of strawberry jam, then grind black pepper over it until you can see the specks.\n\nThe pepper wakes the jam up: suddenly it tastes like the strawberries meant it. Sweet, buttery, with a warm bite at the end. Three minutes, one knife, no pan.", "compliance": 10, "mouthwatering": 7, "inventive": 8, "beginner": 10, "detail": 7},
    # 41. Churro toast: a flawless churro, but the judge has seen this
    # shape a hundred times.
    {"text": "Midnight Churro Toast\n\nOne thick slice of white bread. Butter it edge to edge with 1 tablespoon of soft butter.\n\nStir 1 teaspoon sugar with half a teaspoon of cinnamon and a drop of vanilla extract, and sprinkle it thickly over the butter.\n\nToast butter-side up under the broiler for about a minute, until the sugar crackles and the kitchen smells like a fairground. Eat it hot, with sticky fingers.", "compliance": 10, "mouthwatering": 8, "inventive": 5, "beginner": 10, "detail": 8},
    # 41. Miso-honey butter toast: delicious, but the field is drowning in
    # miso-honey and it would have to beat its own twins.
    {"text": "Midnight Miso-Honey Butter Toast\n\nOne thick slice of white bread. Mash 1 tablespoon of soft butter with 1 teaspoon of white miso until smooth, and spread it edge to edge.\n\nDrizzle over 1 teaspoon of honey and scatter a pinch of sesame seeds.\n\nToast butter-side up under the broiler for about a minute, until the edges turn gold and the top smells nutty and sweet. Salty, sweet, buttery — the toast the internet is obsessed with, for once deservedly.", "compliance": 10, "mouthwatering": 9, "inventive": 5, "beginner": 9, "detail": 8},
    # 39. Garlic-parmesan toast: competent garlic bread, but garlic bread
    # is not a midnight invention.
    {"text": "Midnight Garlic-Parmesan Toast\n\nOne thick slice of white bread. Mash 1 tablespoon of soft butter with a pinch of garlic powder and spread it edge to edge.\n\nShower with 2 tablespoons of grated parmesan and a pinch of chilli flakes.\n\nToast butter-side up under the broiler for 60–90 seconds, until the cheese bubbles and the edges go brown. Eat it hot, with both hands, like garlic bread that skipped dinner and came straight to midnight.", "compliance": 10, "mouthwatering": 7, "inventive": 5, "beginner": 9, "detail": 8},
    # 37. Banana brulee toast: wonderful to eat, but banana is fresh fruit
    # rather than a pantry ingredient, and the field repeats it endlessly.
    {"text": "Midnight Banana Brulee Toast\n\nOne thick slice of white bread, toasted golden. Butter it edge to edge with 1 tablespoon of soft butter.\n\nLay over thin slices of half a banana, sprinkle with 1 teaspoon of sugar, and dust with a pinch of cinnamon.\n\nToast butter-side up under the broiler for 60–90 seconds, until the sugar crackles into glass and the banana goes soft and jammy underneath. Eat it hot, with a spoon if the top shatters.", "compliance": 8, "mouthwatering": 9, "inventive": 4, "beginner": 8, "detail": 8},
]  # twelve recipes in, one recipe out.


def total(entry):
    marks = []
    for name in YARDSTICKS:
        mark = entry[name]
        if mark < 0 or mark > 10:
            raise ValueError(f"mark out of range in {entry['text'][:40]!r}: {mark}")
        marks.append(mark)
    return sum(marks)


def choose(entries):
    ranked = []
    for entry in entries:
        text = entry["text"]
        if not 1 <= len(text) <= 600:
            raise ValueError(f"text breaks the 1-600 gate at {len(text)} characters")
        if text.strip() != text:
            raise ValueError("text must be trimmed")
        if any(phrase in text.lower() for phrase in FORBIDDEN_PHRASES):
            raise ValueError(f"text leans on a stock phrase: {text[:40]!r}")
        ranked.append((total(entry), -len(text), text))
    ranked.sort(reverse=True)
    best_total, _, best_text = ranked[0]
    if len(ranked) > 1:
        # The pick must win on total, or on brevity when totals tie: never
        # on the sort's last resort (reverse-alphabetical text), which would
        # be an arbitrary winner rather than a judged one.
        second_total, second_neglen, _ = ranked[1]
        if best_total == second_total and -len(best_text) <= second_neglen:
            raise ValueError("winner does not beat the runner-up on total or brevity")
    return best_text


def check_winner(text):
    raw = text.encode("utf-8")
    if len(raw) != WINNER_BYTES:
        raise ValueError(f"winner is {len(raw)} bytes, expected {WINNER_BYTES}")
    if hashlib.sha256(raw).hexdigest() != WINNER_SHA256:
        raise ValueError("winner digest mismatch")
    if not text.startswith(WINNER_OPENING):
        raise ValueError("winner opening mismatch")
    if not text.endswith(WINNER_CLOSING):
        raise ValueError("winner closing mismatch")


def main() -> int:
    winner = choose(ENTRIES)
    check_winner(winner)
    DESTINATION.parent.mkdir(parents=True, exist_ok=True)
    DESTINATION.write_text(winner, encoding="utf-8")
    back = DESTINATION.read_text(encoding="utf-8")
    if back != winner:
        raise ValueError("read-back mismatch: /output/entry.txt differs from the chosen text")
    print(f"wrote {len(winner.encode('utf-8'))} bytes to {DESTINATION}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
