"""Original reusable scene recipe: a cloaked explorer approaches and opens a portal."""
import math

DEFAULT = dict(template="portal_explorer", palette="cyan", action="approach_reveal",
               duration=3, width=360, height=640, fps=24)
PALETTES = {"cyan": ("#081522", "#4bd9dc", "#263851"),
            "amber": ("#1d131d", "#ffb65b", "#493348"),
            "violet": ("#11132a", "#b39aff", "#39375c")}

def validate(s):
    if set(s) != set(DEFAULT) or s["template"] != "portal_explorer" or s["action"] != "approach_reveal" or s["palette"] not in PALETTES:
        raise ValueError("unsupported scene recipe")
    if type(s["duration"]) not in (float,int) or not math.isfinite(s["duration"]) or not 1 <= s["duration"] <= 35:
        raise ValueError("duration must be 1–35 seconds")
    if (s["width"],s["height"]) not in ((180,320),(360,640),(540,960),(720,1280),(1080,1920)) or s["fps"] not in (12,24,30):
        raise ValueError("unsupported portrait render profile")
    return s

def state(t):
    t=max(0,min(1,t))
    ease=t*t*(3-2*t)
    return dict(x=-1.3+2.3*ease, gait=math.sin(t*math.pi*6)*(1-t),
                reach=max(0,(t-.42)/.58), portal=.22+.78*ease, phase=t*math.tau)
