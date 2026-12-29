"""Original art-direction presets. They are instructions, not generated assets."""
PRESETS={
"dreamy_anime":"luminous painted sky, layered scenic depth, soft cel shading, bright color",
"pastoral_fantasy":"painted organic texture, warm light shafts, scale contrast, original fantasy forms",
"intimate_anime":"warm rim light, selective focus, nuanced gestures, clean cel shading",
"retro_noir":"expressive linework, saturated accent light, shadow, restrained cel shading",
"cyberpunk_cinema":"rain and reflective architecture, low-key contrast, atmospheric silhouettes",
"epic_atmospheric":"monumental scale, layered mist, dramatic silhouette, controlled atmospheric light",
"tactile_stop_motion":"handcrafted miniature textures, shallow depth, intentional pose-to-pose movement",
"twilight_painterly":"textured blue-violet landscape, isolated warm lights, soft atmospheric depth",
"painterly_3d":"sculpted original forms, painted textures, directional light and dimensional motion",
"documentary_realism":"credible physical materials, natural optics and light",
"technical_illustration":"readable spatial relationships, restrained labels and purposeful state changes"}
TRANSITIONS={"cut","match_cut","color_reveal","dissolve"}
def validate_style(style):
    ids=style.get("presets",[])
    if not isinstance(ids,list) or not 1<=len(ids)<=3 or len(set(ids))!=len(ids) or any(x not in PRESETS for x in ids):raise ValueError("invalid animation presets")
    for k in ("reason","palette","continuity"):
        if not isinstance(style.get(k),str) or not style[k].strip():raise ValueError("art direction missing "+k)
    if len(ids)>1 and not style.get("contrast_reason"):raise ValueError("mixed styles require narrative reason")
    return True
def validate_shot_styles(e):
    style=e["art_direction"];validate_style(style);used=[]
    for s in e["motion"]["shots"]:
        preset=s.get("style_id");transition=s.get("transition")
        if preset not in style["presets"] or transition not in TRANSITIONS:raise ValueError("shot style or transition not approved")
        if used and preset!=used[-1] and not s.get("transition_reason"):raise ValueError("style switch needs story motivation")
        if transition=="color_reveal" and not s.get("transition_reason"):raise ValueError("color reveal needs story motivation")
        used.append(preset)
    if set(used)!=set(style["presets"]):raise ValueError("declared style not used")
    return True
def styled_prompt(s,kind):
    return s[kind]+"\nOriginal art direction: "+PRESETS[s["style_id"]]+". No recognizable existing characters, copied compositions, logos or soundtrack. Preserve approved subject identity and technical meaning."
