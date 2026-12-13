"""Curated, licence-friendly (Unsplash) visual library for smart per-article image selection."""
import re

_U = "https://images.unsplash.com/photo-{}?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600"

# tag -> (keywords, photo ids)
LIBRARY = {
    "particle-physics": (["particle", "collider", "accelerator", "boson", "higgs", "neutrino", "quark", "muon", "detector", "physics", "cern", "hadron"],
                         ["1781330168102-0f907144abc9", "1781330189305-d92d518dc28d"]),
    "atoms": (["atom", "atomic", "electron", "photon", "laser", "optics", "light", "spectroscopy", "condensed", "superconduct"],
              ["1765207633730-001e54ec6aba", "1796624439814-1c7f63848727"]),
    "quantum": (["quantum", "qubit", "entangle", "superposition", "cryogenic"],
                ["1681908571122-97f349e1ace0", "1782330298761-3e41cd894295"]),
    "ai": (["ai", "artificial", "intelligence", "machine learning", "neural network", "llm", "language model", "deep learning", "agent", "transformer", "model"],
           ["1677442135703-1787eea5ce01", "1709120395858-92f1c7c577f5", "1677442135136-760c813028c0", "1697577418970-95d99b5a55cf"]),
    "chips": (["chip", "semiconductor", "processor", "transistor", "circuit", "computing", "hardware", "silicon", "algorithm", "software", "code"],
              ["1617839625591-e5a789593135", "1461749280684-dccba630e2f6"]),
    "space": (["galaxy", "nebula", "star", "cosmic", "universe", "telescope", "jwst", "webb", "black hole", "astronom", "astrophys", "exoplanet", "planet", "space", "orbit", "dark matter"],
              ["1462331940025-496dfbfc7564", "1677357623576-7c8aab08da22", "1462332420958-a05d1e002413", "1504333638930-c8787321eee0"]),
    "robotics": (["robot", "robotic", "automation", "drone", "manufactur", "engineering", "factory", "autonomous", "actuator"],
                 ["1716191299980-a6e8827ba10b", "1555255707-c07966088b7b", "1655393001768-d946c97d6fd1", "1647427060118-4911c9821b82"]),
    "materials": (["material", "crystal", "graphene", "alloy", "polymer", "metamaterial", "nanomaterial", "perovskite", "ceramic", "surface", "2d"],
                  ["1781707382609-d04871926fc5", "1765958922184-922d9407a143", "1780775569876-667d58438b47", "1781707330244-01e1f4a3568f"]),
    "energy": (["energy", "solar", "wind", "battery", "renewable", "grid", "fusion", "hydrogen", "power", "photovoltaic", "electricity"],
               ["1595437193398-f24279553f4f", "1762381157076-4872b31961e0", "1762381157166-f51ac99ab412"]),
    "genetics": (["dna", "gene", "genome", "genetic", "crispr", "rna", "protein", "cell", "biology", "molecular", "evolution", "species", "bacteria", "virus"],
                 ["1643780668909-580822430155", "1633167606207-d840b5070fc2", "1732046801426-f32529468176", "1637929476734-bd7f5f78e40a"]),
    "chemistry": (["chemistry", "chemical", "molecule", "catalyst", "reaction", "synthesis", "compound", "drug", "enzyme"],
                  ["1532094349884-543bc11b234d", "1628864005140-7770b9b8e7dd", "1725404343886-a111bc5555c1", "1554475900-0a0350e3fc7b"]),
    "neuroscience": (["brain", "neuron", "neural", "cognitive", "memory", "neuroscience", "alzheimer", "parkinson", "sleep", "mental", "cortex"],
                     ["1711409645921-ef3db0501f96", "1719650592946-55163c4994cb", "1716833322990-acbeae5cc3eb", "1507413245164-6160d8298b31"]),
    "climate": (["climate", "glacier", "ice", "ocean", "warming", "carbon", "earth", "arctic", "antarctic", "sea level", "weather", "emission", "geolog", "volcano"],
                ["1493329025335-18542a61595f", "1618336174403-79bfae755448", "1582033665011-60ccbb964168", "1470520518831-10005602ab67"]),
    "medicine": (["medical", "medicine", "clinical", "patient", "disease", "cancer", "therapy", "vaccine", "health", "hospital", "trial", "treatment", "immune"],
                 ["1770221797869-81e508282ac4", "1579154204601-01588f351e67", "1779827734671-56cccbaf9abf"]),
}

CATEGORY_TAG = {
    "physics": "particle-physics", "ai": "ai", "space": "space", "engineering": "robotics",
    "materials": "materials", "energy": "energy", "life-science": "genetics", "chemistry": "chemistry",
    "neuroscience": "neuroscience", "earth-climate": "climate",
}

TAGS = list(LIBRARY.keys())


def _score_tag(text: str, tag: str) -> int:
    words = LIBRARY[tag][0]
    return sum(1 for w in words if re.search(r"\b" + re.escape(w), text))


def best_tag(category_slug: str, title: str = "", topics=None, ai_tag: str = None) -> str:
    if ai_tag in LIBRARY:
        return ai_tag
    text = f"{title} {' '.join(topics or [])}".lower()
    scored = sorted(((_score_tag(text, t), t) for t in TAGS), reverse=True)
    if scored and scored[0][0] > 0:
        return scored[0][1]
    return CATEGORY_TAG.get(category_slug, "atoms")


def pick_image(tag: str, recent_urls=None) -> str:
    """Return the least-recently-used image for the tag so consecutive articles vary."""
    recent = list(recent_urls or [])
    urls = [_U.format(pid) for pid in LIBRARY[tag][1]]
    unused = [u for u in urls if u not in recent]
    if unused:
        return unused[0]
    return max(urls, key=recent.index)


async def smart_image(db, category_slug, title="", topics=None, ai_tag=None):
    tag = best_tag(category_slug, title, topics, ai_tag)
    recent = await db.articles.find({"image_tag": tag}, {"_id": 0, "image_url": 1}).sort("created_at", -1).limit(8).to_list(8)
    return tag, pick_image(tag, [r["image_url"] for r in recent])


async def backfill_images(db, only_defaults=True):
    """Assign smart images to auto-ingested articles still using a source default image."""
    query = {"auto_ingested": True}
    if only_defaults:
        query["image_tag"] = {"$exists": False}
    arts = await db.articles.find(query, {"_id": 0, "slug": 1, "category_slug": 1, "title": 1, "topics": 1}).sort("created_at", 1).to_list(5000)
    for a in arts:
        tag, url = await smart_image(db, a.get("category_slug"), a.get("title", ""), a.get("topics"))
        await db.articles.update_one({"slug": a["slug"]}, {"$set": {"image_url": url, "image_tag": tag}})
    return len(arts)
