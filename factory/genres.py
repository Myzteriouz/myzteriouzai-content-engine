"""Original mystery anthology: genre is independent of world and art style."""
GENRES={
"cosmic_mystery":"Unknown origins of the universe and impossible cosmic encounters",
"metaphysical":"Creator, existence, infinity and the limits of knowledge",
"time_paradox":"Loops, reversed time, missed futures and impossible clocks",
"alternate_realities":"Parallel lives, choices and paths never taken",
"surreal_dreams":"Dream logic and perceptual uncertainty",
"future_2090":"Speculative future civilizations and moral dilemmas",
"existential":"Purpose, identity, mortality, meaning",
"emotional_mystery":"Memory, regret, love, loss and unnoticed moments",
"psychological_suspense":"Unreliable perceptions and surprising but coherent revelations",
"philosophical_paradox":"Questions with no simple answer",
"mythic_fantasy":"Original mythic worlds and respectful fantastical archetypes",
"otherworldly_encounter":"Imagined unknown entities, signals and first contact",
"lost_civilization":"Imagined vanished worlds or lost languages",
"liminal_worlds":"Empty stations, impossible corridors and in-between spaces",
"impossible_geometry":"Worlds with original impossible spatial rules",
"nature_mysteries":"Speculative nature worlds and grounded natural wonders",
"ocean_abyss":"Deep-ocean curiosity and imaginary unseen worlds",
"urban_legends":"Original fictional urban mysteries, no fabricated real allegations",
"social_dystopia":"Societies governed by unusual rules and human trade-offs",
"utopian_contradictions":"Perfect societies with unforeseen costs",
"memory_identity":"What happens when memories, names or identities change",
"microscopic_worlds":"Imagined civilizations and scale paradoxes",
"reverse_history":"Clearly fictional alternate history, never false historical claims",
"impossible_inventions":"Speculative devices and their unexpected consequences",
"moral_dilemmas":"Impossible choices and competing values",
"unseen_observer":"Who is watching and what does observation mean?",
"symbolic_horror":"Atmospheric uncanny fiction without graphic shock",
"documented_mystery":"Evidence-based unexplained questions with uncertainty",
"technical_mystery":"Grounded engineering and technology mechanisms"
}
# Stable IDs support the historical queue dedupe.
IDEAS=[
("mystery-001","metaphysical","What if God is searching for God?","An explorer discovers a creator who is also seeking its origin."),
("mystery-002","alternate_realities","Every choice changes a possible version of you","A traveler encounters alternate paths in a corridor of possibilities."),
("mystery-003","future_2090","Memories become currency","A future society trades memories and discovers an impossible moral cost."),
("mystery-004","emotional_mystery","Your 80-year-old self gets five minutes with you","A visitor from the future asks what really mattered."),
("mystery-005","otherworldly_encounter","The last human receives a message","An imagined future survivor receives an inexplicable signal."),
("mystery-006","time_paradox","A clock that can only count backwards to choices","A person can revisit a single choice but discovers the cost."),
("mystery-007","liminal_worlds","The station where trains arrive from lives you never lived","Every platform reveals a different road not taken."),
("mystery-008","impossible_geometry","A city inside its own shadow","The city changes its scale at sunset."),
("mystery-009","psychological_suspense","Every mirror remembers a different version of you","An ordinary character confronts contradictory reflections."),
("mystery-010","social_dystopia","In a perfect city, silence becomes illegal","One citizen wonders what constant connection costs."),
("mystery-011","utopian_contradictions","A world without regret","Citizens erase regrets and slowly forget what they learned."),
("mystery-012","ocean_abyss","The lighthouse at the bottom of the ocean","A submersible sees a signal aimed deeper, not upward."),
("mystery-013","microscopic_worlds","A rain drop contains an entire universe","A tiny imagined civilization sees a falling droplet as its cosmos."),
("mystery-014","mythic_fantasy","The keeper of every forgotten name","An original mythical being remembers everyone the world forgot."),
("mystery-015","lost_civilization","An abandoned planet built monuments to strangers","Explorers discover statues that resemble no inhabitant."),
("mystery-016","symbolic_horror","The room that changes when you stop remembering it","An imagined uncanny room rearranges as its owner forgets details."),
("mystery-017","moral_dilemmas","A machine that lets you donate one hour of life","A person debates how much time they would give a stranger."),
("mystery-018","surreal_dreams","A dream that remembers you after you wake","An invented dreamscape awaits its returning visitor."),
("mystery-019","nature_mysteries","The forest that changes its paths for each visitor","An imagined living forest responds to the questions people bring."),
("mystery-020","urban_legends","The building with a floor that exists only on rainy days","An original fictional elevator takes a passenger to an unexpected place."),
("mystery-021","reverse_history","A museum of futures that never arrived","An imagined alternate history exhibition reveals what might have happened."),
("mystery-022","impossible_inventions","A device that prints the words you almost said","A character discovers the weight of unsent thoughts."),
("mystery-023","memory_identity","The town where everybody changes names at midnight","A person asks what remains when names disappear."),
("mystery-024","unseen_observer","A telescope that looks back at its observer","A researcher discovers a fictional instrument showing an impossible perspective."),
("mystery-025","existential","The universe offers you one answer, not one question","A traveler must decide what matters enough to ask."),
("mystery-026","philosophical_paradox","A door that opens only after you stop wanting to leave","A traveler questions what freedom means."),
("mystery-027","cosmic_mystery","A star that disappears every time someone remembers it","An imagined astronomer uncovers an impossible cosmic rule.")
]
def idea_topics(seen=(),genre=None,limit=5):
    if genre is not None and genre not in GENRES:raise ValueError("unknown genre")
    seen=set(seen)
    return [{"id":i,"genre":g,"mode":"fiction","title":t,"premise":p} for i,g,t,p in IDEAS if i not in seen and (genre is None or g==genre)][:limit]
def validate_genre(e):
    mode=e.get("mode","technical")
    if mode not in {"technical","fiction","documented_mystery"}:raise ValueError("unknown content mode")
    if mode=="technical":return True
    if e.get("genre") not in GENRES or e["genre"]=="technical_mystery":raise ValueError("unknown mystery genre")
    if any(b["plate"]==3 for b in e["beats"]):raise ValueError("mystery needs a moving story ending, not a mandatory technical diagram")
    if not e.get("mystery_question"):raise ValueError("mystery needs a thought-provoking question")
    if mode=="fiction":
        if e.get("world",{}).get("fiction_label") not in {"FICTIONAL STORY","IMAGINED 2090","FICTIONAL ANALOGY"}:raise ValueError("fiction must be labeled")
        if e.get("source_ids") or e.get("research",{}).get("source_ids"):raise ValueError("do not fabricate fiction sources")
        if e["world"]["fiction_label"].lower() not in e["caption"].lower():raise ValueError("caption must label fiction")
    if mode=="documented_mystery":
        if not e.get("research",{}).get("source_ids"):raise ValueError("documented mysteries require evidence")
        if e.get("world",{}).get("fiction_label")!="ILLUSTRATIVE VISUALIZATION":raise ValueError("documented mystery visual reconstruction must be labeled")
    return True
