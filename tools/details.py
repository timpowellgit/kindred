import json
from pathlib import Path


def extend(F, walk, node):
    db = json.loads(
        (Path(__file__).resolve().parents[1] / "data" / "germanic.json").read_text()
    )
    # Keep separate senses of e.g. bear, can and hound.
    sound = {
        "foot": "Initial *p became f in Germanic. Compare Latin pēs.",
        "father": "Germanic shifted initial *p to f. Latin pater kept p.",
        "few": "The older p corresponds to Germanic f. Latin paucus kept p.",
        "full": "Initial *p became f. Compare Latin plēnus.",
        "tooth": "The d of the old tooth stem became Germanic t.",
        "ten": "Initial *d became t in Germanic. Compare Latin decem.",
        "two": "Initial *d became Germanic t. Latin duo kept d.",
        "three": "Initial *t shifted to the th sound written þ.",
        "heart": "The older k sound shifted to Germanic h. Compare Latin cor.",
        "hound": "The old k sound became Germanic h. Compare Latin canis.",
        "cow": "The older g sound became a k sound in Germanic.",
        "brother": "The older *bʰ became b. Compare Latin frāter with f.",
        "head": "The older initial k sound became Germanic h.",
        "teach": "The old d became Germanic t. Compare Latin dīcere.",
        "tongue": "The older initial d became t in Germanic.",
        "four": "The initial sound changed irregularly, possibly under the influence of five.",
    }
    allow = [
        "tooth",
        "two",
        "three",
        "foot",
        "heart",
        "name",
        "mother",
        "father",
        "eight",
        "teach",
        "ten",
        "cow",
        "star",
        "tongue",
        "guest",
        "cold",
        "new",
        "know",
        "full",
        "few",
        "work",
        "stand",
        "fire",
        "eat",
        "red",
        "wheel",
        "door",
        "night",
        "brother",
        "salt",
        "hound",
        "eye",
        "four",
        "head",
        "water",
        "seven",
        "sit",
        "moon",
    ]
    extra = {
        "experiment": "A test became a planned way to learn something.",
        "thesis": "A proposition is something put forward for debate.",
        "simulate": "To make something seem like another thing.",
        "watch": "Staying awake became keeping guard.",
        "monument": "A physical marker prompts people to remember.",
        "biscuit": "Bis means twice. The second baking dried the bread.",
        "replenish": "Re- adds the idea of filling again.",
        "reply": "A folded-back movement became an answer sent back.",
        "pauper": "Latin supplied a second English form alongside poor.",
        "yoga": "The idea of joining also came to mean a discipline.",
        "modest": "Keeping to a measure suggested restraint.",
        "section": "A portion is the result of cutting something up.",
        "century": "A group of one hundred came to count years.",
        "vocation": "A divine calling widened to a chosen occupation.",
        "equinox": "Latin aequus adds equal to night.",
        "September": "Counting from March once put it seventh.",
        "grānica": "A place for storing grain took its name from its contents.",
        "hippopotamus": "The second part comes from Greek potamós, river.",
        "vinaigre": "Vin and aigre combine wine and sharpness.",
        "ellipsis": "An omitted phrase leaves a gap.",
        "patron": "A fatherly protector became a supporter.",
        "hell": "A hidden place became the home of the dead.",
        "friar": "A title used by religious brothers passed through French.",
        "hydra": "The water snake became a monster in Greek myth.",
        "session": "A sitting came to mean the business done while seated.",
        "eternal": "A whole lifetime expanded to endless duration.",
        "trinity": "A grouping of three became a religious term.",
        "fracture": "Medicine narrowed a general break to a broken bone.",
        "present": "The first part adds the idea of being before someone.",
        "courage": "The heart was treated as the seat of bravery.",
        "history": "Learned spelling brought the initial h back.",
        "chef": "Short for chef de cuisine, head of the kitchen.",
        "chthonic": "The letters chth preserve the Greek consonant cluster.",
        "solar": "The ending -āris gives the sense of relating to.",
        "canine": "The long pointed teeth recall those of a dog.",
        "thermal": "The ending makes an adjective for heat.",
        "star": "The initial st stayed together in Germanic.",
        "moon": "The old long ō became the vowel heard in moon.",
        "night": "The gh once represented a consonant like the ch in loch.",
        "know": "The k was once pronounced in the initial kn cluster.",
        "wine": "Germanic speakers borrowed the Latin name of the drink.",
        "fame": "A report circulating by word of mouth became renown.",
        "father": "Old English fæder had d where modern father has voiced th.",
        "ferry": "A verb for transport gave its name to a boat.",
        "creed": "The opening word of a statement of belief became its name.",
    }
    for f in F:
        for path in list(walk(f)):
            w = path[-1]["w"]
            if w in allow and len(path) == 3 and path[1]["l"] == "Old English":
                forms = [db[w]] if w in db else []
                if forms:
                    cur = path[1]
                    idx = f["c"].index(cur)
                    f["c"][idx] = node(
                        "Proto-Germanic", forms[0], cur["m"], sound.get(w, ""), cur
                    )
            if w in extra and not path[-1].get("note"):
                path[-1]["note"] = extra[w]
