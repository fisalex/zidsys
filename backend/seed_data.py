"""ZIDSYS demo/seed content. Clearly marked demo data (is_demo=True).
Populates categories, sources, topics, trends and demo articles on first run."""
from datetime import datetime, timezone, timedelta

# --- Image pool (Unsplash, scientific imagery) ---
IMG = {
    "physics_1": "https://images.unsplash.com/photo-1781330168411-1518d821903c?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "physics_2": "https://images.unsplash.com/photo-1597207837475-ea1f19435b50?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "physics_3": "https://images.unsplash.com/photo-1766297247924-6638d54e7c89?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "ai_1": "https://images.unsplash.com/photo-1697577418970-95d99b5a55cf?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "ai_2": "https://images.unsplash.com/photo-1677442135703-1787eea5ce01?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "ai_3": "https://images.unsplash.com/photo-1674027444485-cec3da58eef4?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "space_1": "https://images.unsplash.com/photo-1677926405168-fa86268b7295?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "space_2": "https://images.unsplash.com/photo-1679615845580-8691c78fd7d3?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "space_3": "https://images.unsplash.com/photo-1610296669228-602fa827fc1f?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "eng_1": "https://images.unsplash.com/photo-1784821856280-401b76b03266?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "eng_2": "https://images.unsplash.com/photo-1694903089438-bf28d4697d9a?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "eng_3": "https://images.unsplash.com/photo-1601237660525-989b82ac1328?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "mat_1": "https://images.unsplash.com/photo-1745237497721-5e6c13a171ac?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "mat_2": "https://images.unsplash.com/photo-1601237660525-989b82ac1328?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "mat_3": "https://images.unsplash.com/photo-1581093450725-0a13a6d122d6?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "energy_1": "https://images.unsplash.com/photo-1781330168411-1518d821903c?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "energy_2": "https://images.unsplash.com/photo-1765207633730-001e54ec6aba?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "energy_3": "https://images.unsplash.com/photo-1601237660525-989b82ac1328?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "life_1": "https://images.unsplash.com/photo-1633167606207-d840b5070fc2?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "life_2": "https://images.unsplash.com/photo-1637929476734-bd7f5f78e40a?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "life_3": "https://images.unsplash.com/photo-1614935151651-0bea6508db6b?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "chem_1": "https://images.unsplash.com/photo-1603126857599-f6e157fa2fe6?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "chem_2": "https://images.unsplash.com/photo-1656331797721-b593b8f00297?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "chem_3": "https://images.unsplash.com/photo-1581093577421-f561a654a353?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "neuro_1": "https://images.unsplash.com/photo-1711409645921-ef3db0501f96?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "neuro_2": "https://images.unsplash.com/photo-1711409664431-4e7914ac2370?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "neuro_3": "https://images.unsplash.com/photo-1679639539537-0d2e452890f7?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "earth_1": "https://images.unsplash.com/photo-1708738793054-32b71e3fc822?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "earth_2": "https://images.unsplash.com/photo-1614730321146-b6fa6a46bcb4?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
    "earth_3": "https://images.unsplash.com/photo-1446776811953-b23d57bd21aa?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600",
}

CATEGORIES = [
    {"name": "Physics", "slug": "physics", "icon": "Atom", "accent": "cyan",
     "description": "Quantum mechanics, particle physics, condensed matter and the fundamental laws of the universe."},
    {"name": "AI & Computing", "slug": "ai", "icon": "Cpu", "accent": "violet",
     "description": "Artificial intelligence, machine learning, quantum and classical computing architectures."},
    {"name": "Space", "slug": "space", "icon": "Rocket", "accent": "indigo",
     "description": "Astronomy, astrophysics, planetary science and the exploration of the cosmos."},
    {"name": "Engineering", "slug": "engineering", "icon": "Cog", "accent": "teal",
     "description": "Robotics, systems engineering and the machines that turn science into capability."},
    {"name": "Materials", "slug": "materials", "icon": "Layers", "accent": "blue",
     "description": "Nanomaterials, metamaterials, superconductors and next-generation materials science."},
    {"name": "Energy", "slug": "energy", "icon": "Zap", "accent": "amber",
     "description": "Fusion, batteries, solar and the science powering a sustainable future."},
    {"name": "Life Science", "slug": "life-science", "icon": "Dna", "accent": "emerald",
     "description": "Genomics, molecular biology, medicine and the science of living systems."},
    {"name": "Chemistry", "slug": "chemistry", "icon": "FlaskConical", "accent": "rose",
     "description": "Molecular chemistry, catalysis, synthesis and chemical discovery."},
    {"name": "Neuroscience", "slug": "neuroscience", "icon": "Brain", "accent": "pink",
     "description": "The brain, cognition, neural interfaces and the frontiers of the mind."},
    {"name": "Earth & Climate", "slug": "earth-climate", "icon": "Globe", "accent": "green",
     "description": "Climate science, geophysics, oceans and the systems of our planet."},
]

