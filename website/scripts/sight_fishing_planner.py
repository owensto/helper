"""Interactive sight-fishing conditions and species planner backed by state agency profiles."""
import json

PROFILES = [
    {
        "id": "tx-red-drum",
        "label": "Red drum — Texas shallow grass flats (TPWD)",
        "habitat": "Shallow vegetated bay edges, 1 to 4 feet deep (TPWD).",
        "cue": "Tailing posture (head down in the grass, tail exposed above the surface) or backs showing in ultra-shallow water.",
        "forage": "Shrimp, small crabs, and baitfish; TPWD notes shrimp, crab, and baitfish fly patterns.",
        "tideNote": "TPWD names no single tide stage; daily movement tracks local tide and water temperature. Check the nearest NOAA CO-OPS station for your flat.",
        "sourceLabel": "Texas Parks & Wildlife — Red Drum",
        "sourceUrl": "https://tpwd.texas.gov/huntwild/wild/species/reddrum/"
    },
    {
        "id": "sc-red-drum",
        "label": "Red drum — South Carolina marsh edges & oyster reefs (SCDNR)",
        "habitat": "Shallow tidal creeks, salt-marsh grass edges, and oyster reefs over sand or sandy-mud bottoms (SCDNR).",
        "cue": "Bottom-foraging wakes or exposed tails along flooded marsh grass edges and oyster bars.",
        "forage": "Grass shrimp, mud crabs, fiddler crabs, mud minnows, blue crab, and menhaden (SCDNR).",
        "tideNote": "Flood and ebb heights change marsh-edge access fast; confirm the local NOAA station and return window before stepping off a skiff or bank.",
        "sourceLabel": "South Carolina DNR — Red Drum",
        "sourceUrl": "https://www.dnr.sc.gov/marine/species/reddrum.html"
    },
    {
        "id": "fl-bonefish",
        "label": "Bonefish — Florida shallow seagrass & sand flats (FWC)",
        "habitat": "Shallow inshore flats often less than 1 foot deep over lush seagrass or white sand (FWC).",
        "cue": "Small schools prowling grass beds and sand flats; FWC highlights keen eyesight and a skittish nature.",
        "forage": "Shrimp, crabs, and bottom invertebrates; FWC notes fly stalking on poled flats and live shrimp or shrimp-tipped jigs.",
        "tideNote": "Skinny flats drain and flood quickly; confirm the exact flat and local NOAA station with your guide before poling or wading.",
        "sourceLabel": "Florida FWC — Bonefish",
        "sourceUrl": "https://myfwc.com/wildlifehabitats/profiles/saltwater/bonefish/"
    },
    {
        "id": "fw-largemouth",
        "label": "Largemouth bass — Clear freshwater banks & spring beds (TPWD / FWC)",
        "habitat": "Clear, quiet freshwater edges; males fan spawning nests in 2 to 8 feet of water when spring temperatures reach about 60°F in Texas (TPWD / FWC).",
        "cue": "Cruising silhouettes along shallow weed edges or pale fanned nests in clear spring water.",
        "forage": "Small fish, crayfish, and invertebrates; check local seasonal catch-and-release rules before targeting nesting bass.",
        "tideNote": "No coastal tide applies; water clarity, wind ripple, and sun angle control how deep you can see into the shoreline.",
        "sourceLabel": "Texas Parks & Wildlife — Largemouth Bass",
        "sourceUrl": "https://tpwd.texas.gov/huntwild/wild/species/lmb/"
    }
]


def render():
    options = ''.join(
        f'<option value="{p["id"]}">{p["label"]}</option>'
        for p in PROFILES
    )
    return '''<div class="sight-planner" id="sight-planner">
<link rel="stylesheet" href="/assets/sight-fishing.css">
<form id="sf-form"><div class="sf-grid">
<label for="sf-fishery">Target fishery<select id="sf-fishery" name="fishery">''' + options + '''</select></label>
<label for="sf-access">Access method<select id="sf-access" name="access"><option value="wade">Wading / bank</option><option value="boat">Poling skiff / boat</option></select></label>
<label for="sf-clarity">Water and light<select id="sf-clarity" name="clarity"><option value="clear-sun">Clear water, angled sun</option><option value="glare-wind">Glare, clouds, or wind ripple</option></select></label>
</div>
<div class="sf-actions"><button class="btn" type="submit">Update field brief</button> <button class="btn outline" type="reset">Reset</button></div>
</form>
<div id="sf-result" role="status" aria-live="polite"><p>Select a fishery, access method, and light condition to build a sourced sight-fishing check.</p></div>
<p class="small">Habitat depths, cues, and forage come directly from the cited state fisheries agencies. Always verify local regulations and tide windows for your named water.</p>
<noscript><p>JavaScript is off. Compare the four state-sourced fisheries in the table directly below.</p></noscript>
<script id="sf-profiles" type="application/json">''' + json.dumps(PROFILES, ensure_ascii=False).replace('<', '\\u003c') + '''</script>
<script src="/assets/sight-fishing.js" defer></script>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication","name":"Sight-Fishing Conditions and Species Planner","applicationCategory":"UtilitiesApplication","operatingSystem":"Any","isAccessibleForFree":true,"description":"Compare state-agency habitat depths, feeding cues, forage, and approach checks for red drum, bonefish, and freshwater largemouth bass sight fishing."}</script></div>'''
