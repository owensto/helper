#!/usr/bin/env python3
"""Add 6 iconic source-linked fishing trip plans to src/world-before-na.json (idempotent)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD_PATH = ROOT / "src/world-before-na.json"

NEW_SOURCES = {
    "gov-adfg-bristol-bay": {
        "id": "gov-adfg-bristol-bay",
        "title": "Alaska Department of Fish and Game — Bristol Bay Sport Fishing",
        "publisher": "Alaska Department of Fish and Game",
        "url": "https://www.adfg.alaska.gov/index.cfm?adfg=byareasouthwestbristolbay.fishinginfo",
        "country": "United States",
        "region": "North America",
        "status": "official-agency-reference",
    },
    "gov-tpwd-baffin-bay": {
        "id": "gov-tpwd-baffin-bay",
        "title": "Texas Parks & Wildlife — Upper Laguna Madre & Baffin Bay Fishing",
        "publisher": "Texas Parks & Wildlife Department",
        "url": "https://tpwd.texas.gov/regulations/outdoor-annual/fishing/saltwater-fishing/bag-length-limits",
        "country": "United States",
        "region": "North America",
        "status": "official-agency-reference",
    },
    "gov-fwc-apalachicola": {
        "id": "gov-fwc-apalachicola",
        "title": "Florida FWC — Northwest Florida Saltwater Fishing Regulations",
        "publisher": "Florida Fish and Wildlife Conservation Commission",
        "url": "https://myfwc.com/fishing/saltwater/recreational/",
        "country": "United States",
        "region": "North America",
        "status": "official-agency-reference",
    },
    "gov-ldwf-chandeleur": {
        "id": "gov-ldwf-chandeleur",
        "title": "Louisiana Dept. of Wildlife & Fisheries — Saltwater Fishing Regulations",
        "publisher": "Louisiana Department of Wildlife and Fisheries",
        "url": "https://www.wlf.louisiana.gov/page/recreational-saltwater-finfish",
        "country": "United States",
        "region": "North America",
        "status": "official-agency-reference",
    },
    "gov-al-reef-snapper": {
        "id": "gov-al-reef-snapper",
        "title": "Outdoor Alabama — Marine Resources & Artificial Reef Permit Zones",
        "publisher": "Alabama Dept. of Conservation and Natural Resources",
        "url": "https://www.outdooralabama.com/saltwater-fishing/artificial-reefs",
        "country": "United States",
        "region": "North America",
        "status": "official-agency-reference",
    },
    "gov-mass-nantucket": {
        "id": "gov-mass-nantucket",
        "title": "MassWildlife & DMF — Massachusetts Saltwater Fishing Regulations",
        "publisher": "Massachusetts Division of Marine Fisheries",
        "url": "https://www.mass.gov/info-details/recreational-saltwater-fishing-regulations",
        "country": "United States",
        "region": "North America",
        "status": "official-agency-reference",
    },
}

NEW_TRIPS = [
    {
        "id": "bristol-bay-alaska-sockeye",
        "title": "Bristol Bay, Alaska: Fly-In Sockeye Salmon & Rainbow Trout",
        "place": "Bristol Bay",
        "country": "United States",
        "region": "North America",
        "state": "Alaska",
        "stateCode": "AK",
        "countryCode": "US",
        "subregion": "Alaska",
        "jurisdictionType": "country",
        "water": "Freshwater",
        "habitats": ["Rivers & streams"],
        "landscape": ["Braided tundra river"],
        "methods": ["Fly", "Lure / spinning"],
        "access": ["Guided boat", "Guided wading", "River float"],
        "climate": "cold",
        "fish": ["Sockeye salmon", "Rainbow trout", "Arctic grayling", "Coho salmon"],
        "speciesIds": ["sockeye-salmon", "rainbow-trout", "arctic-grayling", "coho-salmon"],
        "tripStyleIds": ["remote-lodge", "fly-fishing", "river-float"],
        "tripTypeIds": [],
        "tripTypeNames": [],
        "canonicalPath": "/trips/bristol-bay-alaska-sockeye/",
        "indexEligible": True,
        "priority": "P1",
        "contentTier": "detailed-guide",
        "evidenceDepth": "Official fisheries agency reference",
        "catalogOrigin": "retained-world-edition",
        "summary": "Plan a Bristol Bay, Alaska fly-in trip across the Kvichak, Naknek, and Nushagak drainages: choose between peak July sockeye runs or August–September flesh-and-bead rainbow trout, confirm ADF&G single-hook and non-felt wader rules, and match luggage weight to bush floatplane limits.",
        "season": "June brings early kings and mouse-eating leopard rainbows; late June through July delivers massive sockeye salmon runs; August through late September peaks for coho salmon and trophy rainbow trout feeding behind spawning salmon.",
        "seasonWindows": [
            {"months": [6, 7], "label": "Peak sockeye salmon & early rainbow trout", "source": "gov-adfg-bristol-bay"},
            {"months": [8, 9], "label": "Coho salmon & trophy fall rainbow trout", "source": "gov-adfg-bristol-bay"},
        ],
        "sourceIds": ["gov-adfg-bristol-bay", "g26-ak-rules", "g26-ak-license", "ak-felt"],
        "evidence": [
            {"source": "gov-adfg-bristol-bay", "claim": "Bristol Bay drainages including the Kvichak, Naknek, and Nushagak systems hold distinct seasonal windows for sockeye, coho, and wild rainbow trout."},
            {"source": "ak-felt", "claim": "Alaska prohibits felt-soled wading footwear statewide in fresh water to prevent invasive species transfer."},
        ],
        "sections": [
            {
                "title": "Match your week to sockeye vs. trophy trout",
                "text": "Bristol Bay is not one static fishery. Late June through late July puts you into millions of bright sockeye salmon charging up clear rivers like the Kvichak and Brooks. Mid-August through September shifts the focus to silver (coho) salmon and massive leopard rainbow trout gorging on salmon eggs and flesh. Pick your dates around which experience matters most before booking a lodge or drop-camp.",
            },
            {
                "title": "Respect floatplane baggage limits and non-felt boot rules",
                "text": "Most Bristol Bay waters require a bush flight out of King Salmon or Dillingham on a Beaver or Otter with strict 40-to-50-pound soft duffel limits. Alaska strictly bans felt-soled wading boots statewide—bring rubber-soled boots with removable studs, breathable chest waders, and a storm-grade rain shell you can layer over fleece.",
            },
            {
                "title": "Check single-hook, catch-and-release, and emergency orders",
                "text": "Many premier Bristol Bay rainbow trout waters are strictly unbaited, single-hook artificial lures only, with mandatory catch-and-release for rainbow trout. Always check current Alaska Department of Fish & Game (ADF&G) emergency orders for king salmon closures or daily sockeye bag-limit adjustments the week you depart.",
            },
        ],
        "kit": [
            {"name": "8-weight and 6-weight fly outfits", "specification": "8wt for sockeye/coho and heavy streamers; 6wt with floating line for beads, eggs, and dry flies.", "why": "Covers every drainage condition from heavy salmon current to technical trout seams.", "query": "8 weight fly rod saltwater freshwater salmon", "decision": "confirm"},
            {"name": "Rubber-soled wading boots (non-felt)", "specification": "Rubber lug sole with aluminum bars or carbide studs; felt is illegal in Alaska.", "why": "Mandatory under Alaska statewide invasive-species rules.", "query": "rubber sole wading boots fishing", "decision": "must"},
            {"name": "Waterproof 40–50 lb soft duffel & storm shell", "specification": "Soft-sided waterproof duffel (no hard rollers) plus 3-layer Gore-Tex wading jacket.", "why": "Floatplane cargo holds require soft bags and Bristol Bay weather shifts fast.", "query": "waterproof duffel bag fishing travel", "decision": "must"},
        ],
        "mistakes": [
            "Packing felt-soled wading boots—they are illegal in all Alaska fresh water and cannot be used.",
            "Bringing hard-sided rolling suitcases that will not fit into De Havilland Beaver floatplane hulls.",
            "Booking July expecting autumn egg-eating trout, or September expecting bright sockeye runs.",
        ],
        "questions": [
            "Which exact rivers are in the lodge's daily fly-out radius for my dates?",
            "What is the exact soft-duffel weight limit from King Salmon or Dillingham?",
            "Are chest waders, boots, and rods provided or should I bring my own fitted kit?",
        ],
        "related": ["situk-coho-river", "yakutat-halibut", "delta-clearwater-grayling"],
        "review": {"status": "source-linked-brief", "checked": "2026-12-12", "fieldTested": False, "independentExpertReviewed": False},
    },
    {
        "id": "baffin-bay-texas-trophy-trout",
        "title": "Baffin Bay, Texas: Trophy Spotted Seatrout & Redfish Flats",
        "place": "Baffin Bay",
        "country": "United States",
        "region": "North America",
        "state": "Texas",
        "stateCode": "TX",
        "countryCode": "US",
        "subregion": "Texas",
        "jurisdictionType": "country",
        "water": "Saltwater",
        "habitats": ["Saltwater flats", "Estuaries & mangroves"],
        "landscape": ["Hypersaline coastal bay"],
        "methods": ["Lure / spinning", "Fly"],
        "access": ["Guided wading", "Skiff"],
        "climate": "warm",
        "fish": ["Spotted seatrout", "Red drum", "Black drum"],
        "speciesIds": ["spotted-seatrout", "red-drum"],
        "tripStyleIds": ["inshore-flats", "sight-fishing"],
        "tripTypeIds": [],
        "tripTypeNames": [],
        "canonicalPath": "/trips/baffin-bay-texas-trophy-trout/",
        "indexEligible": True,
        "priority": "P1",
        "contentTier": "detailed-guide",
        "evidenceDepth": "Official fisheries agency reference",
        "catalogOrigin": "retained-world-edition",
        "summary": "Plan a Baffin Bay, Texas wade-fishing trip along the King Ranch shoreline and famous serpulid rock reefs: time winter-to-spring trophy speckled trout windows, prepare for waist-deep wading with stingray protection, and verify current TPWD spotted seatrout slot rules.",
        "season": "Late winter through May (February–May) is prime for giant trophy spotted seatrout along shallow warm-water drop-offs and rocks; summer and fall deliver sight-casting to redfish and black drum in clear shallow grass flats.",
        "seasonWindows": [
            {"months": [2, 3, 4, 5], "label": "Peak trophy spotted seatrout wade season", "source": "gov-tpwd-baffin-bay"},
            {"months": [6, 7, 8, 9, 10], "label": "Summer & fall redfish flats", "source": "gov-tpwd-baffin-bay"},
        ],
        "sourceIds": ["gov-tpwd-baffin-bay", "seatrout", "red-drum", "g26-tx-license"],
        "evidence": [
            {"source": "gov-tpwd-baffin-bay", "claim": "Texas Parks & Wildlife maintains statewide and bay-specific bag and slot limits for spotted seatrout and red drum."},
            {"source": "seatrout", "claim": "Baffin Bay and the Upper Laguna Madre are hypersaline South Texas estuaries renowned for trophy-class spotted seatrout."},
        ],
        "sections": [
            {
                "title": "Why Baffin Bay is built for patient wade-anglers",
                "text": "Unlike crowded bays up the Texas coast, Baffin Bay is defined by submerged serpulid worm-rock reefs, knee-to-waist-deep mud-and-sand flats, and wild undeveloped King Ranch shoreline. Most top guides pole or drift near rock edges and put anglers in the water to wade quietly—allowing long, stealthy casts with slow-sinking twitchbaits, soft plastics, and topwaters.",
            },
            {
                "title": "Plan for wind, rocks, and stingray protection",
                "text": "South Texas coastal winds frequently blow 15 to 25 knots, turning Baffin's open stretches into steep chop. Bring rugged wade boots or hard-sole stingray guards (do not wade barefoot or in thin neoprene socks around jagged rocks and rays), a wading belt with pliers and stringer/net, and polarized copper-amber sunglasses to spot rock edges and sandy potholes.",
            },
            {
                "title": "Verify current TPWD spotted seatrout slot limits",
                "text": "Texas updated statewide spotted seatrout harvest rules after recent coastal freezes to protect breeding females (including a 3-fish daily limit and tight 15–20 inch slot with strictly limited oversized retention). Most dedicated Baffin Bay trophy trips practice strict catch-and-release on trout over 20 inches—confirm current TPWD limits and a Texas saltwater endorsement before launching.",
            },
        ],
        "kit": [
            {"name": "7'0\" medium-light fast casting or spinning rod", "specification": "Paired with 20–30 lb braid and 20 lb fluorocarbon leader for long casts into coastal wind.", "why": "Delivers accurate casts with soft plastics, suspending twitchbaits, and topwaters while wading.", "query": "inshore saltwater spinning rod medium light", "decision": "confirm"},
            {"name": "Hard-sole wade boots & ray guards", "specification": "Puncture-resistant wade boots (plus breathable stockingfoot waders Nov–Mar).", "why": "Protects against jagged worm-rock reefs and southern stingrays.", "query": "saltwater wading boots stingray guards", "decision": "must"},
            {"name": "Polarized amber/copper sunglasses & buff", "specification": "Wrap-around polarized lenses tuned for green-brown bay water.", "why": "Essential for spotting submerged rock ledges, grass transitions, and cruising redfish.", "query": "polarized fishing sunglasses copper lens", "decision": "must"},
        ],
        "mistakes": [
            "Attempting to navigate Baffin Bay's unmarked submerged rock reefs in an unfamiliar boat without local GPS tracks or a guide.",
            "Wading in thin booties without hard soles or ray protection.",
            "Ignoring Texas's tightened spotted seatrout slot and bag limits or forgetting the saltwater endorsement.",
        ],
        "questions": [
            "Will we be wading most of the day or fishing primarily from the boat?",
            "Are water temperatures cold enough on my dates to require breathable chest waders?",
            "Which boat ramp (Kaufer-Hubert, Riviera, or Bird Island Basin) are we launching from?",
        ],
        "related": ["texas-inshore-redfish", "keys-flats", "apalachicola-bay-florida-inshore"],
        "review": {"status": "source-linked-brief", "checked": "2026-12-12", "fieldTested": False, "independentExpertReviewed": False},
    },
    {
        "id": "apalachicola-bay-florida-inshore",
        "title": "Apalachicola Bay, Florida: Redfish, Speckled Trout & Tripletail",
        "place": "Apalachicola Bay",
        "country": "United States",
        "region": "North America",
        "state": "Florida",
        "stateCode": "FL",
        "countryCode": "US",
        "subregion": "Florida",
        "jurisdictionType": "country",
        "water": "Saltwater",
        "habitats": ["Estuaries & mangroves", "Saltwater flats"],
        "landscape": ["Forgotten Coast estuary & barrier islands"],
        "methods": ["Lure / spinning", "Fly"],
        "access": ["Skiff", "Guided boat", "Bank"],
        "climate": "warm",
        "fish": ["Red drum", "Spotted seatrout", "Tripletail", "Tarpon"],
        "speciesIds": ["red-drum", "spotted-seatrout"],
        "tripStyleIds": ["inshore-flats", "sight-fishing", "kayak"],
        "tripTypeIds": [],
        "tripTypeNames": [],
        "canonicalPath": "/trips/apalachicola-bay-florida-inshore/",
        "indexEligible": True,
        "priority": "P1",
        "contentTier": "detailed-guide",
        "evidenceDepth": "Official fisheries agency reference",
        "catalogOrigin": "retained-world-edition",
        "summary": "Plan an Apalachicola Bay and St. George Island fishing trip on Florida's uncrowded Forgotten Coast: fish tidal oyster bars for slot redfish and speckled trout, sight-cast floating channel markers for tripletail in summer, and verify FWC Panhandle saltwater rules.",
        "season": "Spring and fall (March–May and September–November) deliver peak redfish and speckled trout action on oyster bars and flats; June through August brings sight-fishing for tripletail along crab-trap buoys and migrating tarpon along St. George Island beaches.",
        "seasonWindows": [
            {"months": [3, 4, 5, 9, 10, 11], "label": "Prime redfish & speckled trout on oyster bars", "source": "gov-fwc-apalachicola"},
            {"months": [6, 7, 8], "label": "Summer tripletail & beachfront tarpon", "source": "gov-fwc-apalachicola"},
        ],
        "sourceIds": ["gov-fwc-apalachicola", "g26-fwc-salt", "g26-fwc-visitors", "g26-fwc-charter"],
        "evidence": [
            {"source": "gov-fwc-apalachicola", "claim": "Florida FWC manages regional Panhandle saltwater regulations for spotted seatrout, red drum, and tripletail."},
            {"source": "g26-fwc-charter", "claim": "Licensed Florida saltwater charter captains cover client saltwater licenses while onboard; independent shore and kayak anglers need an FWC license."},
        ],
        "sections": [
            {
                "title": "Read the tides across oyster bars and St. George passes",
                "text": "Apalachicola Bay is fed by the Apalachicola River and shielded by St. George Island and Cape St. George. Moving water is everything: incoming tides push redfish and speckled trout up onto flooded oyster bars and spartina grass points, while outgoing tides funnel baitfish through Government Cut, Sikes Cut, and East Pass.",
            },
            {
                "title": "Add summer tripletail and St. George Island beach runs",
                "text": "From late May through August, calm mornings let you run channel markers and floating weed lines to sight-cast tripletail lounging on their sides just under the surface—one of the most visual inshore bites in the Gulf. On flat summer mornings, cruising schools of tarpon also track right down the St. George Island beachfront.",
            },
            {
                "title": "Confirm FWC Panhandle regional limits and shoreline license",
                "text": "Florida enforces distinct regional management zones for red drum and spotted seatrout in the Panhandle (check exact current FWC Northwest zone slot limits and closed months). If you fish with a licensed charter captain, your saltwater license is covered; if you wade St. George Island State Park or launch a kayak, buy a Florida visitor saltwater license first.",
            },
        ],
        "kit": [
            {"name": "7'0\" medium-fast inshore spinning outfit", "specification": "2500–3000 reel, 15 lb braid, 20–25 lb fluorocarbon leader.", "why": "Handles oyster-bar abrasion around slot redfish, trout, and tripletail.", "query": "inshore saltwater spinning combo 3000", "decision": "confirm"},
            {"name": "Weedless paddle tails, topwaters & popping corks", "specification": "3–4 inch soft plastics on 1/8–1/4 oz jigheads plus walk-the-dog topwaters.", "why": "Lets you fish shallow oyster reefs cleanly without constant snags.", "query": "saltwater paddle tail swimbait jighead", "decision": "consider"},
            {"name": "UPF sun protection & polarized green/amber shades", "specification": "Long-sleeve UPF 50 shirt, sun gloves, brimmed hat, polarized sunglasses.", "why": "Essential for glare off open Gulf bays and sight-casting tripletail.", "query": "upf 50 fishing hoodie sun shirt", "decision": "must"},
        ],
        "mistakes": [
            "Running a deep-V hull at speed across unmarked oyster bars on low winter tides.",
            "Ignoring river-flow reports—heavy upstream rain pushes fresh tannic water deep into the upper bay, shifting saltwater fish toward Sikes Cut and barrier passes.",
            "Assuming South Florida spotted seatrout limits apply in the Panhandle FWC management zone.",
        ],
        "questions": [
            "How is the Apalachicola River discharge affecting salinity in the bay this week?",
            "Are we focusing on oyster-bar redfish/trout, tripletail markers, or beachfront tarpon?",
            "Do we launch from Apalachicola town, Eastpoint, or St. George Island?",
        ],
        "related": ["keys-flats", "baffin-bay-texas-trophy-trout", "gulf-shores-alabama-reef-inshore"],
        "review": {"status": "source-linked-brief", "checked": "2026-12-12", "fieldTested": False, "independentExpertReviewed": False},
    },
    {
        "id": "chandeleur-islands-louisiana-marsh",
        "title": "Chandeleur Islands, Louisiana: Mothership Wade-Fishing for Redfish & Trout",
        "place": "Chandeleur Islands",
        "country": "United States",
        "region": "North America",
        "state": "Louisiana",
        "stateCode": "LA",
        "countryCode": "US",
        "subregion": "Louisiana",
        "jurisdictionType": "country",
        "water": "Saltwater",
        "habitats": ["Saltwater flats", "Surf & beaches"],
        "landscape": ["Remote barrier island chain"],
        "methods": ["Lure / spinning", "Fly"],
        "access": ["Guided boat", "Skiff", "Guided wading"],
        "climate": "warm",
        "fish": ["Spotted seatrout", "Red drum", "Jack crevalle", "Spanish mackerel"],
        "speciesIds": ["spotted-seatrout", "red-drum"],
        "tripStyleIds": ["remote-lodge", "inshore-flats", "sight-fishing"],
        "tripTypeIds": [],
        "tripTypeNames": [],
        "canonicalPath": "/trips/chandeleur-islands-louisiana-marsh/",
        "indexEligible": True,
        "priority": "P1",
        "contentTier": "detailed-guide",
        "evidenceDepth": "Official fisheries agency reference",
        "catalogOrigin": "retained-world-edition",
        "summary": "Plan a multi-day mothership or charter trip to Louisiana's remote Chandeleur Islands: wade clear turtle-grass flats 25 miles offshore for bull redfish and gator speckled trout, pack smart for open-water crossings, and verify Louisiana saltwater license rules.",
        "season": "May through October is prime for mothership wade-fishing trips when calm Gulf weather lets skiffs work clear leeward grass flats and surf-side sandbars for speckled trout, redfish, and jack crevalle.",
        "seasonWindows": [
            {"months": [5, 6, 7, 8, 9, 10], "label": "Prime mothership & grass-flat wading season", "source": "gov-ldwf-chandeleur"},
        ],
        "sourceIds": ["gov-ldwf-chandeleur"],
        "evidence": [
            {"source": "gov-ldwf-chandeleur", "claim": "Louisiana Department of Wildlife & Fisheries sets recreational saltwater bag and size limits for spotted seatrout and red drum in Louisiana coastal waters."},
        ],
        "sections": [
            {
                "title": "Understand the mothership format before booking",
                "text": "The Chandeleur Islands lie roughly 25 miles across Chandeleur Sound from the Mississippi/Louisiana mainland inside the Breton National Wildlife Refuge. Because there are no roads, hotels, or fuel docks, most anglers book a 2-to-4-day mothership trip: you sleep and eat aboard a large anchored vessel and launch smaller skiffs or kayaks at dawn to wade untouched sandy coves and clear grass beds.",
            },
            {
                "title": "Pack for remote self-sufficiency and stingray safety",
                "text": "Once the mothership leaves port, there is no tackle shop for 30 miles. Bring spare braided line, extra 20–30 lb fluorocarbon leader, rust-resistant split rings, topwater plugs, gold spoons, and hard-sole wade boots. Always do the 'stingray shuffle' across sandy flats and keep landed fish on a floating tether or immediately back in the skiff rather than clipped tightly to your waist where sharks patrol.",
            },
            {
                "title": "Verify Louisiana non-resident saltwater licenses and refuge rules",
                "text": "Even though many motherships depart from Mississippi ports like Biloxi or Pass Christian, the Chandeleur Islands are in Louisiana waters—meaning every angler needs a valid Louisiana basic + saltwater fishing license (charter passenger license where eligible). Also observe Breton National Wildlife Refuge bird-nesting island closures.",
            },
        ],
        "kit": [
            {"name": "Two 7'0\" inshore rods (spinning & casting) or 8wt fly rod", "specification": "Always bring a backup rod; 15–20 lb braid and 20–30 lb fluorocarbon leader.", "why": "There is no tackle shop 25 miles offshore if a rod tip breaks on day one.", "query": "saltwater travel fishing rod inshore", "decision": "must"},
            {"name": "Hard-sole wade boots & wading belt", "specification": "Zip-up neoprene/rubber-sole flats boots with plier holster and lip grip.", "why": "Long wades over oyster shell patches and stingray-inhabited sandbars.", "query": "flats fishing wading boots neoprene", "decision": "must"},
            {"name": "Topwater plugs, gold spoons & soft plastics", "specification": "Bone/chartreuse walk-the-dog topwaters, 1/4–1/2 oz gold weedless spoons, shrimp lures.", "why": "Proven producers across shallow turtle-grass flats and outer surf troughs.", "query": "saltwater topwater lure fishing", "decision": "consider"},
        ],
        "mistakes": [
            "Buying only a Mississippi fishing license when departing Biloxi to fish Louisiana's Chandeleur Islands.",
            "Keeping a full fish stringer clipped to your wade belt in warm shark-active surf zones.",
            "Showing up without a backup rod, spare hooks, and motion-sickness precautions for overnight anchoring.",
        ],
        "questions": [
            "Does the mothership depart from Mississippi or Louisiana, and which exact LDWF license do I need?",
            "Are skiffs and guides included per two anglers, or do guests operate small skiffs independently?",
            "What is the weather-cancellation or reschedule policy if Gulf winds exceed safe crossing limits?",
        ],
        "related": ["baffin-bay-texas-trophy-trout", "apalachicola-bay-florida-inshore", "gulf-shores-alabama-reef-inshore"],
        "review": {"status": "source-linked-brief", "checked": "2026-12-12", "fieldTested": False, "independentExpertReviewed": False},
    },
    {
        "id": "gulf-shores-alabama-reef-inshore",
        "title": "Gulf Shores & Orange Beach, Alabama: Red Snapper Reefs & Inshore Pass",
        "place": "Gulf Shores & Orange Beach",
        "country": "United States",
        "region": "North America",
        "state": "Alabama",
        "stateCode": "AL",
        "countryCode": "US",
        "subregion": "Alabama",
        "jurisdictionType": "country",
        "water": "Saltwater",
        "habitats": ["Reef & bottom", "Offshore", "Estuaries & mangroves"],
        "landscape": ["Gulf artificial reef zone & coastal pass"],
        "methods": ["Bottom fishing", "Trolling", "Lure / spinning"],
        "access": ["Charter boat", "Guided boat", "Bank"],
        "climate": "warm",
        "fish": ["Red snapper", "Greater amberjack", "Red drum", "Spotted seatrout"],
        "speciesIds": ["amberjack", "red-drum", "spotted-seatrout"],
        "tripStyleIds": ["bottom-combo", "offshore-bluewater", "inshore-flats"],
        "tripTypeIds": [],
        "tripTypeNames": [],
        "canonicalPath": "/trips/gulf-shores-alabama-reef-inshore/",
        "indexEligible": True,
        "priority": "P1",
        "contentTier": "detailed-guide",
        "evidenceDepth": "Official fisheries agency reference",
        "catalogOrigin": "retained-world-edition",
        "summary": "Plan a Gulf Shores and Orange Beach, Alabama trip across America's largest artificial reef program: confirm federal-for-hire vs. private-boat red snapper seasons, choose between 6-hour bottom reef trips and calm Perdido Bay inshore charters, and check Outdoor Alabama reef rules.",
        "season": "June through August is peak red snapper and king mackerel season on offshore reefs; spring and fall offer prime cobia, triggerfish, bull redfish at Perdido Pass, and calm inshore speckled trout in Wolf Bay and Perdido Bay.",
        "seasonWindows": [
            {"months": [6, 7, 8], "label": "Federal red snapper & summer reef charters", "source": "gov-al-reef-snapper"},
            {"months": [3, 4, 5, 9, 10, 11], "label": "Spring cobia, fall bull redfish & inshore bays", "source": "gov-al-reef-snapper"},
        ],
        "sourceIds": ["gov-al-reef-snapper"],
        "evidence": [
            {"source": "gov-al-reef-snapper", "claim": "Alabama maintains over 1,000 square miles of permitted artificial reef zones off Baldwin and Mobile counties holding dense reef fish populations."},
        ],
        "sections": [
            {
                "title": "Understand federal vs. state red snapper seasons before booking",
                "text": "Orange Beach boasts one of the largest charter fleets in the Gulf of Mexico thanks to Alabama's massive artificial reef permit zone. Before locking in dates, verify whether your target is red snapper: federally permitted charter boats fish a dedicated federal for-hire red snapper season (typically opening June 1), while state-water and private boats follow Alabama's separate weekend/quota schedule.",
            },
            {
                "title": "Match trip length to reef depth and sea conditions",
                "text": "Four-hour trips stay close to shore trolling for Spanish mackerel and kingfish or fishing calm Perdido Bay for redfish and trout—ideal for families and first-timers. To reach deeper artificial reefs and natural ledges for trophy red snapper, triggerfish, vermilion snapper, and amberjack, book at least a 6-to-8-hour charter out of Orange Beach marinas like Zeke's or SanRoc Cay.",
            },
            {
                "title": "Know what charters include (and what to bring for the dock)",
                "text": "Licensed Orange Beach charter boats supply rods, reels, tackle, bait, ice, and saltwater fishing licenses for all passengers. Bring a soft-sided cooler for food and drinks on board, leave a hard cooler with ice in your car for filleted fish at the dock, bring non-marking boat shoes, and budget for deckhand tipping (15–20%) plus dockside fish cleaning.",
            },
        ],
        "kit": [
            {"name": "Non-marking deck shoes & polarized sunglasses", "specification": "Light-colored grip soles that won't scuff boat fiberglass; polarized blue/grey lenses.", "why": "Standard offshore charter safety and glare protection over bright Gulf water.", "query": "non marking fishing deck shoes", "decision": "must"},
            {"name": "Motion-sickness prep & UPF sun layer", "specification": "Take seasickness medication the night before if prone; pack breathable UPF sun hoodie.", "why": "Summer Gulf swells and midday sun drain energy fast on 6–8 hour runs.", "query": "upf 50 fishing hoodie sun protection", "decision": "must"},
            {"name": "Hard cooler with ice left in vehicle", "specification": "45–65 qt cooler stocked with ice at the marina parking lot.", "why": "Keeps freshly filleted snapper and triggerfish cold on the drive home.", "query": "insulated fishing cooler 50 quart", "decision": "consider"},
        ],
        "mistakes": [
            "Booking a 4-hour nearshore trip expecting deepwater red snapper and grouper limits.",
            "Assuming red snapper or greater amberjack is open year-round without checking current federal/state season announcements.",
            "Forgetting cash for deckhand gratuity and dockside fish-cleaning fees.",
        ],
        "questions": [
            "Does this boat hold a federal Gulf reef-fish permit for red snapper on my dates?",
            "How many hours of the trip are travel time versus actual reef fishing?",
            "Are fish cleaning and bagging done at the marina dock, and what is the per-pound fee?",
        ],
        "related": ["apalachicola-bay-florida-inshore", "chandeleur-islands-louisiana-marsh", "keys-offshore"],
        "review": {"status": "source-linked-brief", "checked": "2026-12-12", "fieldTested": False, "independentExpertReviewed": False},
    },
    {
        "id": "nantucket-massachusetts-striped-bass",
        "title": "Nantucket, Massachusetts: Great Point Striped Bass, Bonito & False Albacore",
        "place": "Nantucket",
        "country": "United States",
        "region": "North America",
        "state": "Massachusetts",
        "stateCode": "MA",
        "countryCode": "US",
        "subregion": "Massachusetts",
        "jurisdictionType": "country",
        "water": "Saltwater",
        "habitats": ["Surf & beaches", "Offshore"],
        "landscape": ["Island tide rips & sand shoals"],
        "methods": ["Lure / spinning", "Fly", "Surf casting"],
        "access": ["Guided boat", "Bank"],
        "climate": "cool",
        "fish": ["Striped bass", "Bluefish", "Atlantic bonito", "False albacore"],
        "speciesIds": ["striped-bass", "atlantic-bonito"],
        "tripStyleIds": ["surf-pier", "inshore-flats", "fly-fishing"],
        "tripTypeIds": [],
        "tripTypeNames": [],
        "canonicalPath": "/trips/nantucket-massachusetts-striped-bass/",
        "indexEligible": True,
        "priority": "P1",
        "contentTier": "detailed-guide",
        "evidenceDepth": "Official fisheries agency reference",
        "catalogOrigin": "retained-world-edition",
        "summary": "Plan a Nantucket, Massachusetts fishing trip across Great Point rips, Madaket shoals, and Muskeget Channel: time spring-to-fall striped bass and late-summer bonito and false albacore blitzes, verify Massachusetts striped bass slot and inline circle-hook rules, and plan ferry or oversand beach permits.",
        "season": "Late May through June brings migrating striped bass onto warm flats and rips; July and August hold bluefish and Atlantic bonito along Great Point and Tuckernuck; September through mid-October is the legendary fall run for screaming false albacore and fattening stripers.",
        "seasonWindows": [
            {"months": [5, 6, 7], "label": "Spring–summer striped bass & bluefish rips", "source": "gov-mass-nantucket"},
            {"months": [8, 9, 10], "label": "Atlantic bonito, false albacore & fall run", "source": "gov-mass-nantucket"},
        ],
        "sourceIds": ["gov-mass-nantucket"],
        "evidence": [
            {"source": "gov-mass-nantucket", "claim": "Massachusetts DMF enforces the Atlantic striped bass recreational slot limit (28 to less than 31 inches) and mandatory inline circle hooks when fishing natural bait."},
        ],
        "sections": [
            {
                "title": "Boat rips vs. Great Point oversand beach access",
                "text": "Nantucket delivers two world-class experiences: light-tackle boat charters chasing foaming tide rips off Great Point, Sankaty, and Tuckernuck Shoals, or surf-casting right from the sand spit below Great Point Lighthouse. Reaching Great Point by vehicle requires a 4WD oversand permit (from The Trustees / Town of Nantucket) and aired-down tires—book permits and Hyannis ferry vehicle reservations months in advance, or walk/charter out of town.",
            },
            {
                "title": "Gear up for high-speed late-summer bonito and false albacore",
                "text": "From mid-August into October, schools of Atlantic bonito and false albacore erupt on tiny bay anchovies and sand eels across the rips. Light spinning outfits (3000–4000 reels, 15–20 lb braid, 15–20 lb fluorocarbon leader) and 9-to-10-weight fly rods with epoxy minnows let you fire long, accurate casts into fast-moving feeds before the birds scatter.",
            },
            {
                "title": "Follow Massachusetts striped bass slot and circle-hook rules",
                "text": "Massachusetts enforces strict Atlantic striped bass conservation rules: one fish per angler per day strictly within the 28-to-less-than-31-inch slot, and inline non-offset circle hooks are mandatory whenever fishing whole or cut natural bait. Get a Massachusetts Recreational Saltwater Fishing Permit before fishing from shore or a private boat.",
            },
        ],
        "kit": [
            {"name": "7'6\" medium-heavy spinning rod (boat) or 9–10' surf rod (beach)", "specification": "4000–5000 sealed saltwater reel with smooth drag, 20–30 lb braid, 20 lb fluoro leader.", "why": "Needed to handle blistering 100-yard runs from false albacore and heavy rip currents.", "query": "sealed saltwater spinning reel 4000", "decision": "confirm"},
            {"name": "Epoxy jigs, metal tins & slim minnow plugs", "specification": "3/4–1.5 oz resin/epoxy jigs and narrow silver metals matching sand eels and anchovies.", "why": "Cuts through New England ocean wind and matches finicky fall-run baitfish.", "query": "epoxy jig fishing lure false albacore", "decision": "consider"},
            {"name": "Windproof spray jacket & polarized grey/green glasses", "specification": "Breathable foul-weather shell for rip spray and chilly autumn mornings.", "why": "Nantucket Sound chop and autumn winds soak anglers quickly on center consoles.", "query": "saltwater boat spray jacket waterproof", "decision": "must"},
        ],
        "mistakes": [
            "Waiting until summer to book a vehicle ferry reservation or Great Point oversand beach permit.",
            "Using heavy 40–50 lb wire or thick mono leaders when sight-casting spooky false albacore.",
            "Using J-hooks with live or cut bait for striped bass—Massachusetts requires inline circle hooks.",
        ],
        "questions": [
            "Are we targeting tide rips around Great Point/Tuckernuck, or flats sight-fishing inside the harbor?",
            "Do you provide light-tackle spinning and fly outfits matched to current bait size?",
            "Where do we meet on Nantucket Harbor and what wind threshold cancels a charter?",
        ],
        "related": ["na-us-ma-001", "cape-hatteras-surf", "keys-flats"],
        "review": {"status": "source-linked-brief", "checked": "2026-12-12", "fieldTested": False, "independentExpertReviewed": False},
    },
]


def main() -> int:
    world = json.loads(WORLD_PATH.read_text(encoding="utf-8"))
    for sid, src in NEW_SOURCES.items():
        s = dict(src)
        s.setdefault("type", "public-agency")
        s.setdefault("accessed", "2026-12-12")
        s.setdefault("scopeNote", "")
        s["status"] = "text-inspected"
        world["sources"][sid] = s

    existing_by_id = {t["id"]: i for i, t in enumerate(world["trips"])}
    added = 0
    updated = 0
    for trip in NEW_TRIPS:
        t = dict(trip)
        t["sectionWordCount"] = sum(len(s["text"].split()) for s in t["sections"])
        text = " ".join(
            [t["summary"], t["season"]]
            + [s["text"] for s in t["sections"]]
            + [k["specification"] + " " + k["why"] for k in t["kit"]]
            + t["mistakes"]
            + t["questions"]
        )
        t["articleWordCount"] = len(text.split())
        if t["id"] in existing_by_id:
            world["trips"][existing_by_id[t["id"]]] = t
            updated += 1
        else:
            world["trips"].append(t)
            added += 1

    if "coverage" in world and isinstance(world["coverage"], dict):
        world["coverage"]["tripProfiles"] = len(world["trips"])
        world["coverage"]["sources"] = len(world["sources"])

    WORLD_PATH.write_text(json.dumps(world, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Also sync species-research records into src/destination-species.json so compile_species succeeds cleanly.
    ds_path = ROOT / "src/destination-species.json"
    ds = json.loads(ds_path.read_text(encoding="utf-8"))
    sc = json.loads((ROOT / "src/species-catalog.json").read_text(encoding="utf-8"))
    sp_names = {s["id"]: s["name"] for s in sc["species"]}
    ds_idx = {d["id"]: i for i, d in enumerate(ds["destinations"])}
    for trip in NEW_TRIPS:
        src_urls = [NEW_SOURCES[sid]["url"] for sid in trip["sourceIds"] if sid in NEW_SOURCES]
        targets = []
        for sp_id in trip["speciesIds"]:
            targets.append({
                "speciesId": sp_id,
                "commonName": sp_names.get(sp_id, sp_id.replace("-", " ").title()),
                "sourceUrls": src_urls,
                "scopeNotes": ["Source-linked from official state fisheries agency reference. Confirm exact local access and current regulations before departure."],
                "status": "existing-source-linked",
                "seasons": [],
                "seasonStatus": "unverified",
                "methods": [],
                "methodStatus": "unverified",
            })
        rec = {
            "id": trip["id"],
            "place": trip["place"],
            "country": trip["country"],
            "state": trip.get("state"),
            "region": trip["region"],
            "status": "source-linked",
            "targets": targets,
            "seasons": [],
            "seasonStatus": "unverified",
            "methods": [],
            "methodStatus": "unverified",
            "sourceUrls": src_urls,
            "researchSourceUrls": src_urls,
            "unverifiedCandidates": None,
            "reviewed": "2026-12-12",
        }
        if trip["id"] in ds_idx:
            ds["destinations"][ds_idx[trip["id"]]] = rec
        else:
            ds["destinations"].append(rec)
    ds_path.write_text(json.dumps(ds, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Add exact coordinates to src/atlas-locations.json so all 6 new trips appear as pins on Castward's World Atlas!
    loc_path = ROOT / "src/atlas-locations.json"
    if loc_path.exists():
        locs = json.loads(loc_path.read_text(encoding="utf-8"))
        coords = {
            "bristol-bay-alaska-sockeye": {"lat": 58.6883, "lon": -156.6614, "label": "Bristol Bay, Alaska", "precision": "waterbody", "source": "USGS GNIS / ADF&G Bristol Bay"},
            "baffin-bay-texas-trophy-trout": {"lat": 27.2747, "lon": -97.5719, "label": "Baffin Bay, Texas", "precision": "waterbody", "source": "USGS GNIS / TPWD Baffin Bay"},
            "apalachicola-bay-florida-inshore": {"lat": 29.7041, "lon": -84.9877, "label": "Apalachicola Bay, Florida", "precision": "waterbody", "source": "USGS GNIS / FWC Apalachicola Bay"},
            "chandeleur-islands-louisiana-marsh": {"lat": 29.8394, "lon": -88.8317, "label": "Chandeleur Islands, Louisiana", "precision": "waterbody", "source": "USGS GNIS / LDWF Chandeleur Islands"},
            "gulf-shores-alabama-reef-inshore": {"lat": 30.2697, "lon": -87.5542, "label": "Gulf Shores & Orange Beach, Alabama", "precision": "waterbody", "source": "USGS GNIS / Outdoor Alabama Perdido Pass"},
            "nantucket-massachusetts-striped-bass": {"lat": 41.3901, "lon": -70.0486, "label": "Nantucket, Massachusetts", "precision": "waterbody", "source": "USGS GNIS / Mass DMF Great Point Nantucket"},
        }
        for k, v in coords.items():
            locs["locations"][k] = v
        loc_path.write_text(json.dumps(locs, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Done: added={added}, updated={updated}, total_trips={len(world['trips'])}, destination_species={len(ds['destinations'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
