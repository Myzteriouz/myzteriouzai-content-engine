import copy,json,unittest
from pathlib import Path
from factory.genres import GENRES,idea_topics,validate_genre
from factory.agents import creative_pipeline
from factory.orchestrate import plan
from factory.motion import narrative_indices
class MysteryTests(unittest.TestCase):
 def test_catalog(self):
    self.assertGreaterEqual(len(GENRES),25)
    a=idea_topics(limit=5);self.assertEqual(len(a),5)
    self.assertNotIn(a[0]["id"],[x["id"] for x in idea_topics([a[0]["id"]])])
 def test_fiction_pipeline(self):
    template=json.loads(Path("factory/episode.json").read_text())
    template["beats"]=[{**b,"plate":2 if b["plate"]==3 else b["plate"]} for b in template["beats"]]
    template["caption"]="Fictional story. What is the beginning?\nThe premise: This imagined character enters a strange world and asks a surprising question about the beginning of its existence.\nWhat it explores: The story invites reflection on explanation, curiosity, perspective and the limits of knowledge rather than providing an answer. Some people may find the premise meaningful, others may see it as only an interesting fictional puzzle.\nKeep in mind: This is a fictional story, not a factual statement about religion, nature, science or a specific belief.\nQuestion: If every explanation led to another, would an ultimate explanation still be necessary? Share a thought if you want to. AI-generated visuals and narration. #Mystery"
    template["mystery_question"]="What is the beginning?"
    def fake(stage,system,data):
        if stage=="research":return {"claims":["Fictional premise"],"source_ids":[],"risk_notes":[]}
        if stage=="world":return {"kind":"cosmic","setting":"imagined void","technical_mechanism":"search","continuity":"same traveler","fiction_label":"FICTIONAL STORY"}
        if stage=="metaphor":return {"metaphor":"infinity","limitation":"fiction","visual_plan":["traveler"],"mappings":["journey=curiosity"]}
        if stage=="style":return {"presets":["painterly_3d"],"reason":"scale","palette":"blue","continuity":"same traveler"}
        if stage=="script":return copy.deepcopy(template)
        if stage=="voice":return {"beats":template["beats"],"voice_direction":{**template["voice_direction"],"voice_profile":{"gender":"male","register":"medium_low","tone":"warm_soothing","pace_multiplier":1.12}}}
        if stage=="scene":return {"plates_prompt":"original story stills","shot_list":["story"],"diagram":{"nodes":[],"edges":[]},"overlays":[]}
        if stage=="motion":return {"shots":[{"beat":i,"script":b["caption"],"subject":"traveler","action":"walks","technical_link":"search","start_pose":"left","end_pose":"right","camera":"track","lighting":"warm","continuity":"same traveler","still_prompt":"traveler","motion_prompt":"walk","motion_type":"translation","style_id":"painterly_3d","transition":"cut"} for i,b in enumerate(template["beats"],1)]}
        return {"decision":"pass","beats":[{"beat":i,"decision":"pass","reason":"narrative search"} for i in range(1,len(template["beats"])+1)]}
    e=creative_pipeline(idea_topics()[0],fake)["episode"]
    self.assertEqual(e["mode"],"fiction");self.assertTrue(validate_genre(e));self.assertEqual(len(narrative_indices(e)),len(e["beats"]))
    self.assertFalse(plan(e)["publish_allowed"])
    bad=copy.deepcopy(e);bad["beats"][-1]["plate"]=3
    with self.assertRaises(ValueError):validate_genre(bad)
    bad=copy.deepcopy(e);bad["research"]["source_ids"]=["fake"]
    with self.assertRaises(ValueError):validate_genre(bad)