SOURCES = [
    {"name": "NASA", "website": "https://www.nasa.gov", "rss_url": "https://www.nasa.gov/rss/dyn/breaking_news.rss", "api_url": "", "category": "Space", "active": True, "reliability_score": 98},
    {"name": "ESA", "website": "https://www.esa.int", "rss_url": "https://www.esa.int/rssfeed/Our_Activities", "api_url": "", "category": "Space", "active": True, "reliability_score": 97},
    {"name": "CERN", "website": "https://home.cern", "rss_url": "", "api_url": "", "category": "Physics", "active": True, "reliability_score": 98},
    {"name": "arXiv", "website": "https://arxiv.org", "rss_url": "http://export.arxiv.org/rss/physics", "api_url": "http://export.arxiv.org/api/query", "category": "Physics", "active": True, "reliability_score": 90},
    {"name": "PubMed", "website": "https://pubmed.ncbi.nlm.nih.gov", "rss_url": "", "api_url": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/", "category": "Life Science", "active": True, "reliability_score": 96},
    {"name": "IEEE Spectrum", "website": "https://spectrum.ieee.org", "rss_url": "https://spectrum.ieee.org/rss/fulltext", "api_url": "", "category": "Engineering", "active": True, "reliability_score": 92},
    {"name": "Nature", "website": "https://www.nature.com", "rss_url": "https://www.nature.com/nature.rss", "api_url": "", "category": "Life Science", "active": True, "reliability_score": 97},
    {"name": "Science (AAAS)", "website": "https://www.science.org", "rss_url": "https://www.science.org/rss/news_current.xml", "api_url": "", "category": "Physics", "active": True, "reliability_score": 97},
    {"name": "MIT Technology Review", "website": "https://www.technologyreview.com", "rss_url": "https://www.technologyreview.com/feed/", "api_url": "", "category": "AI & Computing", "active": True, "reliability_score": 90},
    {"name": "Quanta Magazine", "website": "https://www.quantamagazine.org", "rss_url": "https://www.quantamagazine.org/feed/", "api_url": "", "category": "Physics", "active": False, "reliability_score": 93},
]

TOPICS = [
    "Quantum Computing", "Fusion Energy", "AI for Drug Discovery", "Quantum Sensing",
    "Brain-Computer Interfaces", "Advanced Semiconductors", "Solid-State Batteries",
    "Gravitational Waves", "CRISPR", "Exoplanets", "Superconductors", "Neuromorphic Computing",
]

TRENDS = [
    {"topic": "Quantum Computing", "trend_score": 96, "article_count": 42, "growth": 23, "indicator": "up",
     "related": ["Quantum Sensing", "Superconductors"]},
    {"topic": "AI for Drug Discovery", "trend_score": 91, "article_count": 38, "growth": 31, "indicator": "up",
     "related": ["CRISPR", "Neuromorphic Computing"]},
    {"topic": "Fusion Energy", "trend_score": 88, "article_count": 29, "growth": 18, "indicator": "up",
     "related": ["Superconductors", "Advanced Semiconductors"]},
    {"topic": "Quantum Sensing", "trend_score": 82, "article_count": 21, "growth": 27, "indicator": "up",
     "related": ["Quantum Computing", "Gravitational Waves"]},
    {"topic": "Solid-State Batteries", "trend_score": 79, "article_count": 24, "growth": 12, "indicator": "up",
     "related": ["Advanced Semiconductors"]},
    {"topic": "Brain-Computer Interfaces", "trend_score": 76, "article_count": 19, "growth": 15, "indicator": "up",
     "related": ["Neuromorphic Computing"]},
    {"topic": "Advanced Semiconductors", "trend_score": 74, "article_count": 27, "growth": 9, "indicator": "up",
     "related": ["Quantum Computing"]},
    {"topic": "Exoplanets", "trend_score": 68, "article_count": 16, "growth": 4, "indicator": "flat",
     "related": ["Gravitational Waves"]},
    {"topic": "CRISPR", "trend_score": 64, "article_count": 14, "growth": -3, "indicator": "down",
     "related": ["AI for Drug Discovery"]},
    {"topic": "Superconductors", "trend_score": 61, "article_count": 12, "growth": 6, "indicator": "up",
     "related": ["Quantum Computing", "Fusion Energy"]},
]


def _c(what, why, science, next_, limits):
    return {
        "what_happened": what,
        "why_it_matters": why,
        "the_science": science,
        "what_comes_next": next_,
        "limitations": limits,
    }


# (title, slug, category_slug, category_name, source, source_url, image, tldr, authors, topics, reading_time, content, explained-extras or None, featured)
_A = [
    # PHYSICS
    ("Room-Temperature Quantum Coherence Sustained for a Record Interval", "room-temperature-quantum-coherence-record", "physics", "Physics", "CERN", "https://home.cern", IMG["physics_1"],
     "A demonstration platform maintained quantum coherence at room temperature far longer than previous approaches, easing one of quantum technology's hardest constraints.",
     ["Dr. Elena Vasquez", "Dr. Marcus Chen"], ["Quantum Computing", "Quantum Sensing"], 6,
     _c("Researchers reported a solid-state platform that preserved delicate quantum states at ambient temperature for an interval far exceeding comparable demonstrations, without dilution refrigeration.",
        "Most quantum devices need extreme cooling, which is expensive and hard to scale. Extending coherence at room temperature could make quantum sensors and processors far more practical and portable.",
        "The team engineered defect centers in a wide-bandgap crystal and used dynamical decoupling pulse sequences to shield spins from environmental noise, suppressing decoherence pathways that normally destroy quantum information within microseconds.",
        "Next steps involve scaling from single qubits to coupled arrays and integrating photonic readout so the platform can be tested in real sensing and communication tasks.",
        "The result is a controlled laboratory demonstration; coherence times, while a record for the approach, remain below what large-scale computation would require, and reproducibility across fabrication batches is unverified."),
     None, True),
    ("Precision Measurement Tightens Limits on a Fifth Fundamental Force", "precision-measurement-fifth-force-limits", "physics", "Physics", "Science (AAAS)", "https://www.science.org", IMG["physics_2"],
     "A tabletop experiment placed some of the strictest constraints yet on hypothetical short-range forces beyond the Standard Model.",
     ["Dr. Priya Nair"], ["Gravitational Waves", "Quantum Sensing"], 5,
     _c("A high-precision torsion experiment searched for deviations from known physics at sub-millimeter distances and found none, tightening bounds on proposed new interactions.",
        "Any confirmed new force would reshape fundamental physics. Even null results are valuable: they rule out theoretical models and guide where future searches should look.",
        "The apparatus measured minuscule forces between closely spaced test masses using a torsion pendulum isolated from vibration and electromagnetic noise, comparing results against Standard Model predictions.",
        "The group plans to extend sensitivity by cooling the apparatus and using improved shielding to probe even shorter distance scales.",
        "Null results cannot exclude all models; systematic effects at the smallest separations remain difficult to fully characterize."),
     None, False),
    ("Topological Insulator Reveals Unexpected Edge-State Behavior", "topological-insulator-edge-state", "physics", "Physics", "arXiv", "https://arxiv.org", IMG["physics_3"],
     "Measurements of a layered crystal showed conducting edge channels persisting under conditions where theory predicted they should vanish.",
     ["Dr. Liu Wei", "Dr. Sofia Rossi"], ["Superconductors", "Quantum Computing"], 7,
     _c("Transport measurements on an engineered topological material found robust edge conduction surviving elevated temperatures and disorder that models expected to disrupt it.",
        "Topological edge states could carry information with low dissipation, a promising route to energy-efficient electronics and fault-tolerant quantum components.",
        "In topological insulators the bulk is insulating while symmetry-protected surface states conduct. The team mapped these states with angle-resolved spectroscopy and low-temperature transport.",
        "Researchers aim to identify the protection mechanism and test whether it can be engineered into device-ready thin films.",
        "The anomalous robustness is not yet fully explained, and sample-to-sample variation suggests hidden material factors."),
     None, False),

    # AI & COMPUTING
    ("Neuromorphic Chip Runs Vision Models at a Fraction of the Energy", "neuromorphic-chip-vision-energy", "ai", "AI & Computing", "IEEE Spectrum", "https://spectrum.ieee.org", IMG["ai_1"],
     "A brain-inspired processor executed real-time vision workloads using dramatically less power than conventional GPU hardware.",
     ["Dr. Aisha Khan"], ["Neuromorphic Computing", "Advanced Semiconductors"], 6,
     _c("Engineers demonstrated a neuromorphic processor that performed object recognition in real time while drawing a small fraction of the energy a comparable GPU pipeline would require.",
        "AI's energy footprint is growing rapidly. Chips that compute more like biological neurons could enable always-on intelligence in devices without the power and cooling burdens of data-center hardware.",
        "The chip uses spiking neural networks where computation is event-driven: neurons fire only when inputs cross a threshold, so idle circuitry consumes almost no power, unlike synchronous clocked architectures.",
        "The team plans to expand the model library and benchmark against standardized workloads to quantify gains across diverse tasks.",
        "Programming spiking networks remains difficult, tooling is immature, and accuracy on complex tasks still trails mature deep-learning stacks."),
     None, False),
    ("Machine-Learning Model Predicts Protein Interactions From Sequence Alone", "ml-protein-interactions-sequence", "ai", "AI & Computing", "Nature", "https://www.nature.com", IMG["ai_2"],
     "A new model inferred how proteins bind to one another directly from amino-acid sequences, accelerating a traditionally slow experimental step.",
     ["Dr. Tomas Berg", "Dr. Grace Okafor"], ["AI for Drug Discovery", "CRISPR"], 7,
     _c("A deep-learning system predicted protein-protein interaction interfaces from sequence data, matching many experimentally determined structures in benchmark tests.",
        "Understanding how proteins interact is central to drug design and disease biology. Reliable prediction could compress months of lab work into hours and expand the space of testable hypotheses.",
        "The model was trained on large structural databases and uses attention mechanisms to learn co-evolutionary signals between residues that indicate physical contact between protein partners.",
        "Researchers will validate high-confidence predictions experimentally and integrate the tool into drug-discovery pipelines.",
        "Predictions are probabilistic and can fail for novel folds or complexes underrepresented in training data; wet-lab confirmation remains essential."),
     None, False),
    ("Federated Learning Framework Trains Across Hospitals Without Sharing Data", "federated-learning-hospitals", "ai", "AI & Computing", "MIT Technology Review", "https://www.technologyreview.com", IMG["ai_3"],
     "A privacy-preserving training approach let multiple institutions collaboratively build a diagnostic model while keeping patient data local.",
     ["Dr. Hana Suzuki"], ["AI for Drug Discovery"], 5,
     _c("Multiple hospitals jointly trained a shared diagnostic model using federated learning, exchanging only model updates rather than raw patient records.",
        "Medical AI needs diverse data, but privacy rules limit sharing. Federated approaches could unlock collaboration across institutions while respecting patient confidentiality.",
        "Instead of pooling data centrally, each site trains locally and sends encrypted gradient updates to a coordinator that aggregates them into a global model, a process repeated over many rounds.",
        "Next the team will test robustness against uneven data distributions and adversarial update attacks.",
        "Federated systems can still leak information through model updates, and coordinating heterogeneous hardware across institutions is operationally complex."),
     None, False),

    # SPACE
    ("Space Telescope Captures Detailed Atmosphere of a Distant Exoplanet", "telescope-exoplanet-atmosphere", "space", "Space", "NASA", "https://www.nasa.gov", IMG["space_1"],
     "Spectroscopic observations resolved chemical signatures in the atmosphere of a planet orbiting a distant star.",
     ["Dr. Rajesh Gupta", "Dr. Emily Watson"], ["Exoplanets", "Gravitational Waves"], 6,
     _c("Astronomers used transit spectroscopy to detect specific molecules in the atmosphere of a gas-giant exoplanet, building a detailed chemical profile of a world light-years away.",
        "Characterizing exoplanet atmospheres helps answer whether other worlds could host conditions relevant to life and refines our models of how planetary systems form.",
        "As the planet crossed its star, starlight filtered through its atmosphere; absorption features imprinted on that light revealed which molecules were present and at what abundance.",
        "Follow-up observations will target smaller, rockier planets where atmospheric detection is far more challenging.",
        "Atmospheric retrievals depend on model assumptions, and faint signals from small planets remain near the limits of current instruments."),
     None, False),
    ("Radio Survey Maps Thousands of Previously Unseen Galaxies", "radio-survey-unseen-galaxies", "space", "Space", "ESA", "https://www.esa.int", IMG["space_2"],
     "A deep radio survey cataloged a vast population of faint galaxies invisible to optical telescopes.",
     ["Dr. Nadia Ali"], ["Exoplanets"], 5,
     _c("A wide-field radio survey detected thousands of faint galaxies, many obscured by dust and undetectable at optical wavelengths, dramatically expanding existing catalogs.",
        "Radio surveys reveal star formation and black-hole activity hidden from optical view, filling gaps in our picture of how galaxies grow over cosmic time.",
        "Radio interferometers combine signals from many antennas to synthesize a large virtual aperture, achieving the resolution and sensitivity needed to detect distant, faint sources.",
        "The catalog will be cross-matched with optical and infrared data to classify the newly found galaxies.",
        "Radio source identification can be ambiguous, and matching faint detections across wavelengths is error-prone."),
     None, False),
    ("Mission Concept Aims to Sample a Near-Earth Asteroid's Interior", "mission-sample-asteroid-interior", "space", "Space", "NASA", "https://www.nasa.gov", IMG["space_3"],
     "A proposed mission would return subsurface material from an asteroid to study the early solar system.",
     ["Dr. Carlos Mendez"], ["Exoplanets"], 4,
     _c("Engineers detailed a mission concept designed to retrieve material from beneath an asteroid's surface, where pristine ancient material may be preserved.",
        "Asteroids are time capsules from the solar system's birth. Subsurface samples, shielded from space weathering, could reveal the chemistry that predated the planets.",
        "The concept combines a penetrating sampler with autonomous navigation to operate in microgravity, where anchoring and drilling are notoriously difficult.",
        "The team is refining the sampling mechanism and seeking mission approval and funding.",
        "This is an early-stage concept, not an approved mission; microgravity drilling has significant unproven engineering risk."),
     None, False),

    # ENGINEERING
    ("Soft Robotic Gripper Handles Delicate Objects Without Damage", "soft-robotic-gripper-delicate", "engineering", "Engineering", "IEEE Spectrum", "https://spectrum.ieee.org", IMG["eng_1"],
     "A compliant robotic hand manipulated fragile items using pressure-adaptive materials and tactile feedback.",
     ["Dr. Yuki Tanaka"], ["Advanced Semiconductors"], 5,
     _c("Researchers built a soft gripper that grasped fragile and irregular objects by conforming to their shape and modulating grip force via embedded tactile sensors.",
        "Rigid robots struggle with delicate or variable objects. Soft robotics could expand automation into agriculture, healthcare and logistics where gentleness matters.",
        "The gripper uses pneumatically actuated elastomer fingers with distributed pressure sensors, allowing closed-loop control that adjusts force in real time to avoid crushing objects.",
        "The team will improve durability and integrate the gripper with mobile manipulation platforms.",
        "Soft actuators wear over repeated cycles, and precise control of compliant structures remains harder than for rigid systems."),
     None, False),
    ("Additive Manufacturing Produces Fully Dense Metal Lattices", "additive-manufacturing-metal-lattices", "engineering", "Engineering", "Nature", "https://www.nature.com", IMG["eng_2"],
     "A refined printing process yielded lightweight metal lattice structures with minimal internal defects.",
     ["Dr. Anders Holm"], ["Advanced Semiconductors", "Solid-State Batteries"], 6,
     _c("Engineers tuned a metal additive-manufacturing process to print intricate lattice geometries that are strong, lightweight and largely free of the porosity that usually weakens printed metals.",
        "Lightweight, strong lattices could reduce material use and mass in aerospace, medical implants and vehicles, improving efficiency and performance.",
        "By optimizing laser power, scan strategy and powder characteristics, the team controlled the melt pool to minimize trapped gas and incomplete fusion during layer-by-layer building.",
        "Next they will map process parameters across more alloys and validate fatigue performance under load.",
        "Qualifying printed metal parts for safety-critical use requires extensive certification, and process consistency at scale is unproven."),
     None, False),
    ("Autonomous Inspection Drones Detect Structural Fatigue Early", "autonomous-drones-structural-fatigue", "engineering", "Engineering", "IEEE Spectrum", "https://spectrum.ieee.org", IMG["eng_3"],
     "A drone system combined computer vision and vibration analysis to flag early signs of wear in bridges and towers.",
     ["Dr. Fatima Zahra"], ["Neuromorphic Computing"], 4,
     _c("A team deployed autonomous drones that inspected large structures and identified early-stage fatigue cracks using combined visual and vibration sensing.",
        "Aging infrastructure is a global safety challenge. Automated inspection could catch failures before they become dangerous and reduce costly manual surveys.",
        "The drones capture high-resolution imagery and surface vibration data, then apply machine-learning models trained to recognize crack patterns and anomalous resonance signatures.",
        "The group plans field trials across varied structures and weather conditions.",
        "Detection accuracy depends on training data coverage, and adverse weather limits drone operation and sensing quality."),
     None, False),

    # MATERIALS
    ("Engineered Metamaterial Bends Sound Around Objects", "metamaterial-bends-sound", "materials", "Materials", "Science (AAAS)", "https://www.science.org", IMG["mat_1"],
     "A structured material redirected acoustic waves to create a localized zone of silence.",
     ["Dr. Ingrid Larsen"], ["Superconductors"], 5,
     _c("Researchers designed an acoustic metamaterial whose micro-structure steered sound waves around a target region, effectively cloaking it from certain frequencies.",
        "Controlling sound at will could improve noise reduction, medical ultrasound and underwater acoustics, and demonstrates principles extendable to other wave types.",
        "Metamaterials derive properties from geometry rather than composition; carefully arranged sub-wavelength units create effective properties, here guiding acoustic energy along engineered paths.",
        "The team aims to broaden the effective frequency range and build tunable versions.",
        "The effect currently works over a limited frequency band, and fabrication at larger scales is challenging."),
     None, False),
    ("Two-Dimensional Material Shows Tunable Magnetism", "2d-material-tunable-magnetism", "materials", "Materials", "arXiv", "https://arxiv.org", IMG["mat_2"],
     "An atomically thin crystal exhibited magnetic properties that could be switched with an electric field.",
     ["Dr. Sun Li"], ["Superconductors", "Advanced Semiconductors"], 6,
     _c("Scientists observed that a two-dimensional magnetic material's magnetism could be turned on and modulated using an applied electric field rather than a magnetic one.",
        "Electrically controllable magnetism at the atomic scale could enable ultra-dense, low-power memory and new spintronic devices.",
        "In these van der Waals crystals, magnetic order emerges from electron spins in a single atomic layer; gating changes carrier density and thereby the magnetic coupling between spins.",
        "Researchers will explore operating temperatures and integration with existing semiconductor processes.",
        "Effects currently require low temperatures, and maintaining stable 2D magnetism at room temperature remains unsolved."),
     None, False),
    ("Self-Healing Polymer Recovers Strength After Repeated Damage", "self-healing-polymer", "materials", "Materials", "Nature", "https://www.nature.com", IMG["mat_3"],
     "A new polymer autonomously repaired cuts and regained most of its mechanical strength.",
     ["Dr. Maria Santos"], ["Solid-State Batteries"], 4,
     _c("Chemists synthesized a polymer that repaired physical damage on its own, recovering most of its original strength after multiple cut-and-heal cycles.",
        "Self-healing materials could extend product lifetimes, reduce waste and improve safety in coatings, electronics and structural components.",
        "The polymer contains reversible bonds that reform when damaged surfaces are brought back into contact, driven by molecular mobility and dynamic chemistry.",
        "The team will test performance under real-world stress, temperature and moisture conditions.",
        "Healing requires specific conditions and time, and repeated cycles gradually degrade full recovery."),
     None, False),

    # ENERGY
    ("Fusion Experiment Sustains Plasma Longer With New Control Method", "fusion-plasma-control-method", "energy", "Energy", "Science (AAAS)", "https://www.science.org", IMG["energy_1"],
     "A refined magnetic control scheme kept fusion plasma stable for a longer confinement interval.",
     ["Dr. Robert King", "Dr. Yara Haddad"], ["Fusion Energy", "Superconductors"], 7,
     _c("A fusion research team used an improved feedback control strategy to suppress instabilities, sustaining a hot, confined plasma for a longer interval than their prior runs.",
        "Fusion promises abundant low-carbon energy, but keeping plasma stable and confined is a central obstacle. Better control brings sustained operation incrementally closer.",
        "The device confines ionized gas at extreme temperatures using magnetic fields; the new method senses emerging instabilities and adjusts fields in real time to keep the plasma from disrupting.",
        "The team will push toward longer pulses and higher performance while studying heat and particle exhaust.",
        "This is a research milestone, not net-energy production; the physics of reaching a self-sustaining reaction at scale remains unsolved."),
     None, False),
    ("Solid-State Battery Prototype Survives Thousands of Fast-Charge Cycles", "solid-state-battery-fast-charge", "energy", "Energy", "Nature", "https://www.nature.com", IMG["energy_2"],
     "A lab prototype retained most of its capacity after thousands of rapid charging cycles.",
     ["Dr. Kenji Mori"], ["Solid-State Batteries", "Advanced Semiconductors"], 6,
     _c("Researchers reported a solid-state battery cell that endured thousands of fast-charge cycles while retaining most of its capacity, addressing a key durability concern.",
        "Solid-state batteries could offer higher energy density and improved safety over liquid-electrolyte cells, important for electric vehicles and grid storage.",
        "Solid electrolytes replace flammable liquids and can suppress the metallic dendrites that degrade cells; the team engineered stable interfaces to maintain contact during rapid ion transport.",
        "The next challenge is scaling from small cells to manufacturable formats without losing performance.",
        "Results are from lab-scale cells; manufacturing solid-state batteries at commercial scale and cost remains a major hurdle."),
     None, False),
    ("Perovskite-Silicon Tandem Solar Cell Reaches New Efficiency in Lab", "perovskite-silicon-tandem-efficiency", "energy", "Energy", "Science (AAAS)", "https://www.science.org", IMG["energy_3"],
     "A layered solar cell design converted a higher share of sunlight to electricity in laboratory testing.",
     ["Dr. Amara Diallo"], ["Solid-State Batteries"], 5,
     _c("A tandem cell stacking a perovskite layer on silicon achieved a higher laboratory conversion efficiency than either material alone typically reaches.",
        "More efficient solar cells mean more power from the same area, lowering the cost and land footprint of solar energy.",
        "The perovskite top layer captures high-energy photons while silicon absorbs lower-energy light; stacking them harvests a broader slice of the solar spectrum than a single material.",
        "Work continues on improving perovskite stability and demonstrating durability outdoors.",
        "Perovskites degrade under heat, moisture and light over time; long-term outdoor stability is the central unsolved problem."),
     None, False),

    # LIFE SCIENCE
    ("Gene-Editing Approach Corrects a Mutation in Lab-Grown Cells", "gene-editing-corrects-mutation", "life-science", "Life Science", "Nature", "https://www.nature.com", IMG["life_1"],
     "A precise editing technique corrected a disease-linked mutation in cultured human cells.",
     ["Dr. Sarah Goldberg", "Dr. Ravi Menon"], ["CRISPR", "AI for Drug Discovery"], 7,
     _c("Scientists used a refined gene-editing method to correct a specific disease-associated mutation in laboratory-grown human cells with high precision and few off-target changes.",
        "Correcting the root genetic cause of disease could one day treat conditions that currently have only symptomatic therapies. Precision and safety are prerequisites for any clinical use.",
        "The approach edits DNA at a targeted site guided by a programmable molecule, using a mechanism designed to minimize unintended edits elsewhere in the genome.",
        "Researchers will study efficiency and safety in more complex models before any consideration of clinical translation.",
        "This is early cell-culture work; delivery into the body, long-term safety and off-target effects remain unresolved and clinical use is far off."),
     None, True),
    ("Single-Cell Atlas Maps Diversity of Immune Cells in Tissue", "single-cell-atlas-immune-cells", "life-science", "Life Science", "PubMed", "https://pubmed.ncbi.nlm.nih.gov", IMG["life_2"],
     "A detailed cellular atlas revealed unexpected diversity among immune cells in healthy tissue.",
     ["Dr. Lena Fischer"], ["CRISPR"], 6,
     _c("Using single-cell sequencing, researchers built a high-resolution atlas of immune cells in tissue, uncovering subpopulations not clearly distinguished by earlier methods.",
        "Understanding immune-cell diversity is key to fighting infection, cancer and autoimmune disease, and helps interpret why individuals respond differently to therapies.",
        "Single-cell RNA sequencing measures gene activity in thousands of individual cells, allowing computational grouping of cells into distinct types and states based on expression patterns.",
        "The team will map how these populations change in disease and with treatment.",
        "Atlases capture snapshots; linking cell states to function requires further experiments, and tissue sampling may not represent whole-organ diversity."),
     None, False),
    ("Engineered Microbe Produces a Valuable Compound From Waste", "engineered-microbe-waste-compound", "life-science", "Life Science", "Nature", "https://www.nature.com", IMG["life_3"],
     "A modified microorganism converted an industrial waste stream into a useful chemical.",
     ["Dr. Omar Farouk"], ["AI for Drug Discovery"], 5,
     _c("Bioengineers reprogrammed a microbe's metabolism so it consumed an inexpensive waste feedstock and produced a commercially valuable compound.",
        "Turning waste into useful products could reduce pollution and reliance on petroleum-derived chemicals, supporting a circular bioeconomy.",
        "The team introduced and tuned enzymatic pathways so the organism could take up the feedstock and route its carbon toward the desired product rather than growth alone.",
        "Scaling from flask to industrial fermentation while maintaining yield is the next milestone.",
        "Laboratory yields often drop at industrial scale, and engineered strains can lose modifications over generations."),
     None, False),

    # CHEMISTRY
    ("Catalyst Splits Water Using Abundant Metals Instead of Rare Ones", "catalyst-splits-water-abundant-metals", "chemistry", "Chemistry", "Science (AAAS)", "https://www.science.org", IMG["chem_1"],
     "A new catalyst produced hydrogen from water using earth-abundant elements in place of scarce precious metals.",
     ["Dr. Chloe Dubois"], ["Fusion Energy", "Solid-State Batteries"], 6,
     _c("Chemists developed a water-splitting catalyst built from common, inexpensive metals that performed comparably to catalysts relying on rare precious metals.",
        "Green hydrogen depends on efficient, affordable catalysts. Replacing scarce metals could lower cost and improve the scalability of clean hydrogen production.",
        "Electrocatalysts lower the energy needed to split water into hydrogen and oxygen; the team engineered the catalyst's structure and composition to expose highly active sites using abundant elements.",
        "Durability testing under industrial conditions and integration into electrolyzers come next.",
        "Long-term stability under continuous operation is unproven, and performance can degrade outside idealized lab conditions."),
     None, False),
    ("Computational Screening Finds Promising Molecules for Carbon Capture", "computational-screening-carbon-capture", "chemistry", "Chemistry", "MIT Technology Review", "https://www.technologyreview.com", IMG["chem_2"],
     "High-throughput simulations identified candidate materials that selectively bind carbon dioxide.",
     ["Dr. Victor Petrov"], ["AI for Drug Discovery"], 5,
     _c("Researchers computationally screened a vast library of porous materials and identified several candidates predicted to capture carbon dioxide selectively and efficiently.",
        "Removing CO2 from emissions and air is part of climate strategy. Faster discovery of effective, low-cost sorbents could accelerate deployment.",
        "Simulations model how gas molecules interact with a material's pores, predicting capacity and selectivity so experimentalists can prioritize the most promising candidates to synthesize.",
        "Top candidates will be synthesized and tested to confirm the computational predictions.",
        "Predictions require experimental validation, and real-world factors like humidity and impurities can undermine laboratory performance."),
     None, False),
    ("New Synthesis Route Cuts Waste in Making a Common Pharmaceutical", "green-synthesis-pharmaceutical", "chemistry", "Chemistry", "Nature", "https://www.nature.com", IMG["chem_3"],
     "A redesigned reaction pathway reduced solvent use and byproducts in producing a widely used drug molecule.",
     ["Dr. Julia Mwangi"], ["AI for Drug Discovery"], 4,
     _c("Chemists devised a shorter, cleaner synthesis route for a common drug molecule, cutting solvent use and hazardous byproducts compared with the conventional process.",
        "Greener chemistry reduces the environmental cost and expense of manufacturing medicines, and can improve safety for workers and communities.",
        "By replacing steps with catalytic reactions and safer reagents, the team lowered the process mass intensity while maintaining product purity and yield.",
        "The route will be evaluated for scale-up and regulatory considerations.",
        "Adopting new pharmaceutical processes requires extensive validation, and scale-up can reveal unforeseen challenges."),
     None, False),

    # NEUROSCIENCE
    ("Brain-Computer Interface Lets User Control a Cursor by Imagining Movement", "bci-cursor-imagined-movement", "neuroscience", "Neuroscience", "Nature", "https://www.nature.com", IMG["neuro_1"],
     "A participant controlled an on-screen cursor smoothly using decoded neural activity associated with imagined motion.",
     ["Dr. Daniel Cohen", "Dr. Mei Lin"], ["Brain-Computer Interfaces", "Neuromorphic Computing"], 7,
     _c("Researchers decoded neural signals related to intended movement and translated them into smooth, real-time control of a computer cursor by a study participant.",
        "Brain-computer interfaces could restore communication and control for people with paralysis, and deepen our understanding of how the brain encodes intention.",
        "Electrodes record activity from motor-related brain regions; machine-learning decoders map patterns of neural firing onto intended cursor movements, adapting as the user practices.",
        "The team will work toward more degrees of freedom and longer-term stability of the interface.",
        "Invasive recordings raise surgical and durability concerns, signals can drift over time, and results come from a small number of participants."),
     None, False),
    ("Study Maps How Sleep Stages Support Different Types of Memory", "sleep-stages-memory-mapping", "neuroscience", "Neuroscience", "PubMed", "https://pubmed.ncbi.nlm.nih.gov", IMG["neuro_2"],
     "Experiments linked specific sleep stages to the consolidation of distinct kinds of memory.",
     ["Dr. Sophie Martin"], ["Brain-Computer Interfaces"], 5,
     _c("A study tracked brain activity across sleep and found that different sleep stages appeared to support the consolidation of different memory types.",
        "Understanding how sleep strengthens memory could inform education, treatments for memory disorders and strategies for cognitive health.",
        "Researchers recorded brain rhythms during sleep and correlated features of specific stages with participants' later performance on memory tasks learned before sleeping.",
        "Follow-up work will test whether targeted stimulation during sleep can enhance consolidation.",
        "Correlation does not prove causation, individual variation is large, and laboratory sleep may differ from natural sleep."),
     None, False),
    ("Organoid Model Reveals Early Steps of Neural Circuit Formation", "organoid-neural-circuit-formation", "neuroscience", "Neuroscience", "Nature", "https://www.nature.com", IMG["neuro_3"],
     "Lab-grown brain organoids offered a window into how neural circuits begin to wire themselves.",
     ["Dr. Isabella Conti"], ["Brain-Computer Interfaces"], 6,
     _c("Scientists used brain organoids to observe early stages of neural circuit formation, capturing how cells organize and begin forming connections.",
        "Organoids provide an ethical, accessible model for studying human brain development and disorders that are hard to investigate directly.",
        "Organoids are three-dimensional tissues grown from stem cells that self-organize into structures resembling parts of the developing brain, allowing observation of processes over time.",
        "Researchers aim to model specific developmental conditions and test interventions.",
        "Organoids lack full brain complexity, vasculature and sensory input, so findings may not fully translate to intact brains."),
     None, False),

    # EARTH & CLIMATE
    ("Satellite Data Reveals Faster-Than-Expected Change in Ocean Currents", "satellite-ocean-currents-change", "earth-climate", "Earth & Climate", "ESA", "https://www.esa.int", IMG["earth_1"],
     "Long-term satellite observations detected shifts in major ocean currents relevant to climate.",
     ["Dr. Thomas Anderson", "Dr. Aisha Rahman"], ["Fusion Energy"], 6,
     _c("Analysis of long-term satellite data indicated measurable shifts in the strength and position of major ocean currents over recent decades.",
        "Ocean currents move heat around the planet and shape regional climate. Detecting changes early improves climate models and preparedness.",
        "Satellites measure sea-surface height, temperature and other variables; combining these over years lets scientists infer how large-scale circulation is evolving.",
        "Researchers will integrate the findings into models to project future impacts.",
        "Satellite records are relatively short for climate timescales, and attributing changes to specific causes involves uncertainty."),
     None, False),
    ("High-Resolution Model Improves Regional Rainfall Prediction", "high-resolution-rainfall-model", "earth-climate", "Earth & Climate", "Science (AAAS)", "https://www.science.org", IMG["earth_2"],
     "A finer-grained climate model produced more accurate regional precipitation forecasts in tests.",
     ["Dr. Helena Kruger"], ["AI for Drug Discovery"], 5,
     _c("Climate scientists developed a higher-resolution model that reproduced regional rainfall patterns more accurately than coarser models in validation tests.",
        "Better regional forecasts help communities plan for floods, droughts and agriculture as the climate changes.",
        "Higher spatial resolution captures terrain and local processes that coarse models blur; combined with improved physics, this sharpens precipitation predictions.",
        "The team will extend testing to more regions and longer forecast horizons.",
        "Higher resolution demands large computing resources, and rainfall remains one of the hardest variables to predict reliably."),
     None, False),
    ("Field Study Quantifies Carbon Stored by Restored Wetlands", "restored-wetlands-carbon-storage", "earth-climate", "Earth & Climate", "Nature", "https://www.nature.com", IMG["earth_3"],
     "Measurements showed restored wetlands accumulated significant carbon over several years.",
     ["Dr. Gabriel Silva"], ["Fusion Energy"], 4,
     _c("A multi-year field study measured how much carbon restored wetlands captured and stored, finding substantial accumulation as vegetation and soils recovered.",
        "Natural carbon sinks like wetlands are part of climate mitigation. Quantifying their storage informs restoration policy and carbon accounting.",
        "Researchers measured carbon in plants, soils and gas fluxes across restored sites, comparing them with degraded and natural reference sites over time.",
        "Long-term monitoring will determine how durable the stored carbon is.",
        "Storage varies with site and climate, and wetlands can also emit methane, complicating their net climate effect."),
     None, False),
]

# Science Explained items (is_explained=True) with extra explainer fields
_EXPLAINED = [
    ("What Is Quantum Sensing?", "what-is-quantum-sensing", "physics", "Physics", IMG["physics_1"],
     "Quantum sensing exploits fragile quantum states to measure the world with extraordinary precision.",
     ["ZIDSYS Editorial"], ["Quantum Sensing", "Quantum Computing"], 5,
     {"simple": "Quantum sensors use the strange behavior of tiny particles to detect things like magnetic fields, gravity or time far more precisely than ordinary instruments.",
      "technical": "By preparing systems in superposition or entangled states and reading out how environmental interactions shift their phase, quantum sensors achieve sensitivity approaching fundamental physical limits.",
      "why": "Ultra-precise sensing enables better navigation without GPS, medical imaging, and detection of faint signals across science and industry.",
      "state": "Laboratory quantum sensors already outperform classical ones for specific tasks; field-deployable versions are emerging but remain specialized.",
      "uncertainties": "Maintaining quantum states outside the lab is hard; noise, size and cost limit widespread deployment."}),
    ("How Does Nuclear Fusion Work?", "how-does-nuclear-fusion-work", "energy", "Energy", IMG["energy_1"],
     "Fusion releases energy by forcing light atomic nuclei to merge, the same process that powers the Sun.",
     ["ZIDSYS Editorial"], ["Fusion Energy"], 6,
     {"simple": "Fusion smashes light atoms together so they merge into heavier ones, releasing large amounts of energy without long-lived, high-level radioactive waste of the kind produced by fission.",
      "technical": "At extreme temperatures matter becomes plasma; nuclei overcome electrostatic repulsion and fuse, converting a small mass difference into energy per Einstein's relation. Confinement uses magnetic fields or inertial compression.",
      "why": "Fusion fuel is abundant and the reaction is inherently safe from runaway meltdown, making it a compelling long-term clean-energy goal.",
      "state": "Experiments have achieved important milestones, but no device yet delivers sustained net energy for the grid.",
      "uncertainties": "Sustaining stable, high-performance plasma and building durable, economical reactors remain unsolved."}),
    ("What Are Gravitational Waves?", "what-are-gravitational-waves", "physics", "Physics", IMG["physics_2"],
     "Gravitational waves are ripples in spacetime produced by violent cosmic events.",
     ["ZIDSYS Editorial"], ["Gravitational Waves", "Quantum Sensing"], 5,
     {"simple": "When massive objects like black holes collide, they send ripples through the fabric of space itself, which we can detect on Earth.",
      "technical": "General relativity predicts accelerating masses radiate gravitational waves that stretch and squeeze space; detectors measure sub-atomic length changes across kilometers-long arms using laser interferometry.",
      "why": "Gravitational waves open a new way to observe the universe, revealing events invisible to light and testing fundamental physics.",
      "state": "Detectors now routinely observe waves from merging compact objects; the field is rapidly maturing.",
      "uncertainties": "Detecting fainter or lower-frequency sources needs new, more sensitive observatories."}),
    ("How Does CRISPR Work?", "how-does-crispr-work", "life-science", "Life Science", IMG["life_1"],
     "CRISPR is a programmable tool that lets scientists edit DNA at specific locations.",
     ["ZIDSYS Editorial"], ["CRISPR", "AI for Drug Discovery"], 6,
     {"simple": "CRISPR acts like molecular scissors guided to a precise spot in the genome, where it can cut and allow changes to a gene.",
      "technical": "A guide RNA directs a nuclease to a matching DNA sequence, creating a break; the cell's repair machinery then enables disruption or, with a template, precise correction of the gene.",
      "why": "Programmable editing accelerates biology research and offers potential therapies that address genetic causes of disease.",
      "state": "CRISPR is a workhorse in research and entering clinical use for select conditions, with active safety refinement.",
      "uncertainties": "Off-target edits, efficient delivery into the body and long-term safety are ongoing challenges."}),
    ("What Are Solid-State Batteries?", "what-are-solid-state-batteries", "energy", "Energy", IMG["energy_2"],
     "Solid-state batteries replace liquid electrolytes with solids for safer, denser energy storage.",
     ["ZIDSYS Editorial"], ["Solid-State Batteries", "Advanced Semiconductors"], 5,
     {"simple": "Instead of the flammable liquid inside normal batteries, solid-state batteries use a solid material, which can be safer and store more energy.",
      "technical": "A solid electrolyte conducts ions between electrodes while blocking the dendrites that degrade cells, potentially enabling lithium-metal anodes with higher energy density.",
      "why": "They could give electric vehicles longer range, faster charging and improved safety over conventional lithium-ion cells.",
      "state": "Prototypes show promise, but mass manufacturing at low cost and high reliability is still being developed.",
      "uncertainties": "Maintaining stable solid interfaces during charging and scaling production remain difficult."}),
    ("What Is Neuromorphic Computing?", "what-is-neuromorphic-computing", "ai", "AI & Computing", IMG["ai_3"],
     "Neuromorphic computing builds chips that process information more like the brain.",
     ["ZIDSYS Editorial"], ["Neuromorphic Computing", "Advanced Semiconductors"], 5,
     {"simple": "These chips mimic how brain cells work, staying quiet until needed, which can make some AI tasks much more energy-efficient.",
      "technical": "Neuromorphic hardware implements spiking neural networks with event-driven, in-memory computation, avoiding the constant clocking and data movement that dominate conventional processors' energy use.",
      "why": "Brain-like efficiency could enable powerful AI on small, battery-powered devices and reduce the energy cost of computing.",
      "state": "Research chips exist and show gains on specific workloads; software and general-purpose use remain immature.",
      "uncertainties": "Programming models, accuracy on complex tasks and a supporting ecosystem are still developing."}),
]


async def seed_content(db):
    now = datetime.now(timezone.utc)

    if await db.categories.count_documents({}) == 0:
        docs = []
        for i, c in enumerate(CATEGORIES):
            docs.append({**c, "id": c["slug"], "order": i, "created_at": now.isoformat()})
        await db.categories.insert_many(docs)

    if await db.sources.count_documents({}) == 0:
        cat_img = {
            "Space": IMG["space_1"], "Physics": IMG["physics_2"], "Life Science": IMG["life_1"],
            "Engineering": IMG["eng_1"], "AI & Computing": IMG["ai_1"],
        }
        default_img = "https://images.unsplash.com/photo-1451187580459-43490279c0fa?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600"
        docs = []
        for i, s in enumerate(SOURCES):
            docs.append({**s, "id": s["name"].lower().replace(" ", "-").replace("(", "").replace(")", ""),
                         "auto_publish": s["reliability_score"] >= 96,
                         "default_image": cat_img.get(s["category"], default_img),
                         "last_error": "",
                         "last_checked": (now - timedelta(hours=i + 1)).isoformat(),
                         "created_at": now.isoformat()})
        await db.sources.insert_many(docs)
    else:
        # Backfill new fields on previously-seeded sources
        default_img = "https://images.unsplash.com/photo-1451187580459-43490279c0fa?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600"
        async for s in db.sources.find({"auto_publish": {"$exists": False}}):
            await db.sources.update_one({"_id": s["_id"]}, {"$set": {
                "auto_publish": s.get("reliability_score", 0) >= 96,
                "default_image": default_img, "last_error": "",
            }})

    # Ensure API-based sources are configured (idempotent, runs every startup)
    arxiv_img = IMG["physics_1"]
    ai_img = IMG["ai_1"]
    life_img = IMG["life_1"]
    await db.sources.update_one({"name": "arXiv"}, {"$set": {
        "kind": "rss",
        "rss_url": "http://export.arxiv.org/api/query?search_query=cat:quant-ph&start=0&max_results=4&sortBy=submittedDate&sortOrder=descending",
        "api_url": "http://export.arxiv.org/api/query",
        "category": "Physics", "reliability_score": 88, "auto_publish": False,
        "default_image": arxiv_img, "active": True,
    }})
    await db.sources.update_one({"name": "PubMed"}, {"$set": {
        "kind": "pubmed",
        "query": "CRISPR OR genomics OR neuroscience",
        "api_url": "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/",
        "category": "Life Science", "reliability_score": 95, "auto_publish": False,
        "default_image": life_img, "active": True,
    }})
    if await db.sources.find_one({"name": "arXiv (AI)"}) is None:
        await db.sources.insert_one({
            "id": "arxiv-ai", "name": "arXiv (AI)", "website": "https://arxiv.org",
            "kind": "rss",
            "rss_url": "http://export.arxiv.org/api/query?search_query=cat:cs.AI&start=0&max_results=4&sortBy=submittedDate&sortOrder=descending",
            "api_url": "http://export.arxiv.org/api/query", "category": "AI & Computing",
            "active": True, "auto_publish": False, "reliability_score": 88,
            "default_image": ai_img, "last_error": "",
            "last_checked": now.isoformat(), "created_at": now.isoformat(),
        })

    # Expanded coverage: more arXiv categories + journal/news feeds (idempotent by name)
    space_img = IMG["space_1"]
    mat_img = IMG["mat_1"]
    default_img2 = "https://images.unsplash.com/photo-1451187580459-43490279c0fa?crop=entropy&cs=srgb&fm=jpg&q=85&w=1600"
    EXTRA_FEEDS = [
        ("arXiv (Astrophysics)", "arxiv-astro",
         "http://export.arxiv.org/api/query?search_query=cat:astro-ph.GA&start=0&max_results=4&sortBy=submittedDate&sortOrder=descending",
         "Space", 88, space_img, "arxiv"),
        ("arXiv (Materials)", "arxiv-materials",
         "http://export.arxiv.org/api/query?search_query=cat:cond-mat.mtrl-sci&start=0&max_results=4&sortBy=submittedDate&sortOrder=descending",
         "Materials", 88, mat_img, "arxiv"),
        ("arXiv (Quantitative Biology)", "arxiv-qbio",
         "http://export.arxiv.org/api/query?search_query=cat:q-bio&start=0&max_results=4&sortBy=submittedDate&sortOrder=descending",
         "Life Science", 88, life_img, "arxiv"),
        ("ScienceDaily", "sciencedaily",
         "https://www.sciencedaily.com/rss/top/science.xml", "Physics", 86, default_img2, "arxiv"),
        ("Phys.org", "phys-org",
         "https://phys.org/rss-feed/", "Physics", 86, IMG["physics_2"], "arxiv"),
        ("New Scientist", "new-scientist",
         "https://www.newscientist.com/feed/home/", "Life Science", 85, default_img2, "arxiv"),
    ]
    for name, sid, rss, cat, rel, img, kind in EXTRA_FEEDS:
        if await db.sources.find_one({"name": name}) is None:
            await db.sources.insert_one({
                "id": sid, "name": name, "website": rss.split("/rss")[0].split("/api")[0],
                "kind": "rss", "rss_url": rss, "api_url": "", "category": cat,
                "active": True, "auto_publish": False, "reliability_score": rel,
                "default_image": img, "last_error": "",
                "last_checked": now.isoformat(), "created_at": now.isoformat(),
            })

    # Activate Quanta with a working feed
    await db.sources.update_one({"name": "Quanta Magazine"}, {"$set": {
        "kind": "rss", "rss_url": "https://api.quantamagazine.org/feed/",
        "active": True, "auto_publish": False, "default_image": IMG["physics_2"],
    }})

    if await db.topics.count_documents({}) == 0:
        docs = [{"id": t.lower().replace(" ", "-"), "name": t,
                 "slug": t.lower().replace(" ", "-"), "created_at": now.isoformat()} for t in TOPICS]
        await db.topics.insert_many(docs)

    if await db.trends.count_documents({}) == 0:
        docs = []
        for i, t in enumerate(TRENDS):
            docs.append({**t, "id": t["topic"].lower().replace(" ", "-"),
                         "slug": t["topic"].lower().replace(" ", "-"), "rank": i + 1,
                         "updated_at": now.isoformat()})
        await db.trends.insert_many(docs)

    if await db.articles.count_documents({}) == 0:
        docs = []
        idx = 0
        for (title, slug, cslug, cname, source, surl, img, tldr, authors, topics, rt, content, _extra, featured) in _A:
            published = now - timedelta(hours=idx * 7 + 2)
            docs.append({
                "id": slug,
                "title": title,
                "slug": slug,
                "subtitle": tldr,
                "summary": tldr,
                "tldr": tldr,
                "content": content,
                "category_slug": cslug,
                "category_name": cname,
                "source_name": source,
                "source_url": surl,
                "image_url": img,
                "authors": authors,
                "topics": topics,
                "published_at": published.isoformat(),
                "discovered_at": (published - timedelta(hours=1)).isoformat(),
                "reading_time": rt,
                "relevance_score": 90 - idx,
                "scientific_importance": 80 - (idx % 20),
                "novelty_score": 75 - (idx % 15),
                "trend_score": 70 - (idx % 25),
                "status": "published",
                "is_featured": featured,
                "is_explained": False,
                "is_demo": True,
                "created_at": now.isoformat(),
                "updated_at": now.isoformat(),
            })
            idx += 1

        for (title, slug, cslug, cname, img, tldr, authors, topics, rt, extra) in _EXPLAINED:
            published = now - timedelta(days=idx % 10 + 1)
            docs.append({
                "id": slug,
                "title": title,
                "slug": slug,
                "subtitle": tldr,
                "summary": tldr,
                "tldr": tldr,
                "content": {
                    "what_happened": extra["simple"],
                    "why_it_matters": extra["why"],
                    "the_science": extra["technical"],
                    "what_comes_next": extra["state"],
                    "limitations": extra["uncertainties"],
                },
                "explained": extra,
                "category_slug": cslug,
                "category_name": cname,
                "source_name": "ZIDSYS Editorial",
                "source_url": "",
                "image_url": img,
                "authors": authors,
                "topics": topics,
                "published_at": published.isoformat(),
                "discovered_at": published.isoformat(),
                "reading_time": rt,
                "relevance_score": 85,
                "scientific_importance": 80,
                "novelty_score": 60,
                "trend_score": 65,
                "status": "published",
                "is_featured": False,
                "is_explained": True,
                "is_demo": True,
                "created_at": now.isoformat(),
                "updated_at": now.isoformat(),
            })
            idx += 1

        await db.articles.insert_many(docs)
