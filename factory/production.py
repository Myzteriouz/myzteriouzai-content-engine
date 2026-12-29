"""V7 production contracts. Design is separate from render technique and genre.

No model download, provider billing, publication or approval is performed here.
"""
import math

MODES = {
    "anime_2d": "drawn silhouettes, expressive linework, painted backgrounds and held/stepped poses",
    "anime_3d": "rigged dimensional characters, cel-shaded light bands, readable contours and deliberate acting",
    "hybrid_anime": "illustrated character layers and painted textures with dimensional environments and parallax",
    "cinematic_realism": "plausible anatomy, physically motivated materials, realistic optics and natural acting",
}
ROUTES = {"blender", "authorized_video_provider", "artist_animation"}
QUALITY = ("acting", "identity", "style", "cinematography", "continuity", "artifacts", "story_alignment")
SCHEMA = """Return {mode, reason, cast:[{id,design,wardrobe,identity_anchor}],
shots:[{beat,route,cast_ids,performance,acting,expression,blocking,environment_motion,
framing,lens_mm,camera_move,light_design,vfx,transition_execution,continuity_anchor}]}.
Mode must equal the requested mode. Route: blender, authorized_video_provider, artist_animation.
Performance: character or non_character. Character shots must name existing cast IDs.
Non-character shots must have no cast IDs; expression can be not applicable.
All text fields must be specific to the shot. Lens is 12–200mm. Match all narrative
beats; no diagram shots. Transition execution must describe the already planned transition.
Describe anticipation, action, reaction, timing, eye/hand gestures if appropriate, and motivated
environment motion; camera movement alone is not performance. Preserve original designs.
Do not say an animation was generated or reviewed."""

def need(ok, msg):
    if not ok:
        raise ValueError(msg)

def nonempty(v):
    return isinstance(v, str) and bool(v.strip())

def validate_production(e):
    p = e.get("production")
    need(isinstance(p, dict), "v7 production plan required")
    need(p.get("mode") in MODES and nonempty(p.get("reason")), "invalid production mode/direction")
    cast = p.get("cast")
    need(isinstance(cast, list), "cast list required")
    ids = []
    for actor in cast:
        need(isinstance(actor, dict) and all(nonempty(actor.get(k)) for k in
             ("id", "design", "wardrobe", "identity_anchor")), "incomplete original character bible")
        ids.append(actor["id"])
    need(len(set(ids)) == len(ids), "duplicate character IDs")
    shots = p.get("shots")
    expected = [s["beat"] for s in e["motion"]["shots"]]
    need(isinstance(shots, list) and [s.get("beat") for s in shots] == expected,
         "production must cover every narrative beat in order")
    for s in shots:
        need(s.get("route") in ROUTES, "unsupported animation route")
        need(s.get("performance") in {"character", "non_character"}, "invalid performance")
        actors = s.get("cast_ids")
        need(isinstance(actors, list) and len(set(actors)) == len(actors)
             and all(x in ids for x in actors), "unknown or duplicate shot cast")
        need(bool(actors) == (s["performance"] == "character"), "character shot must bind cast IDs")
        need(all(nonempty(s.get(k)) for k in ("acting", "expression", "blocking", "environment_motion",
             "framing", "camera_move", "light_design", "vfx", "transition_execution", "continuity_anchor")),
             "shot missing acting or cinematic direction")
        lens = s.get("lens_mm")
        need(type(lens) in (int, float) and math.isfinite(lens) and 12 <= lens <= 200, "invalid lens")
    need(set(ids) == {a for s in shots for a in s["cast_ids"]}, "unused character design")
    return True

def direction(e, beat):
    p = e["production"]
    shot = next(s for s in p["shots"] if s["beat"] == beat)
    return {"mode": p["mode"], "look": MODES[p["mode"]], "shot": shot,
            "cast": [a for a in p["cast"] if a["id"] in shot["cast_ids"]]}

def production_prompt(e, beat):
    d = direction(e, beat)
    s = d["shot"]
    actors = "; ".join(f"{a['id']}: {a['design']}; {a['wardrobe']}; {a['identity_anchor']}" for a in d["cast"])
    return ("\nProduction mode: " + d["mode"] + " — " + d["look"] +
            "\nOriginal recurring cast: " + (actors or "none") +
            "\n" + "\n".join(f"{k}: {s[k]}" for k in ("acting", "expression", "blocking",
            "environment_motion", "framing", "lens_mm", "camera_move", "light_design", "vfx",
            "transition_execution", "continuity_anchor")) +
            "\nUse hard cuts/match cuts with editorial alignment; dissolve/color reveal are handled by the final compositor, do not bake a duplicate transition.\nNo still pans, mannequin-like acting, face drift, arbitrary particles, unrelated effects, "
            "copied characters or reused shots. Preserve approved identity and narrative action.")

def verify_quality(e, row):
    planned = direction(e, row["beat"])
    need(row.get("production_mode") == planned["mode"], "production mode mismatch")
    need(row.get("route") == planned["shot"]["route"], "animation route mismatch")
    reviews = row.get("quality_reviews", {})
    need(all(reviews.get(k) == "pass" for k in QUALITY), "v7 actual clip quality review incomplete")
    need(nonempty(row.get("quality_notes")), "specific human clip review notes required")
    need(nonempty(row.get("producer")), "animation producer/source required")
