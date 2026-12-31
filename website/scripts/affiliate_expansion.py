"""Contextual Amazon Associates gear recommendations for eligible Castward pages.

Matches named fishing tackle, tools, fly-tying supplies, safety gear and clothing
mentioned in page prose/tables, plus curated kits for interactive calculators,
destination hubs, environments and field guides that lack a shopping list.
Never invents prices, ratings, stock status or unverified specs.
"""
import re
from html import escape as E
from html.parser import HTMLParser
from urllib.parse import urlencode

DISCLOSURE = (
    'Castward earns a commission from qualifying Amazon purchases, at no extra cost to you. '
    '<a href="/affiliate-disclosure/">Affiliate disclosure</a>. '
    'These are category searches — confirm sizing, local tackle regulations, and what your guide supplies before buying.'
)

# Curated route-specific gear blocks for flagship pages where tools/trips/guides call for specific equipment.
CURATED_KITS = {
    '/tools/fish-weight-calculator/': {
        'eyebrow': 'Pro tackle setup: weighing and sonar',
        'title': 'Pro Tackle Setup for Weighing, Measuring & Locating Fish',
        'intro': 'Pair your length-girth weight estimate with field-proven scales, bump boards, and castable sonar.',
        'items': [
            ('Rapala Touch Screen Digital Fish Scale (50 lb)', 'Rapala Touch Screen digital fishing scale 50 lb', 'Locks in exact catch weights and tracks multi-fish bag totals on boats or banks.'),
            ('Garmin Striker Cast GPS Castable Sonar', 'Garmin Striker Cast GPS Fish Finder', 'Maps depth contours, water temperature, and fish arches directly from shore, dock, or kayak.'),
            ('Rigid Aluminum Fishing Bump Board Ruler (36 in)', 'aluminum fishing bump board ruler 36 inch', 'Gives fast, flat total-length readings for slot-limit verification and weight-formula accuracy.'),
            ('Flexible Waterproof Fish Girth & Length Tape', 'fishing soft measuring tape waterproof girth length', 'Wraps cleanly around girth on wet, slippery fish without harming slime coats.'),
            ('Rubber-Mesh Catch-and-Release Landing Net', 'rubber mesh fishing landing net catch and release', 'Protects fish scales and prevents treble hooks from tangling during quick measurements.'),
        ],
    },
    '/tools/fishing-knots/': {
        'eyebrow': 'Pro tackle setup: line and leaders',
        'title': 'Pro Tackle Setup for Stronger Mainline-to-Leader Knots',
        'intro': 'Matched braided mainline, fluorocarbon leaders, and flush braid cutters make Palomar, Uni, and FG knots hold under heavy drag.',
        'items': [
            ('PowerPro Spectra Braided Fishing Line (15–30 lb)', 'PowerPro Spectra braided fishing line 300 yard', 'Zero-stretch braided mainline built for crisp Palomar, Uni, and FG-to-leader connections.'),
            ('Seaguar Blue Label Fluorocarbon Leader', 'Seaguar Blue Label fluorocarbon fishing leader', 'High-abrasion, low-visibility 100% fluorocarbon leader material trusted for Double Uni and FG knots.'),
            ('Stainless Braid-Cutting Fishing Line Nippers', 'stainless fishing line nippers braid cutter lanyard', 'Flush-cuts braid, fluorocarbon, and mono tag ends cleanly without fraying fibers.'),
            ('Long-Nose Aluminum Pliers with Braid Cutters', 'long nose aluminum fishing pliers braid cutter sheath', 'Cinches heavy leader knots safely without pulling against sharp hook points.'),
            ('Quick Fishing Knot-Tying Tool', 'fishing knot tying tool nail knot tie fast', 'Guides consistent wraps for nail, clinch, and snell knots with cold or wet hands.'),
        ],
    },
    '/tools/fishing-hook-size-chart/': {
        'eyebrow': 'HOOKS & TERMINAL TACKLE',
        'title': 'Hooks and terminal tackle to match the chart',
        'intro': 'Stock the core hook styles and a dry organizer so you can match bait size and local barbless or circle-hook rules.',
        'items': [
            ('Inline Circle Hook Assortment', 'inline non offset circle fishing hooks assortment kit', 'Required in many saltwater and live-bait fisheries to promote clean corner-of-mouth hooksets.'),
            ('Barbless Fishing Hooks Assortment', 'barbless fishing hooks trout panfish assortment', 'Meets catch-and-release and selective-gear river rules while speeding up unhooking.'),
            ('Wide-Gap EWG Soft Plastic Worm Hooks', 'ewg extra wide gap fishing hooks 2/0 3/0 4/0', 'Pairs with soft plastics for weedless Texas rigs around grass, wood, and rock.'),
            ('Long-Nose Hook Remover Pliers', 'long nose fishing pliers hook remover stainless', 'Reaches deep hooks cleanly and lets you pinch down barbs when regulations require barbless.'),
            ('Waterproof Terminal Tackle Box', 'waterproof terminal tackle box hooks sinkers divider', 'Keeps rust off hook assortments and separates sizes clearly on wet decks or shorelines.'),
        ],
    },
    '/tools/fishing-line-spool-calculator/': {
        'eyebrow': 'LINE & SPOOLING GEAR',
        'title': 'Fishing line and spooling tools',
        'intro': 'Pair your reel capacity calculation with fresh main line, backing, and a tensioned spooler to prevent line twist.',
        'items': [
            ('Braided Fishing Line Spool', 'braided fishing line 4 strand 8 strand 300 yards', 'Thin diameter increases reel capacity and sensitivity across spinning and baitcasting reels.'),
            ('Fluorocarbon Fishing Line Spool', '100 percent fluorocarbon fishing line spool', 'Sinks faster than mono and resists abrasion around rocks, timber, and dock pilings.'),
            ('Monofilament Backing Line Spool', 'monofilament fishing line spool backing', 'Prevents braided main line from slipping on smooth reel arbors and fills deep spools economically.'),
            ('Portable Fishing Line Spooler Station', 'fishing line spooler winder tension reel', 'Applies steady tension while filling spinning or casting reels so line lays evenly without twists.'),
            ('Serrated Braid Fishing Scissors', 'serrated fishing braid scissors stainless steel', 'Cuts slick braided line cleanly without crushing fibers before you tie your arbor knot.'),
        ],
    },
    '/tools/ice-thickness-safety-chart/': {
        'eyebrow': 'ICE SAFETY & CHECKING GEAR',
        'title': 'Essential gear for checking ice and staying safe',
        'intro': 'Never judge ice by sight alone. Check thickness as you walk out and wear self-rescue gear over early or variable ice.',
        'items': [
            ('Retractable Ice Safety Picks', 'retractable ice fishing safety picks whistle lanyard', 'Worn around the neck so you can grip wet ice and pull yourself out in a breakthrough.'),
            ('Heavy-Duty Ice Spud Bar (Chisel)', 'heavy duty ice fishing spud bar chisel', 'Tests early-ice strength ahead of every step before you commit your weight.'),
            ('Traction Ice Cleats for Boots', 'ice cleats traction crampons winter fishing boots', 'Prevents slips on bare wind-swept lake ice while hauling a sled or drilling holes.'),
            ('Hand Ice Auger', 'hand ice fishing auger 6 inch blades', 'Drills quick test holes to verify actual clear-ice thickness with a tape or ruler.'),
            ('Floating Ice Safety Throw Rope', 'floating water rescue throw bag rope 50 ft', 'Lets fishing partners assist someone in the water from solid ice without adding risk.'),
        ],
    },
    '/tools/fishing-calendar/': {
        'eyebrow': 'PLAN & PACK · TIDE & SEASON GEAR',
        'title': 'Water-matched gear for dialing in spring, neap, and seasonal windows',
        'intro': 'Match your selected calendar date with low-glare optics, moving-current line and leaders, and dry tackle storage.',
        'modified': '2026-12-30',
        'items': [
            ('Polarized Copper/Amber Fishing Sunglasses', 'polarized copper amber fishing sunglasses uv protection', 'Cuts glare at low sun angles so you can track tidal seams, shallow structure, and cruising fish.'),
            ('PowerPro Braided Line + Fluorocarbon Leader', 'PowerPro braided fishing line fluorocarbon leader', 'Zero-stretch mainline and abrasion-resistant leader built for both heavy spring-tide rips and clear neap-tide finesse.'),
            ('Waterproof Roll-Top Tackle Dry Bag (20L)', 'waterproof roll top dry bag 20l fishing tackle', 'Keeps seasonal lure trays, licenses, and spare layers dry across piers, banks, and skiffs.'),
            ('Waterproof Fishing Logbook & Tide Journal', 'waterproof fishing logbook journal weather tide', 'Tracks moon phases, spring/neap tide windows, barometric fronts, and productive lures year over year.'),
        ],
    },
    '/tools/tides/': {
        'eyebrow': 'COASTAL & TIDE FISHING GEAR',
        'title': 'Gear for fishing moving tides and coastal flats',
        'intro': 'Moving water rewards secure footing, dry storage, and saltwater-resistant tackle.',
        'items': [
            ('Polarized Saltwater Fishing Sunglasses', 'polarized copper green mirror fishing sunglasses', 'Improves visibility into shallow tidal channels, sandbars, and grass flats.'),
            ('Saltwater Wading Boots', 'saltwater wading boots non slip fishing', 'Protects feet from oysters, barnacles, and slick jetty rock on dropping tides.'),
            ('Waterproof Roll-Top Dry Bag', 'waterproof roll top dry bag 20l boating', 'Keeps phones, licenses, and spare layers dry against salt spray and rising water.'),
            ('Inshore Medium-Fast Spinning Combo', 'inshore saltwater spinning rod and reel combo 3000', 'Corrosion-resistant setup for casting jigs, topwaters, and live bait along tidal rips.'),
        ],
    },
    '/tools/weather/': {
        'eyebrow': 'WEATHER-READY FISHING GEAR',
        'title': 'Gear for wind, rain, sun, and shifting fronts',
        'intro': 'Comfortable layers and dry electronics let you stay focused when barometric pressure drops and wind picks up.',
        'items': [
            ('Breathable Waterproof Fishing Rain Jacket', 'waterproof breathable fishing rain jacket hood', 'Blocks wind-driven rain and boat spray without trapping sweat during active casting.'),
            ('UPF 50+ Sun Protection Fishing Hoodie', 'upf 50 fishing sun hoodie lightweight', 'Shields arms, neck, and ears during long exposed days on open water.'),
            ('Waterproof Floating Phone Pouch', 'waterproof floating phone pouch lanyard', 'Protects your phone for radar checks and emergency calls in heavy rain or spray.'),
            ('Polarized Fishing Sunglasses', 'polarized fishing sunglasses wraparound uv400', 'Reduces wind eye fatigue and glare across both overcast flats and bright chop.'),
        ],
    },
    '/destinations/bozeman/': {
        'eyebrow': 'MONTANA RIVER GEAR',
        'title': 'Recommended gear for Bozeman trout waters',
        'intro': 'Freestone rivers and spring creeks around Bozeman call for reliable wading traction, 5-weight fly tackle, and sun/rain layers.',
        'items': [
            ('5-Weight Fly Rod & Reel Outfit', '9ft 5wt fly rod and reel combo trout', 'Versatile backbone for Madison, Gallatin, and Yellowstone dry flies, nymphs, and light streamers.'),
            ('Breathable Chest Waders & Wading Boots', 'breathable stockingfoot chest waders wading boots', 'Essential for cool snowmelt flows and slick river cobble across southwest Montana.'),
            ('Polarized Amber Fishing Sunglasses', 'polarized amber fly fishing sunglasses', 'Cuts surface glare to spot riffle seams, drop-offs, and rising trout.'),
            ('Fluorocarbon Fly Fishing Tippet Spools', 'fluorocarbon fly fishing tippet 4x 5x 6x', 'Low-visibility abrasion resistance for clear spring creeks and rocky freestone runs.'),
            ('Rubber-Mesh Trout Landing Net', 'wooden frame rubber mesh trout landing net', 'Supports quick catch-and-release handling in cool trout streams.'),
        ],
    },
    '/destinations/florida-keys/': {
        'eyebrow': 'FLORIDA KEYS GEAR',
        'title': 'Recommended gear for Florida Keys flats and boats',
        'intro': 'Bright tropical sun, clear shallow flats, and salty boat spray demand high-contrast optics and corrosion-resistant essentials.',
        'items': [
            ('Polarized Copper/Amber Saltwater Sunglasses', 'polarized saltwater fishing sunglasses copper lens', 'Critical for sight-fishing bonefish, permit, and tarpon across sunlit turtle grass and sand.'),
            ('UPF 50+ Fishing Sun Hoodie & Neck Gaiter', 'upf 50 fishing sun hoodie neck gaiter', 'All-day UV protection on open skiffs and offshore decks without heavy grease.'),
            ('Waterproof Boat Dry Bag', 'waterproof dry bag 20l boat fishing', 'Keeps spare layers, camera, and personal items salt-free during choppy crossings.'),
            ('Inshore Saltwater Spinning Combo', 'saltwater inshore spinning rod reel combo 4000', 'Handles snapper, seatrout, jacks, and bridge fishing when fishing DIY or from shore.'),
            ('Saltwater Aluminum Fishing Pliers', 'saltwater corrosion resistant fishing pliers braid cutter', 'Unhooks toothy reef and flats species safely and snips heavy mono or braid leaders.'),
        ],
    },
    '/destinations/yakutat/': {
        'eyebrow': 'ALASKA SALMON & STEELHEAD GEAR',
        'title': 'Recommended gear for Yakutat coastal rivers',
        'intro': 'Coastal Alaska rainforest weather and heavy migratory salmon demand stormproof shells and sturdy wading gear.',
        'items': [
            ('Breathable Heavy-Duty Chest Waders', 'heavy duty breathable chest waders fishing', 'Built for cold coastal rivers like the Situk and long gravel-bar walks.'),
            ('Waterproof Alaska Rain Jacket', 'waterproof fishing rain jacket heavy rain breathable', 'Sustained rainforest showers require sealed seams and storm cuffs.'),
            ('Smartwool Classic Thermal 250 Merino Base Layer', 'Smartwool Classic Thermal 250 merino wool base layer', 'Retains warmth under waders through chilly mornings and damp coastal mist.'),
            ('Darn Tough Over-the-Calf Merino Wading Socks', 'Darn Tough merino wool over the calf cushion socks', 'Cushioned merino wool stays warm inside stockingfoot neoprene booties all day.'),
            ('Medium-Heavy Salmon Spinning or Fly Setup', 'medium heavy salmon steelhead fishing rod 8ft 6in', 'Enough length and drag capacity for fresh ocean-run coho, pink, and sockeye salmon.'),
            ('Waterproof Roll-Top Dry Pack', 'waterproof backpack dry bag 30l fishing', 'Keeps spare dry gloves, lunch, and camera gear completely dry on river floats.'),
        ],
    },
    '/environments/backcountry-small-streams/': {
        'eyebrow': 'SMALL STREAM GEAR',
        'title': 'Compact gear for backcountry small streams',
        'intro': 'Tight brush canopies and hike-in creeks reward packable rods, minimal tackle, and grippy wet-wading or wading footwear.',
        'items': [
            ('Packable 4-Piece Light Fly or Spinning Rod', '4 piece ultralight travel fishing rod tube', 'Packs neatly on a trail pack and casts accurately in tight overhead cover.'),
            ('Compact Chest Pack or Sling Bag', 'fishing sling pack chest pack waterproof', 'Carries fly boxes, nippers, and tippet cleanly without snagging streamside brush.'),
            ('Barbless Small-Stream Hooks & Flies', 'barbless trout dry fly nymph assortment', 'Makes quick releases easy on wild headwater trout and meets special-regulation rules.'),
            ('Polarized Amber Fishing Sunglasses', 'polarized amber fishing sunglasses', 'Reveals undercut banks, pocket water, and spook-prone stream trout.'),
        ],
    },
    '/environments/piers-jetties-bridges/': {
        'eyebrow': 'PIER & JETTY GEAR',
        'title': 'Recommended gear for piers, jetties, and bridges',
        'intro': 'Elevated decks, barnacle-covered pilings, and strong currents call for abrasion-resistant leader and sturdy drop tools.',
        'items': [
            ('Saltwater Medium-Heavy Spinning Combo', '8ft saltwater spinning rod and reel combo', 'Provides leverage to steer fish away from pilings and cast past jetty rocks.'),
            ('Fluorocarbon Saltwater Leader Spool', '30 lb fluorocarbon fishing leader saltwater', 'Resists abrasion from concrete pilings, oysters, and jetty boulders.'),
            ('Collapsible Pier Drop Net', 'collapsible pier fishing drop net rope', 'Safely hoists heavier fish up to high piers and bridge railings without breaking line.'),
            ('Pyramid & Egg Sinker Terminal Kit', 'pyramid sinker egg sinker saltwater fishing kit', 'Holds bait steady in shifting tidal currents around inlets and jetties.'),
        ],
    },
    '/environments/rocky-shores-kelp/': {
        'eyebrow': 'ROCKY SHORE & KELP GEAR',
        'title': 'Recommended gear for rocky shorelines and kelp edges',
        'intro': 'Slick coastal rock and snag-prone kelp require reliable foot traction and strong, abrasion-resistant terminal tackle.',
        'items': [
            ('Studded Coastal Wading Boots / Rock Cleats', 'studded wading boots rock fishing traction', 'Adds critical grip on wet algae-covered shoreline rock and boulders.'),
            ('Braided Main Line & Heavy Mono Leader', '30 lb braided fishing line 25 lb leader', 'Cuts through kelp fronds cleanly while withstanding rocky bottom abrasion.'),
            ('Weedless Swimbaits & Bucktail Jigs', 'weedless swimbait saltwater kelp fishing lures', 'Work along kelp edges and rock ledges with fewer bottom hang-ups.'),
            ('Waterproof Waist Pack / Dry Bag', 'waterproof fishing waist pack saltwater', 'Keeps spare lures, pliers, and phone dry against breaking shore spray.'),
        ],
    },
    '/trips/keys-offshore/': {
        'eyebrow': 'OFFSHORE CHARTER GEAR',
        'title': 'Personal gear for a Florida Keys offshore charter',
        'intro': 'Most offshore charters supply rods and tackle — pack sun protection, glare-cutting eyewear, and dry storage.',
        'items': [
            ('Polarized Blue-Mirror Offshore Sunglasses', 'polarized blue mirror offshore fishing sunglasses', 'Built for open-ocean glare when spotting weedlines, birds, and diving pelagics.'),
            ('UPF 50+ Breathable Sun Hoodie', 'upf 50 fishing sun hoodie men women', 'Protects against intense offshore UV reflection all day on an open deck.'),
            ('Waterproof Roll-Top Boat Dry Bag', 'waterproof boat dry bag 20l', 'Keeps wallets, phones, and dry shirts protected from cockpit spray.'),
            ('Non-Slip Boat Deck Boots or Shoes', 'non marking boat deck shoes fishing', 'Provides secure footing on wet fiberglass decks without scuffing the boat.'),
            ('Motion Sickness Relief Wristbands / Aid', 'motion sickness relief bands sea travel', 'Smart backup for rolling Gulf Stream swells if you are new to offshore boats.'),
        ],
    },
    '/guides/how-to-tie-a-woolly-bugger/': {
        'eyebrow': 'FLY TYING MATERIALS & TOOLS',
        'title': 'Materials and tools for tying a Woolly Bugger',
        'intro': 'Gather a sturdy streamer hook, marabou, chenille, saddle hackle, and basic vise tools before starting Step 1.',
        'items': [
            ('Rotary Fly Tying Vise & Starter Tool Kit', 'fly tying vise starter tool kit bobbin scissors', 'Holds size 6–10 streamer hooks steadily and includes bobbin, scissors, and whip finisher.'),
            ('3XL Streamer Fly Tying Hooks (Size 6–10)', '3xl streamer fly tying hooks size 8', 'Long shank provides room for the chenille body and palmered hackle wraps.'),
            ('Strung Marabou Feathers (Black / Olive)', 'strung marabou fly tying feathers black olive', 'Creates the signature breathing tail motion that triggers trout and bass strikes.'),
            ('Medium Fly Tying Chenille & Saddle Hackle', 'medium fly tying chenille saddle hackle pack', 'Builds a full tapered body with lifelike pulsed hackle legs.'),
            ('6/0 Fly Tying Thread & Head Cement', '6/0 fly tying thread bobbin head cement', 'Locks down bulky streamer materials cleanly and seals the final whip finish.'),
        ],
    },
    '/guides/how-to-tie-a-pheasant-tail-nymph/': {
        'eyebrow': 'FLY TYING MATERIALS & TOOLS',
        'title': 'Materials and tools for tying a Pheasant Tail Nymph',
        'intro': 'Classic slim-profile nymphs tie cleanly with natural ringneck pheasant tail fibers, fine copper wire, and peacock herl.',
        'items': [
            ('Ringneck Pheasant Tail Feathers', 'ringneck pheasant tail feathers fly tying', 'Forms the tail, segmented abdomen, wingcase, and legs of the pattern.'),
            ('Fine Copper Fly Tying Wire', 'fine copper wire fly tying nymph ribbing', 'Counter-ribbed over the pheasant tail body to add subtle flash and durability.'),
            ('Standard Nymph Fly Tying Hooks (Size 14–18)', 'standard nymph fly tying hooks size 14 16', 'Matches common mayfly nymph proportions across freestone and spring creeks.'),
            ('Peacock Herl & Slotted Tungsten Beads', 'peacock herl tungsten fly tying beads', 'Creates the dark iridescent thorax and helps beadhead variants reach the bottom fast.'),
            ('Fine-Point Fly Tying Scissors & Bobbin', 'fine point fly tying scissors ceramic bobbin', 'Delivers tight thread tension and precise trims on small size 16–18 hooks.'),
        ],
    },
    '/guides/how-to-tie-a-san-juan-worm/': {
        'eyebrow': 'FLY TYING MATERIALS & TOOLS',
        'title': 'Materials and tools for tying a San Juan Worm',
        'intro': 'One of the fastest beginner flies to tie — you only need curved scud hooks, ultra chenille, and strong thread.',
        'items': [
            ('Ultra Chenille / Vernille (Red, Pink, Brown)', 'ultra chenille fly tying worm red pink brown', 'Gives the segmented aquatic-worm profile without fraying after multiple fish.'),
            ('Curved Scud / Grub Fly Tying Hooks (Size 12–14)', 'scud pupa curved fly tying hooks size 12 14', 'Follows the natural curve of drifting worms in tailwaters and high-water seams.'),
            ('6/0 Fly Tying Thread & Ceramic Bobbin', '6/0 fly tying thread red brown bobbin', 'Secures the chenille firmly in a few neat thread wraps without cutting through it.'),
            ('Starter Fly Tying Vise & Whip Finisher', 'beginner fly tying vise whip finisher tool', 'Keeps small curved hooks locked securely for clean segment tie-downs.'),
        ],
    },
    '/guides/how-to-tie-a-zebra-midge/': {
        'eyebrow': 'FLY TYING MATERIALS & TOOLS',
        'title': 'Materials and tools for tying a Zebra Midge',
        'intro': 'Minimalist tailwater midges rely on clean thread wraps, fine silver wire ribbing, and properly sized metal beads.',
        'items': [
            ('Curved Midge / Scud Hooks (Size 18–22)', 'curved midge fly tying hooks size 18 20', 'Classic pupa profile for slow tailwaters, spring creeks, and winter trout fishing.'),
            ('Small Brass or Tungsten Fly Tying Beads', '2mm 2.4mm tungsten fly tying beads silver black', 'Adds realistic midge head contrast and helps tiny flies sink into the feeding lane.'),
            ('Extra-Fine Silver Fly Tying Wire', 'extra fine silver wire fly tying midge', 'Creates crisp segmented ribbing along the tapered thread body.'),
            ('8/0 Fine Fly Tying Thread (Black / Red / Olive)', '8/0 fine fly tying thread black red olive', 'Builds a smooth, slim midge taper without crowding the tiny hook eye.'),
        ],
    },
    '/guides/how-to-tie-an-elk-hair-caddis/': {
        'eyebrow': 'FLY TYING MATERIALS & TOOLS',
        'title': 'Materials and tools for tying an Elk Hair Caddis',
        'intro': 'Hollow elk hair and dry-fly hackle keep this classic searching dry fly floating high in pocket water.',
        'items': [
            ('Bleached or Natural Elk Hair & Hair Stacker', 'elk hair fly tying patch hair stacker tool', 'Aligns hollow hair tips evenly so the tented caddis wing floats high and stays visible.'),
            ('Standard Dry Fly Hooks (Size 12–16)', 'standard dry fly tying hooks size 14 16', 'Light-wire construction helps the finished fly ride cleanly on the surface film.'),
            ('Dry Fly Neck Hackle & Superfine Dubbing', 'dry fly hackle feathers superfine dubbing', 'Supports the abdomen with stiff hackle fibers and water-shedding dubbing.'),
            ('Fine Gold Wire & Fly Floatant Gel', 'fly tying gold wire gel fly floatant', 'Reinforces palmered hackle against trout teeth and keeps the wing buoyant.'),
        ],
    },
    '/guides/minnesota-ice-fishing-packing-list/': {
        'eyebrow': 'ICE FISHING PACKING GEAR',
        'title': 'Core gear for your Minnesota ice fishing checklist',
        'intro': 'Confirm what your resort or sleeper-house outfitter supplies first, then cover safety, warmth, and compact tackle.',
        'items': [
            ('Retractable Ice Safety Picks & Cleats', 'ice fishing safety picks boot ice cleats', 'Baseline personal safety gear for walking across slick lake ice.'),
            ('Insulated Waterproof Ice Fishing Boots', 'insulated waterproof winter ice fishing boots', 'Keeps toes warm during long stretches standing over drilled holes.'),
            ('Ice Fishing Rod & Reel Combo (26–30 in)', 'ice fishing rod and reel combo medium light', 'Sensitive tip detects light winter walleye, crappie, and perch bites.'),
            ('Ice Scoop / Skimmer & Compact Tackle Box', 'ice fishing skimmer scoop jig box', 'Clears slush from holes quickly and keeps tungsten jigs organized.'),
            ('Rechargeable Hand Warmers & Headlamp', 'rechargeable hand warmers waterproof headlamp', 'Essential for pre-dawn walks, re-tying in sub-freezing wind, and dusk bite windows.'),
            ('Smartwool Classic Thermal 250 Merino Base Layer', 'Smartwool Classic Thermal Merino 250 Base Layer Crew', '100% merino wool interlock insulates even when damp during static hours on lake ice.'),
            ('Minus33 or Woolx Heavyweight Merino Wool Thermal Set', 'Minus33 merino wool midweight expedition base layer', 'High-warmth merino wool layering alternative for sub-freezing wind and sleeper-house trips.'),
            ('Darn Tough Mountaineering Merino Wool Boot Socks', 'Darn Tough Mountaineering over the calf merino wool socks', 'Full-cushion merino wool keeps toes warm inside winter boots without clammy moisture.'),
        ],
    },
    '/guides/one-week-fishing-trip-checklist/': {
        'eyebrow': 'WEEK-LONG TRIP GEAR',
        'title': 'Travel-ready essentials for a one-week fishing trip',
        'intro': 'Pack modular layers, durable rod protection, and dry storage so a full week on the water stays organized.',
        'items': [
            ('Hard-Shell Fishing Rod Travel Tube', 'hard shell fishing rod travel case tube', 'Protects multi-piece spinning or fly rods in airline luggage or truck beds.'),
            ('Waterproof Fishing Tackle Duffel / Dry Bag', 'waterproof fishing tackle duffel dry bag 40l', 'Keeps spare layers and gear dry across boat rides, lodges, and rainy transfers.'),
            ('Breathable Waterproof Rain Shell', 'waterproof breathable fishing rain jacket', 'Packs small and handles sudden wind squalls across freshwater or coastal trips.'),
            ('Polarized Fishing Sunglasses with Retainer', 'polarized fishing sunglasses strap retainer', 'Cuts water glare all week and prevents accidental drops overboard.'),
            ('Multi-Tool Fishing Pliers & Line Nippers', 'aluminum fishing pliers sheath line nippers', 'Handles hook removal, crimp adjustments, and quick re-ties every day.'),
            ('Smartwool or Icebreaker 200 Merino Wool Base Layer', 'Icebreaker 200 Oasis merino wool base layer', 'Naturally odor-resistant merino wool lets you pack fewer shirts on a full week-long trip.'),
            ('Darn Tough Merino Wool Crew Socks', 'Darn Tough Hiker 1466 merino wool crew socks', 'Durable cushioned merino wool socks stay fresh across multi-day boat and wading trips.'),
        ],
    },
    '/guides/first-offshore-fishing-charter-checklist/': {
        'eyebrow': 'FIRST CHARTER ESSENTIALS',
        'title': 'What to bring on your first offshore fishing charter',
        'intro': 'Your captain provides the heavy offshore rods, reels, and bait — focus on sun, footing, dry storage, and seasickness prep.',
        'items': [
            ('Polarized Offshore Sunglasses (Blue/Grey)', 'polarized offshore fishing sunglasses uv400', 'Essential against intense open-water sun reflection off the cockpit and waves.'),
            ('UPF 50+ Long-Sleeve Fishing Sun Shirt', 'upf 50 long sleeve fishing sun shirt hoodie', 'Keeps skin covered without slippery sunscreen transferring onto rods and reels.'),
            ('Non-Marking Boat Deck Shoes', 'non marking slip resistant boat fishing shoes', 'Grips wet fiberglass decks securely without leaving dark scuff marks.'),
            ('Compact Waterproof Boat Dry Bag', 'waterproof dry bag 15l 20l boat', 'Protects your phone, wallet, license, and spare shirt from cockpit spray.'),
            ('Motion Sickness Relief Bands / Aid', 'motion sickness relief wristbands sea travel', 'Good peace of mind for first-time offshore anglers heading into open swell.'),
        ],
    },
    '/guides/first-tarpon-fishing-trip/': {
        'eyebrow': 'TARPON TRIP ESSENTIALS',
        'title': 'Personal gear for your first tarpon fishing trip',
        'intro': 'Ask your guide whether they provide 11–12 wt fly rods or heavy spinning setups, and bring sharp optics and sun gear.',
        'items': [
            ('High-Contrast Polarized Copper Sunglasses', 'polarized copper amber saltwater fishing sunglasses', 'Lets you spot rolling or laid-up tarpon moving across dark flats and channels.'),
            ('UPF 50+ Sun Hoodie & Sun Gloves', 'upf 50 fishing sun hoodie fingerless sun gloves', 'Protects hands from line burn and all-day tropical skiff glare.'),
            ('Fluorocarbon Shock Leader (40–80 lb)', 'fluorocarbon saltwater shock leader 60 lb', 'Stands up to tarpon raspy jaws during long runs and aerial jumps.'),
            ('Waterproof Flats Dry Bag', 'waterproof dry bag 20l skiff fishing', 'Keeps extra shirts, camera, and snacks dry on open skiff runs.'),
        ],
    },
    '/guides/guided-fishing-trip-questions/': {
        'eyebrow': 'GUIDED TRIP ESSENTIALS',
        'title': 'Personal items guides usually expect you to bring',
        'intro': 'Even full-service guides normally ask guests to bring their own eyewear, weather layers, and dry personal storage.',
        'items': [
            ('Polarized Fishing Sunglasses', 'polarized fishing sunglasses uv protection', 'Protects your eyes from hooks and cuts surface glare so you see structure and strikes.'),
            ('Packable Waterproof Rain Jacket', 'packable waterproof fishing rain jacket', 'Handles sudden rain squalls or morning boat spray without taking up deck space.'),
            ('UPF 50+ Sun Shirt & Wide-Brim Hat', 'upf 50 fishing sun shirt boonie hat', 'Keeps you comfortable through full-day exposure on open boats or rivers.'),
            ('Waterproof Dry Bag for Personal Gear', 'waterproof dry bag 15l 20l boating', 'Keeps phone, license, and medications dry in any boat or drift skiff.'),
        ],
    },
    '/guides/florida-visitor-fishing-license-planner/': {
        'eyebrow': 'FLORIDA FISHING ESSENTIALS',
        'title': 'Handy gear for a Florida fishing trip',
        'intro': 'Once your FWC license and reef/shoreline permits are sorted, pack a waterproof license pouch and core Florida coastal gear.',
        'items': [
            ('Waterproof Floating Phone & License Pouch', 'waterproof floating phone pouch lanyard fishing', 'Keeps digital or printed FWC licenses dry and ready to show on the water.'),
            ('Polarized Saltwater Fishing Sunglasses', 'polarized copper saltwater fishing sunglasses', 'Cuts glare across Florida flats, piers, and freshwater lakes.'),
            ('UPF 50+ Fishing Sun Hoodie', 'upf 50 fishing sun hoodie lightweight', 'Breathable UV protection for year-round Florida heat and humidity.'),
            ('Inline Circle Hook Saltwater Kit', 'inline circle hooks saltwater fishing assortment', 'Required for many Florida reef fish species alongside a dehooking tool.'),
        ],
    },
    '/tools/fishing-rod-power-action-chart/': {
        'eyebrow': 'Pro tackle setup: rods and combos',
        'title': 'Pro Tackle Setup Matched to Rod Power & Action',
        'intro': 'Pair your target power and action blank with proven freshwater or saltwater combos, braided mainline, and fluorocarbon leader.',
        'items': [
            ('Ugly Stik GX2 Medium Spinning Rod & Reel Combo', 'Ugly Stik GX2 spinning rod and reel combo', 'Field-proven freshwater workhorse blank with clear-tip sensitivity for bass, walleye, and trout.'),
            ('Penn Battle III Inshore Saltwater Spinning Combo', 'Penn Battle III saltwater spinning rod and reel combo', 'Full metal body and HT-100 carbon drag built for redfish, striped bass, snook, and pier surf.'),
            ('PowerPro Spectra Braided Fishing Line (15–20 lb)', 'PowerPro Spectra braided fishing line 300 yard', 'Thin diameter maximizes casting distance and transmits subtle bottom bites through fast-action tips.'),
            ('Seaguar Blue Label Fluorocarbon Leader', 'Seaguar Blue Label fluorocarbon fishing leader', 'Low-visibility abrasion buffer between braided mainline and terminal lures around rock and wood.'),
            ('Costa Polarized Copper/Amber Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses', 'Cuts surface glare so you can read shallow structure, weed edges, and cruising fish.'),
        ],
    },
    '/species/largemouth-bass/': {
        'eyebrow': 'Pro tackle setup: largemouth bass',
        'title': 'Pro Tackle Setup for Largemouth Bass',
        'intro': 'Proven braid-to-fluoro line, versatile medium-heavy blanks, polarized sight optics, and catch-weighing tools for ponds and reservoirs.',
        'items': [
            ('PowerPro Spectra Braided Line (20–30 lb)', 'PowerPro Spectra braided fishing line 30 lb', 'Slices heavy lily pads, grass mats, and submerged wood with zero stretch on Texas rigs and frogs.'),
            ('Seaguar Blue Label Fluorocarbon Leader (12–15 lb)', 'Seaguar Blue Label fluorocarbon leader 15 lb', 'Stealthy clear-water leader for jigs, shaky heads, crankbaits, and finesse plastics.'),
            ('Ugly Stik GX2 / Medium-Heavy Bass Spinning Combo', 'Ugly Stik GX2 spinning rod and reel combo', 'Dependable all-around bass setup covering soft plastics, topwaters, and spinnerbaits.'),
            ('Costa Polarized Copper/Amber Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses copper', 'Reveals shallow bedding fish, submerged timber, and weed-edge drop-offs in bright sun.'),
            ('Rapala Touch Screen Digital Fish Scale', 'Rapala Touch Screen digital fishing scale', 'Verifies personal-best bass weights cleanly before quick catch-and-release.'),
            ('Garmin Striker Cast GPS Fish Finder', 'Garmin Striker Cast GPS Fish Finder', 'Maps shore-accessible drop-offs, brush piles, and thermocline depths from bank or kayak.'),
        ],
    },
    '/species/smallmouth-bass/': {
        'eyebrow': 'Pro tackle setup: smallmouth bass',
        'title': 'Pro Tackle Setup for River & Lake Smallmouth Bass',
        'intro': 'Clear rocky rivers and northern lakes call for thin braided mainline, invisible fluorocarbon leaders, and high-contrast polarized lenses.',
        'items': [
            ('PowerPro Spectra Braided Line (10–15 lb)', 'PowerPro Spectra braided fishing line 15 lb', 'Casts light Ned rigs, tubes, and jerkbaits far across clear rocky shoals.'),
            ('Seaguar Blue Label Fluorocarbon Leader (8–10 lb)', 'Seaguar Blue Label fluorocarbon leader 8 lb', 'Resists zebra-mussel and river-boulder abrasion while staying nearly invisible.'),
            ('Ugly Stik GX2 Medium-Light Spinning Combo', 'Ugly Stik GX2 medium light spinning combo', 'Forgiving tip cushions acrobatic smallmouth jumps on light line.'),
            ('Costa Polarized Copper Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses copper', 'Spots cruising bronzebacks over gravel bars, boulders, and clear tailraces.'),
            ('Rapala Digital Fish Scale', 'Rapala digital fishing scale waterproof', 'Confirms exact smallmouth weights fast while minimizing air exposure.'),
        ],
    },
    '/species/rainbow-trout/': {
        'eyebrow': 'Pro tackle setup: rainbow trout',
        'title': 'Pro Tackle Setup for Stream & Lake Rainbow Trout',
        'intro': 'Light spinning setups, clear fluorocarbon leader, polarized amber optics, and rubber-mesh nets for delicate catch-and-release trout.',
        'items': [
            ('Ugly Stik GX2 Ultralight Trout Spinning Combo', 'Ugly Stik GX2 ultralight spinning rod reel combo', 'Throws 1/16 oz inline spinners, spoons, and trout magnets cleanly on light line.'),
            ('Seaguar Blue Label Fluorocarbon Leader (4–6 lb)', 'Seaguar Blue Label fluorocarbon leader 6 lb', 'Ultra-clear, abrasion-resistant leader for pressured tailwaters and clear lakes.'),
            ('Costa Polarized Amber/Copper Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses amber', 'Cuts riffle glare to read pocket water seams and rising trout.'),
            ('Rubber-Mesh Trout Catch-and-Release Landing Net', 'rubber mesh trout landing net magnetic release', 'Protects delicate trout scales and keeps barbless hooks tangle-free.'),
        ],
    },
    '/species/walleye/': {
        'eyebrow': 'Pro tackle setup: walleye',
        'title': 'Pro Tackle Setup for Jigging & Trolling Walleye',
        'intro': 'Sensitivity is everything for light walleye bites—pair thin hi-vis braid with fluorocarbon leader and castable depth sonar.',
        'items': [
            ('PowerPro Spectra Braided Line (10–15 lb)', 'PowerPro Spectra braided fishing line 10 lb', 'Zero-stretch mainline transmits subtle bottom taps on 1/8–3/8 oz walleye jigs.'),
            ('Seaguar Blue Label Fluorocarbon Leader (8–10 lb)', 'Seaguar Blue Label fluorocarbon leader 10 lb', 'Prevents bite-offs on sharp walleye teeth and rocky reef structure.'),
            ('Garmin Striker Cast GPS Fish Finder', 'Garmin Striker Cast GPS Fish Finder', 'Locates rock humps, weed-edge transitions, and suspended schools along breaklines.'),
            ('Rapala Touch Screen Digital Fish Scale', 'Rapala Touch Screen digital fishing scale', 'Checks keeper weights and trophy walleye catches accurately in cold spray.'),
        ],
    },
    '/species/red-drum/': {
        'eyebrow': 'Pro tackle setup: redfish (red drum)',
        'title': 'Pro Tackle Setup for Inshore Redfish & Flats',
        'intro': 'Saltwater-sealed drag, 20-lb braid, abrasion-proof fluorocarbon leader, and copper polarized optics for tailing redfish.',
        'items': [
            ('Penn Battle III Inshore Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 3000 4000', 'Full metal frame and sealed drag stand up to marsh salt and bull-red runs.'),
            ('PowerPro Spectra Braided Line (20 lb)', 'PowerPro Spectra braided fishing line 20 lb 300 yard', 'Long casting reach across oyster bars, grass flats, and tidal drains.'),
            ('Seaguar Blue Label Fluorocarbon Leader (20–30 lb)', 'Seaguar Blue Label fluorocarbon leader 25 lb', 'Protects against crushed oyster shells and dock pilings along coastal marshes.'),
            ('Costa Polarized Green-Mirror Copper Sunglasses', 'Costa Del Mar polarized fishing sunglasses green mirror', 'Cuts coastal glare to sight-cast tailing reds in shallow backwater.'),
        ],
    },
    '/species/striped-bass/': {
        'eyebrow': 'Pro tackle setup: striped bass',
        'title': 'Pro Tackle Setup for Coastal & Reservoir Striped Bass',
        'intro': 'Heavy-duty saltwater spinning gear, braided mainline, and abrasion-proof leaders built for surf rips, jetties, and schooling stripers.',
        'items': [
            ('Penn Battle III 4000–5000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 4000 5000', 'Reliable high-drag reel for surf casting, tidal rips, and bridge currents.'),
            ('PowerPro Spectra Braided Line (30 lb)', 'PowerPro Spectra braided fishing line 30 lb', 'Cuts crosswind along beaches and pulls stripers clear of jetty rocks.'),
            ('Seaguar Blue Label Fluorocarbon Leader (30–40 lb)', 'Seaguar Blue Label fluorocarbon leader 40 lb', 'Handles rough gill plates, boulder fields, and heavy bucktail jigs.'),
            ('Costa Polarized Saltwater Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses', 'Spots surface blitzes, bait pods, and current seams in bright coastal glare.'),
            ('Rapala Digital Fish Scale', 'Rapala digital fishing scale 50 lb', 'Weighs slot and trophy striped bass quickly before release.'),
        ],
    },
    '/species/snook/': {
        'eyebrow': 'Pro tackle setup: common snook',
        'title': 'Pro Tackle Setup for Mangrove & Inlet Snook',
        'intro': 'Razor-sharp gill plates and mangrove roots punish light tackle—step up to saltwater spinning reels, 20–30 lb braid, and heavy fluoro.',
        'items': [
            ('Penn Battle III 3000–4000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 3000 4000', 'Smooth carbon drag stops blistering first runs into mangrove roots and bridge pilings.'),
            ('PowerPro Spectra Braided Line (20–30 lb)', 'PowerPro Spectra braided fishing line 20 lb', 'Precision accuracy for skipping soft plastics under shaded docks and overhangs.'),
            ('Seaguar Blue Label Fluorocarbon Leader (30–40 lb)', 'Seaguar Blue Label fluorocarbon leader 30 lb', 'Essential bite-tippet insurance against snook gill plates and barnacles.'),
            ('Costa Polarized Copper/Green-Mirror Sunglasses', 'Costa Del Mar polarized fishing sunglasses green mirror', 'Reveals laid-up snook along shadowed mangrove pockets and beach troughs.'),
        ],
    },
    '/species/channel-catfish/': {
        'eyebrow': 'Pro tackle setup: channel catfish',
        'title': 'Pro Tackle Setup for River & Lake Channel Catfish',
        'intro': 'Durable medium-heavy blanks, abrasion-resistant braid, digital scales, and castable sonar for deep channel holes.',
        'items': [
            ('Ugly Stik GX2 Medium-Heavy Spinning Combo', 'Ugly Stik GX2 medium heavy spinning rod reel combo', 'Tough composite blank built for heavy bottom sinkers, cut bait, and hard river runs.'),
            ('PowerPro Spectra Braided Line (30 lb)', 'PowerPro Spectra braided fishing line 30 lb', 'Resists submerged logjams and gravel-bar abrasion on bottom rigs.'),
            ('Garmin Striker Cast GPS Fish Finder', 'Garmin Striker Cast GPS Fish Finder', 'Pinpoints deep channel drop-offs and submerged timber from the riverbank.'),
            ('Rapala Touch Screen Digital Fish Scale (50 lb)', 'Rapala Touch Screen digital fishing scale 50 lb', 'Accurate digital scale for heavy river channel cats and flatheads.'),
        ],
    },
    '/species/chinook-salmon/': {
        'eyebrow': 'Pro tackle setup: chinook salmon',
        'title': 'Pro Tackle Setup for River & Coastal Chinook Salmon',
        'intro': 'Heavy-current kings test drag smoothness and knot integrity—pair 30–50 lb braid with fluorocarbon leaders and saltwater-sealed reels.',
        'items': [
            ('Penn Battle III 4000–5000 Spinning Combo', 'Penn Battle III spinning rod and reel combo 4000', 'High-capacity spool and smooth carbon drag built for screaming river king runs.'),
            ('PowerPro Spectra Braided Line (30–50 lb)', 'PowerPro Spectra braided fishing line 40 lb', 'High knot strength for heavy spinners, back-bouncing rigs, and estuary trolling.'),
            ('Seaguar Blue Label Fluorocarbon Leader (20–30 lb)', 'Seaguar Blue Label fluorocarbon leader 25 lb', 'Clear, abrasion-resistant leader for fast glacial rivers and rocky coastal bays.'),
            ('Rapala Touch Screen Digital Fish Scale (50 lb)', 'Rapala Touch Screen digital fishing scale 50 lb', 'Logs verified Chinook salmon weights cleanly on the boat or gravel bar.'),
        ],
    },
    '/species/black-crappie/': {
        'eyebrow': 'Pro tackle setup: black crappie',
        'title': 'Pro Tackle Setup for Brush-Pile Black Crappie',
        'intro': 'Ultralight sensitivity, clear fluorocarbon leaders, and castable sonar to pinpoint suspended brush-pile slabs.',
        'items': [
            ('Ugly Stik GX2 Ultralight Spinning Combo', 'Ugly Stik GX2 ultralight spinning rod reel combo', 'Soft tip prevents tearing paper-thin crappie mouths on light jig hooksets.'),
            ('Seaguar Blue Label Fluorocarbon Leader (4–6 lb)', 'Seaguar Blue Label fluorocarbon leader 4 lb', 'Invisible leader for 1/32–1/16 oz crappie jigs in clear impoundments.'),
            ('Garmin Striker Cast GPS Fish Finder', 'Garmin Striker Cast GPS Fish Finder', 'Spots submerged brush piles, bridge pilings, and suspended crappie schools fast.'),
            ('Costa Polarized Amber Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses amber', 'Tracks shallow spawning beds and submerged timber in spring.'),
        ],
    },
    '/species/bluegill/': {
        'eyebrow': 'Pro tackle setup: bluegill and panfish',
        'title': 'Pro Tackle Setup for Pond & Lake Bluegill',
        'intro': 'Fun, durable ultralight combos, light fluorocarbon, and polarized lenses for sight-fishing shallow beds.',
        'items': [
            ('Ugly Stik GX2 Ultralight Spinning Combo', 'Ugly Stik GX2 ultralight spinning rod reel combo', 'Nearly indestructible light blank ideal for bobbers, micro jigs, and family pond trips.'),
            ('Seaguar Blue Label Fluorocarbon Leader (4 lb)', 'Seaguar Blue Label fluorocarbon leader 4 lb', 'Low-visibility light leader that boosts bites in clear neighborhood ponds.'),
            ('Costa Polarized Copper/Amber Sunglasses', 'Costa Del Mar polarized fishing sunglasses amber', 'Helps spot shallow bluegill spawning beds along sand and gravel flats.'),
            ('Garmin Striker Cast GPS Fish Finder', 'Garmin Striker Cast GPS Fish Finder', 'Finds weed edges and deeper summer panfish basins from the bank or dock.'),
        ],
    },
    '/north-america/united-states/texas/lake-fork-lake-and-reservoir-bass/': {
        'eyebrow': 'Pro tackle setup: Lake Fork bass',
        'title': 'Pro Tackle Setup for Lake Fork Trophy Largemouth Bass',
        'intro': 'Submerged timber and heavy hydrilla demand abrasion-resistant braid, strong fluorocarbon leaders, and accurate slot-limit bump boards.',
        'items': [
            ('PowerPro Spectra Braided Line (30–50 lb)', 'PowerPro Spectra braided fishing line 40 lb', 'Pulls big Texas bass clear of standing timber, stumps, and thick hydrilla mats.'),
            ('Seaguar Blue Label Fluorocarbon Leader (15–20 lb)', 'Seaguar Blue Label fluorocarbon leader 15 lb', 'Resists submerged timber abrasion while staying clear on Carolina rigs, jigs, and swimbaits.'),
            ('Rigid Aluminum Fishing Bump Board Ruler (36 in)', 'aluminum fishing bump board ruler 36 inch', 'Checks Lake Fork 16–24 inch slot-limit measurements quickly and accurately before release.'),
            ('Costa Polarized Copper/Amber Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses copper', 'Reveals shallow spawning flats, timber lanes, and grass edges in bright East Texas sun.'),
            ('Rapala Touch Screen Digital Fish Scale (50 lb)', 'Rapala Touch Screen digital fishing scale 50 lb', 'Weighs trophy bass cleanly before quick live release.'),
        ],
    },
    '/north-america/united-states/florida/lake-okeechobee-lake-and-reservoir-bass/': {
        'eyebrow': 'Pro tackle setup: Lake Okeechobee bass',
        'title': 'Pro Tackle Setup for Lake Okeechobee Grass & Shiner Bass',
        'intro': 'Dense bulrushes, cattails, and floating mats call for heavy braided line, circle-hook shiner tackle, and polarized shallow-water optics.',
        'items': [
            ('PowerPro Spectra Braided Line (50–65 lb)', 'PowerPro Spectra braided fishing line 50 lb', 'Cuts cleanly through heavy hydrilla, Kissimmee grass, and reed mats on flipping and shiner rigs.'),
            ('Seaguar Blue Label Fluorocarbon Leader (20 lb)', 'Seaguar Blue Label fluorocarbon leader 20 lb', 'Tough shock leader for swim jigs, topwater frogs, and wild shiner drifts along grass walls.'),
            ('Inline Non-Offset Circle Hooks (5/0–6/0)', 'inline non offset circle hooks 5/0 6/0 freshwater', 'Sets cleanly in the corner of the jaw when drifting live wild shiners around cover.'),
            ('Costa Polarized Copper/Amber Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses copper', 'Spots submerged grass pockets, clean-water lanes, and bedding bass across shallow flats.'),
        ],
    },
    '/species/landlocked-salmon/': {
        'eyebrow': 'Pro tackle setup: landlocked salmon',
        'title': 'Pro Tackle Setup for Coldwater Landlocked Salmon',
        'intro': 'Clear northern lakes and tailrace rivers reward light fluorocarbon leaders, medium-light spinning rods, and knot-friendly rubber nets.',
        'items': [
            ('Ugly Stik GX2 Medium-Light Spinning Combo', 'Ugly Stik GX2 medium light spinning combo', 'Forgiving tip absorbs hard aerial leaps from lake and river landlocked salmon.'),
            ('Seaguar Blue Label Fluorocarbon Leader (6–8 lb)', 'Seaguar Blue Label fluorocarbon leader 8 lb', 'Low-visibility leader for smelt-pattern streamers, spoons, and cold-water trolling.'),
            ('PowerPro Spectra Braided Line (10–15 lb)', 'PowerPro Spectra braided fishing line 10 lb', 'Thin mainline for long shoreline casts and deep spring thermocline sensitivity.'),
            ('Rubber-Mesh Catch-and-Release Landing Net', 'rubber mesh trout landing net catch and release', 'Protects fragile scales and prevents treble hooks from tangling during quick releases.'),
        ],
    },
    '/species/peacock-bass/': {
        'eyebrow': 'Pro tackle setup: peacock bass',
        'title': 'Pro Tackle Setup for Aggressive Peacock Bass',
        'intro': 'Explosive canal and tropical-river strikes test drag smoothness, braided mainline strength, and heavy fluorocarbon abrasion resistance.',
        'items': [
            ('PowerPro Spectra Braided Line (20–30 lb)', 'PowerPro Spectra braided fishing line 30 lb', 'Zero-stretch hooksets on topwater prop baits, jerkbaits, and fast-moving jigs.'),
            ('Seaguar Blue Label Fluorocarbon Leader (20–30 lb)', 'Seaguar Blue Label fluorocarbon leader 25 lb', 'Protects against concrete canal pilings, riprap, and submerged tropical timber.'),
            ('Penn Battle III 3000 Spinning Combo', 'Penn Battle III saltwater spinning combo 3000', 'Smooth carbon drag stops blistering first runs from trophy butterfly and speckled peacocks.'),
            ('Costa Polarized Copper/Amber Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses copper', 'Spots cruising pairs along sunny canal banks, bridge shadows, and shallow sandbars.'),
        ],
    },
    '/species/atlantic-cod/': {
        'eyebrow': 'Pro tackle setup: Atlantic cod',
        'title': 'Pro Tackle Setup for Deep-Water Atlantic Cod',
        'intro': 'Heavy jigs over deep rocky ledges call for low-stretch braid to feel subtle bottom bites and strong saltwater reels.',
        'items': [
            ('PowerPro Spectra Braided Line (40–50 lb)', 'PowerPro Spectra braided fishing line 50 lb', 'Thin diameter cuts strong North Atlantic drift current so jigs stay vertical on bottom.'),
            ('Seaguar Blue Label Fluorocarbon Leader (40–50 lb)', 'Seaguar Blue Label fluorocarbon leader 50 lb', 'Abrasion-resistant shock leader for rocky banks, wrecks, and heavy metal diamond jigs.'),
            ('Penn Battle III 5000–6000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 5000', 'Rigid metal body and sealed drag built for cold saltwater spray and deep bottom lifts.'),
            ('Long-Nose Aluminum Fishing Pliers', 'long nose aluminum fishing pliers braid cutter sheath', 'Unhooks heavy jig trebles safely in cold wet hands on rolling boat decks.'),
        ],
    },
    '/species/cobia/': {
        'eyebrow': 'Pro tackle setup: cobia',
        'title': 'Pro Tackle Setup for Sight-Fishing & Reef Cobia',
        'intro': 'Cruising coastal cobia demand polarized sight optics, heavy saltwater drag, 40–50 lb braided line, and thick fluorocarbon leaders.',
        'items': [
            ('Penn Battle III 5000–6000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 5000', 'High-capacity reel and carbon drag engineered for powerful cobia runs near buoys and wrecks.'),
            ('PowerPro Spectra Braided Line (40–50 lb)', 'PowerPro Spectra braided fishing line 40 lb', 'Long accurate casts ahead of cruising cobia with zero-stretch lifting power.'),
            ('Seaguar Blue Label Fluorocarbon Leader (40–60 lb)', 'Seaguar Blue Label fluorocarbon leader 50 lb', 'Stands up to rough cobia jaws, channel markers, and reef structure.'),
            ('Costa Polarized Copper/Green-Mirror Sunglasses', 'Costa Del Mar polarized fishing sunglasses green mirror', 'Essential for spotting brown cobia silhouettes along weed lines, rays, and tide rips.'),
        ],
    },
    '/species/arctic-char/': {
        'eyebrow': 'Pro tackle setup: Arctic char',
        'title': 'Pro Tackle Setup for Coldwater Arctic Char',
        'intro': 'Remote northern rivers and frigid lakes reward dependable medium spinning gear, clear fluorocarbon leaders, and warm polarized optics.',
        'items': [
            ('Ugly Stik GX2 Medium Spinning Rod & Reel Combo', 'Ugly Stik GX2 medium spinning rod reel combo', 'Dependable travel-tough rod for heavy spoons, spinners, and cold glacial river current.'),
            ('PowerPro Spectra Braided Line (15–20 lb)', 'PowerPro Spectra braided fishing line 15 lb', 'Casts heavy metal spoons into arctic wind while transmitting crisp strikes.'),
            ('Seaguar Blue Label Fluorocarbon Leader (10–12 lb)', 'Seaguar Blue Label fluorocarbon leader 12 lb', 'Low-visibility leader for gin-clear tundra rivers and rocky lake shorelines.'),
            ('Costa Polarized Amber/Copper Fishing Sunglasses', 'Costa Del Mar polarized fishing sunglasses amber', 'Cuts low-angle northern glare to read gravel seams and holding char.'),
        ],
    },
    '/species/white-stumpnose/': {
        'eyebrow': 'Pro tackle setup: white stumpnose',
        'title': 'Pro Tackle Setup for Surf & Estuary White Stumpnose',
        'intro': 'Surf troughs and coastal lagoons call for corrosion-resistant spinning reels, sensitive braid, and abrasion-proof fluorocarbon leaders.',
        'items': [
            ('Penn Battle III 3000–4000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 4000', 'Sealed saltwater drag and full metal body built for sand, surf spray, and estuary tides.'),
            ('PowerPro Spectra Braided Line (15–20 lb)', 'PowerPro Spectra braided fishing line 20 lb', 'Thin mainline for long surf casts over sandbanks and fast bite detection on light baits.'),
            ('Seaguar Blue Label Fluorocarbon Leader (15–20 lb)', 'Seaguar Blue Label fluorocarbon leader 20 lb', 'Resists reef edges, mussel beds, and crushing stumpnose jaws.'),
            ('Stainless Braid-Cutting Fishing Line Nippers', 'stainless fishing line nippers braid cutter lanyard', 'Trims leader knots cleanly when re-rigging prawn or mussel baits in the surf.'),
        ],
    },
    '/tools/fishing-sinker-weight-chart/': {
        'eyebrow': 'LEAD-FREE WEIGHTS & TERMINAL GEAR',
        'title': 'Lead-free sinkers, split shot, and rigging tools',
        'intro': 'Stock non-lead tungsten, tin, and bismuth weights so your tackle box stays compliant in non-lead states and parks.',
        'items': [
            ('Lead-Free Tin / Bismuth Split-Shot Assortment', 'non lead tin split shot fishing sinkers assortment', 'Safe alternative to lead split shot for trout, panfish, and non-lead state waters.'),
            ('Tungsten Bullet Weights Assortment', 'tungsten bullet weights bass fishing kit 1/8 1/4 3/8 oz', 'Compact high-density profile transmits sharp bottom feel on weedless bass rigs.'),
            ('Non-Lead Egg & Bank Sinker Kit', 'non lead steel egg bank sinkers fishing kit', 'Keeps bottom rigs anchored in river currents and around rocks without lead.'),
            ('Lead-Free Surf Pyramid Sinkers (2–4 oz)', 'lead free pyramid sinkers surf fishing 2 oz 3 oz 4 oz', 'Digs cleanly into sandy surf beaches when casting into moving coastal tides.'),
            ('Split-Shot Pliers & Line Cutters', 'fishing pliers split shot crimper stainless', 'Crimps and removes split shot cleanly without damaging monofilament or using teeth.'),
        ],
    },
    '/tools/fly-line-weight-chart/': {
        'eyebrow': 'FLY LINES, LEADERS & TIPPETS',
        'title': 'Core fly line, leader, and tippet essentials',
        'intro': 'Pair your fly rod weight with a matching Weight-Forward floating line, braided backing, and fresh tapered leaders.',
        'items': [
            ('Weight-Forward Floating Fly Line (WF5F)', 'weight forward floating fly line wf5f trout', 'Standard 140-grain all-around floating line for 5-weight trout rivers and lakes.'),
            ('20-lb Dacron Fly Reel Backing Spool', '20 lb dacron fly fishing backing 100 yards', 'Fills reel arbor diameter and adds reserve length for long river or flats runs.'),
            ('9-Foot Tapered Fly Leaders (4X & 5X)', '9 foot tapered fly fishing leaders 4x 5x pack', 'Transfers casting energy cleanly from the fly line down to dry flies and nymphs.'),
            ('Fluorocarbon & Nylon Tippet Spools (4X–6X)', 'fly fishing tippet spool pack 4x 5x 6x', 'Extends leader life and keeps terminal presentations thin in clear tailwaters.'),
            ('Fly Line Cleaner & Nipper Zinger', 'fly line cleaner pad nippers zinger tool', 'Keeps floating fly lines shooting smoothly through guides and trims tippet tags fast.'),
        ],
    },
    '/species/mahi-mahi/': {
        'eyebrow': 'OFFSHORE MAHI-MAHI GEAR',
        'title': 'Tackle and boat essentials for mahi-mahi',
        'intro': 'Weedline mahi-mahi reward casting-ready spinning gear, bright rigging skirts, and open-ocean sun protection.',
        'items': [
            ('Saltwater Offshore Spinning Reel (5000–6000)', 'saltwater spinning reel 5000 6000 offshore', 'Pitches jigs and cut bait quickly when schoolie mahi appear alongside the boat.'),
            ('Offshore Trolling Skirts & Bucktail Jigs', 'mahi mahi trolling lures skirts bucktail jigs', 'Proven offshore spreads and pitch baits along Gulf Stream weedlines and floating debris.'),
            ('Fluorocarbon Leader Spool (30–50 lb)', '40 lb fluorocarbon saltwater fishing leader', 'Handles mahi jumps and boatside abrasion without spooking clear-water schools.'),
            ('Polarized Blue-Mirror Offshore Sunglasses', 'polarized blue mirror offshore fishing sunglasses', 'Helps spot floating sargassum weedlines, diving birds, and lit-up mahi below the surface.'),
        ],
    },
    '/species/barramundi/': {
        'eyebrow': 'BARRAMUNDI TACKLE ESSENTIALS',
        'title': 'Core tackle for estuary and impoundment barramundi',
        'intro': 'Snag-filled estuaries and heavy headshakes call for abrasion-resistant braid, strong leaders, and upgraded treble hooks.',
        'items': [
            ('30-lb Braided Fishing Line Spool', '30 lb braided fishing line saltwater 300 yards', 'Thin, low-stretch mainline to pull barramundi away from mangroves and sunken timber.'),
            ('40–60 lb Fluorocarbon / Mono Abrasion Leader', '50 lb fluorocarbon saltwater leader line', 'Protects against barramundi raspy gill plates and sharp mangrove barnacles.'),
            ('Shallow-Diving Minnow & Soft-Plastic Swimbaits', 'saltwater paddle tail swimbait barramundi minnow lure', 'Works cleanly across tidal flats, rock bars, and submerged timber edges.'),
            ('Heavy-Duty Saltwater Pliers & Dehooker', 'saltwater aluminum fishing pliers split ring', 'Safely unhooks thrashing barramundi and swaps heavy split rings or hooks.'),
        ],
    },
    '/species/northern-pike/': {
        'eyebrow': 'NORTHERN PIKE GEAR',
        'title': 'Bite-proof tackle and unhooking tools for northern pike',
        'intro': 'Razor-sharp pike teeth demand steel or heavy fluorocarbon leaders plus long-reach unhooking tools.',
        'items': [
            ('12-Inch Steel or Heavy Fluorocarbon Pike Leaders', '12 inch steel wire fishing leaders pike swivels', 'Prevents bite-offs on sharp pike teeth, as recommended by Minnesota DNR.'),
            ('15–30 lb Braided Mainline Spool', '20 lb braided fishing line 300 yards', 'Cuts through cabbage weeds and powers clean hooksets on big spoons and crankbaits.'),
            ('Weedless Spoons & Inline Bucktail Spinners', 'northern pike fishing spoons inline spinners kit', 'Classic search baits for shallow spring bays, weed edges, and rocky points.'),
            ('Long-Nose Pike Jaw Spreader & Hook Pliers', 'long nose 11 inch fishing pliers pike unhooking', 'Keeps fingers well clear of pike teeth and gill rakers during quick catch-and-release.'),
        ],
    },
    '/species/giant-trevally/': {
        'eyebrow': 'GIANT TREVALLY (GT) GEAR',
        'title': 'Heavy-duty popping and reef gear for giant trevally',
        'intro': 'Reef-edge GTs test every connection—invest in heavy braid, split-ring pliers, and abrasion-resistant shock leaders.',
        'items': [
            ('80–100 lb Braided Saltwater Mainline', '80 lb braided saltwater fishing line 300 yards', 'Provides high drag stopping power before reef-running GTs cut off on coral heads.'),
            ('Heavy Saltwater Topwater Poppers & Stickbaits', 'heavy saltwater topwater popping lures gt', 'Built with through-wire frames to withstand explosive reef-crest strikes.'),
            ('Heavy-Duty Split-Ring & Crimping Pliers', 'heavy duty saltwater split ring pliers stainless', 'Rigs heavy terminal swivels, assist hooks, and upgraded single barbless reef hooks.'),
            ('Casting Finger Guard & Offshore Sun Gloves', 'saltwater popping casting finger guard fishing gloves', 'Protects index fingers during repeated full-power casts with heavy braided line.'),
        ],
    },
    '/species/copper-shark/': {
        'eyebrow': 'SURF & COASTAL SHARK GEAR',
        'title': 'Circle hooks, leaders, and release tools for coastal sharks',
        'intro': 'Non-offset inline circle hooks and long-handle release tools protect both angler and shark during shore or boat releases.',
        'items': [
            ('Non-Offset Inline Circle Hooks (8/0–10/0)', 'non offset inline circle hooks 8/0 10/0 saltwater', 'Promotes clean corner-of-mouth hooksets and meets common marine circle-hook rules.'),
            ('Heavy Monofilament & Wire Bite Leader Kit', 'heavy saltwater wire leader shark rig crimps', 'Resists rough shark skin and teeth during long coastal runs.'),
            ('Long-Handle Saltwater Dehooker & Bolt Cutters', 'long handle saltwater fish dehooker release tool', 'Allows safe, fast hook removal or cutting at the water line without lifting large sharks.'),
            ('Saltwater Sand Spike Rod Holder', 'heavy duty surf fishing sand spike rod holder', 'Secures long surf rods upright above breaking waves while keeping reels sand-free.'),
        ],
    },
    '/species/gummy-shark/': {
        'eyebrow': 'GUMMY SHARK RIGGING GEAR',
        'title': 'Bottom-rigging and measuring gear for gummy shark',
        'intro': 'Paternoster and running-sinker rigs with clean circle hooks and a waterproof ruler make measuring partial length fast.',
        'items': [
            ('Inline Circle Hooks (5/0–7/0 Saltwater)', 'inline circle hooks 6/0 7/0 saltwater fishing', 'Cleanly hooks bottom-feeding gummy sharks on fresh fish fillets or squid strips.'),
            ('Heavy Monofilament Trace Leader (40–60 lb)', '50 lb monofilament fishing leader saltwater', 'Stands up to gummy shark crushing plates and abrasive sandy-channel bottoms.'),
            ('Bottom Sinkers & Heavy Swivels Kit', 'saltwater bottom fishing sinkers swivels beads kit', 'Holds bait anchored on tide-swept channels and bay drop-offs.'),
            ('Waterproof Fish Measuring Mat / Ruler', 'waterproof fish measuring mat ruler cm inches', 'Verifies legal partial-length measurements accurately before keeping any catch.'),
        ],
    },
    '/species/pacific-bluefin-tuna/': {
        'eyebrow': 'OFFSHORE BLUEFIN TUNA GEAR',
        'title': 'Heavy offshore leader, jigging, and sun essentials',
        'intro': 'Long-range and offshore tuna charters supply heavy rods on request—bring fresh fluorocarbon, crimps, and deck comfort gear.',
        'items': [
            ('Heavy Fluorocarbon Offshore Leader (60–130 lb)', '80 lb fluorocarbon offshore tuna leader line', 'Low-visibility abrasion resistance for finicky Pacific bluefin tuna bites.'),
            ('Heavy Offshore Vertical & Knife Jigs', 'offshore saltwater knife jigs bluefin tuna 200g', 'Reaches deep metered tuna schools quickly during dusk and night drift bites.'),
            ('Non-Slip Saltwater Deck Boots', 'waterproof non slip boat deck boots fishing', 'Keeps footing stable on wet offshore rails during long stand-up fights.'),
            ('Polarized Offshore Sunglasses & Dry Bag', 'polarized blue mirror fishing sunglasses dry bag', 'Cuts open-ocean glare and keeps spare layers dry in the cockpit.'),
        ],
    },
    '/species/wels-catfish/': {
        'eyebrow': 'HEAVY CATFISH GEAR',
        'title': 'Heavy rods, line, and landing gear for wels catfish',
        'intro': 'Large river and lake catfish demand thick abrasion-resistant mainline, strong swivels, and unhooking mats for safe release.',
        'items': [
            ('Heavy Braided Mainline (50–80 lb)', '65 lb braided fishing line 300 yards', 'Built for heavy river snags and powerful bottom-hugging catfish runs.'),
            ('Heavy-Duty Catfish Swivel, Bead & Sinker-Slide Kit', 'heavy duty catfish swivels beads sinker slides', 'Keeps bottom rigs tangle-free and reliable under high drag pressure.'),
            ('Padded Fish Unhooking Mat & Landing Gloves', 'padded fish unhooking mat catfish landing gloves', 'Protects large catch-and-release catfish on rocky banks and shields hands from abrasive pads.'),
            ('Waterproof Rechargeable Night Headlamp', 'waterproof rechargeable fishing headlamp red light', 'Essential for dusk and overnight bank sessions when catfish feed actively.'),
        ],
    },
    '/species/bluefin-trevally/': {
        'eyebrow': 'REEF & FLATS TREVALLY GEAR',
        'title': 'Light-to-medium reef tackle for bluefin trevally',
        'intro': 'Reef-crest and flats bluefin trevally strike fast-moving surface lures and baitfish flies—bring abrasion-resistant leader and sturdy hooks.',
        'items': [
            ('Medium-Heavy Saltwater Spinning Reel (4000–5000)', 'saltwater spinning reel 4000 5000 sealed drag', 'Provides smooth drag startup when reef-edge trevally bolt toward coral heads.'),
            ('30–50 lb Braided Mainline & Fluorocarbon Leader', '40 lb braided saltwater line 40 lb fluorocarbon leader', 'Casts topwater lures long distances while resisting sharp coral abrasion.'),
            ('Saltwater Topwater Stickbaits & Poppers', 'saltwater topwater stickbait popper reef fishing lures', 'Matches fast-moving reef baitfish on clear flats and drop-offs.'),
            ('Polarized Saltwater Reef Sunglasses', 'polarized copper green saltwater fishing sunglasses', 'Cuts surface glare on shallow coral flats so cruising trevally stand out.'),
        ],
    },
    '/species/nile-perch/': {
        'eyebrow': 'BIG-WATER NILE PERCH GEAR',
        'title': 'Heavy trolling and casting gear for Nile perch',
        'intro': 'Deep African lake trolling and rocky river structure demand high-drag reels, heavy braid, and upgraded hooks.',
        'items': [
            ('50–80 lb Braided Mainline Spool', '65 lb braided fishing line 300 yards', 'Low stretch keeps deep-diving plugs tracking cleanly and stops fish near rocks.'),
            ('Deep-Diving Trolling Minnow Lures', 'deep diving trolling fishing lures large minnow', 'Reaches drop-offs and reef edges where large Nile perch ambush baitfish.'),
            ('Heavy-Duty Split-Ring Pliers & Fish Lip Grip', 'heavy duty saltwater fishing pliers split ring', 'Helps swap to stronger treble or single hooks and manage heavy fish safely.'),
            ('60–80 lb Fluorocarbon / Mono Leader Spool', '80 lb fluorocarbon fishing leader line', 'Protects against rough gill covers and rocky structure during long fights.'),
        ],
    },
    '/species/rainbow-bass/': {
        'eyebrow': 'GUAPOTE & RAINBOW BASS GEAR',
        'title': 'Tackle for Central American rainbow bass (guapote)',
        'intro': 'Timber-lined reservoirs and jungle rivers reward medium-heavy baitcasting or spinning setups with strong braid and abrasion leader.',
        'items': [
            ('Medium-Heavy Travel Baitcasting or Spinning Rod', 'medium heavy travel fishing rod 4 piece', 'Packs cleanly for flights to Costa Rica or Nicaragua with backbone for timber cover.'),
            ('30–40 lb Braided Line & 30 lb Fluorocarbon Leader', '30 lb braided fishing line fluorocarbon leader', 'Pulls hard-striking guapote out of submerged trees and resists sharp teeth.'),
            ('Topwater Prop Baits & Shallow Diving Crankbaits', 'topwater prop bait diving crankbait bass fishing lures', 'Triggers aggressive strikes along flooded timber, rocky points, and river eddies.'),
            ('Long-Nose Pliers & Barbless Hook Crimper', 'long nose fishing pliers hook remover', 'Keeps fingers clear of sharp guapote teeth during fast catch-and-release.'),
        ],
    },
    '/species/cisco/': {
        'eyebrow': 'COLDWATER CISCO & ICE GEAR',
        'title': 'Light-line vertical jigging gear for cisco (lake herring)',
        'intro': 'Suspended cisco schools respond to small flashy spoons, light fluorocarbon, and sensitive ice or open-water rods.',
        'items': [
            ('Ultralight to Light Ice / Vertical Jigging Rod', 'light action ice fishing rod sensitive tip', 'Detects light bites from suspended cisco in deep clear lakes.'),
            ('Small Tungsten Jigs & Flutter Spoons', 'small tungsten ice fishing jigs flutter spoons', 'Drops quickly to suspended schools and flashes cleanly in deep cold water.'),
            ('4–6 lb Fluorocarbon Ice / Coldwater Line', '4 lb fluorocarbon ice fishing line spool', 'Low visibility and low memory in freezing air temperatures.'),
            ('Inline Panfish / Coldwater Spinning Reel', 'ultralight inline ice fishing spinning reel', 'Reduces line twist when dropping tiny spoons vertically.'),
        ],
    },
    '/species/skipjack-tuna/': {
        'eyebrow': 'OFFSHORE SKIPJACK TUNA GEAR',
        'title': 'Light offshore casting and trolling gear for skipjack tuna',
        'intro': 'Fast-moving surface schools call for compact metal jigs, feathered trolling lures, and medium-heavy saltwater spinning combos.',
        'items': [
            ('Metal Casting Jigs (1–2 oz)', 'saltwater metal casting jigs tuna bonito 1 oz 2 oz', 'Casts long distances into surface busting schools and mimics small baitfish.'),
            ('Small Offshore Trolling Feathers & Cedar Plugs', 'small tuna trolling feather lures rigged', 'Tracks cleanly at 6–8 knots behind a boat when locating schools.'),
            ('30 lb Braided Mainline & 30–40 lb Fluorocarbon Leader', '30 lb braided fishing line 30 lb fluorocarbon leader', 'Gives long casting distance with abrasion resistance against fast runs.'),
            ('Corrosion-Resistant Saltwater Pliers & Split-Ring Tool', 'saltwater aluminum fishing pliers braid cutter', 'Swaps trebles for single inline hooks and unhooks lively tuna quickly.'),
        ],
    },
    '/species/haddock/': {
        'eyebrow': 'NORTH ATLANTIC HADDOCK GEAR',
        'title': 'Bottom-fishing tackle for haddock on deep ledges',
        'intro': 'Haddock have soft mouths and feed on the bottom, making sensitive braid, high-low rigs, and inline circle hooks ideal.',
        'items': [
            ('High-Low Bottom Fishing Rigs with Circle Hooks', 'saltwater hi lo bottom fishing rigs circle hooks', 'Keeps clam or squid baits just off rocky ledges and promotes corner-of-mouth hooksets.'),
            ('6–12 oz Bank & Torpedo Sinkers', '8 oz 10 oz saltwater bank fishing sinkers', 'Holds bottom cleanly in deep Gulf of Maine and North Atlantic currents.'),
            ('40–50 lb Braided Mainline Spool', '50 lb braided fishing line 300 yards saltwater', 'Thin diameter cuts current drag so you can feel subtle haddock taps at depth.'),
            ('Saltwater Fillet Knife with Sheath', '7 inch saltwater fish fillet knife sheath', 'Cleanly fillets firm white groundfish back at the dock.'),
        ],
    },
    '/species/pacific-chub-mackerel/': {
        'eyebrow': 'PIER & COASTAL MACKEREL GEAR',
        'title': 'Pier and boat tackle for Pacific chub mackerel',
        'intro': 'Schooling mackerel hit sabiki rigs, small spoons, and strip baits on light to medium coastal spinning setups.',
        'items': [
            ('Sabiki Baitfish Rigs (Size 6–10)', 'sabiki fishing rigs size 6 size 8 saltwater', 'Catches schooling mackerel cleanly from piers, jetties, and coastal boats.'),
            ('1/2 to 1 oz Chrome Casting Spoons', '1 oz chrome fishing casting spoons saltwater', 'Covers water quickly when mackerel chase anchovies near the surface.'),
            ('10–15 lb Monofilament or Fluorocarbon Line', '12 lb monofilament fishing line spool saltwater', 'Handles lively coastal schools and pier drops without breaking off.'),
            ('Insulated Fish Cooler Bag', 'insulated fishing kill cooler bag waterproof', 'Chills mackerel on ice immediately to preserve firm meat for table or bait.'),
        ],
    },
    '/species/spotted-gar/': {
        'eyebrow': 'GAR & TOOTHY FRESHWATER GEAR',
        'title': 'Tackle and handling tools for spotted gar',
        'intro': 'Long bony jaws and needle-sharp teeth make nylon rope lures, wire leaders, and long-reach pliers essential.',
        'items': [
            ('Nylon Rope Gar Lures (Hookless)', 'nylon rope fishing lures gar toothy fish', 'Entangles cleanly in fine gar teeth without deep-hooking the bony bill.'),
            ('Braided Steel Wire Leaders (20–30 lb)', 'steel wire fishing leaders 20 lb 30 lb', 'Prevents bite-offs when using live minnows or small crankbaits.'),
            ('11-Inch Long-Reach Needle-Nose Fishing Pliers', '11 inch long reach fishing pliers stainless', 'Keeps fingers well away from sharp teeth during unhooking.'),
            ('Cut-Resistant Fishing Handling Gloves', 'puncture cut resistant fishing handling gloves', 'Protects hands from armored ganoid scales and sharp gill covers.'),
        ],
    },
    '/species/mangrove-red-snapper/': {
        'eyebrow': 'ESTUARY & REEF SNAPPER GEAR',
        'title': 'Structure-fishing gear for mangrove red snapper (mangrove jack)',
        'intro': 'Mangrove snapper dart straight into roots and snags on the strike, rewarding locked-down drags, braid, and tough fluorocarbon leader.',
        'items': [
            ('20–30 lb Braided Mainline Spool', '20 lb braided fishing line 300 yards saltwater', 'Zero stretch helps turn hard-charging snapper before they reach mangrove roots.'),
            ('30–40 lb Fluorocarbon Abrasion Leader', '30 lb fluorocarbon fishing leader line saltwater', 'Resists oyster-encrusted roots, bridge pilings, and rocky reef ledges.'),
            ('Shallow-Diving Minnows & Paddle-Tail Swimbaits', 'saltwater shallow diving minnow lures paddle tail jigs', 'Works tightly along mangrove edges, creek bends, and submerged timber.'),
            ('Inline Circle Hooks (2/0–4/0)', 'inline circle hooks 2/0 3/0 4/0 saltwater', 'Pairs with live baitfish or prawn chunks while minimizing deep hooksets.'),
        ],
    },
    '/species/little-tunny/': {
        'eyebrow': 'FALSE ALBACORE & LITTLE TUNNY GEAR',
        'title': 'High-speed spinning and fly gear for little tunny (false albacore)',
        'intro': 'Blistering surface runs demand long-casting epoxy jigs, high-gear-ratio spinning reels, and clear fluorocarbon leaders.',
        'items': [
            ('Epoxy Resin & Metal Casting Jigs (3/4–1.5 oz)', 'epoxy resin fishing jigs false albacore 1 oz', 'Matches tiny glass minnows and bay anchovies while casting far into the wind.'),
            ('15–20 lb Fluorocarbon Leader Spool', '20 lb fluorocarbon fishing leader line', 'Stays low-visibility in clear coastal rips while handling high-speed runs.'),
            ('20 lb 8-Strand Braided Mainline', '20 lb 8 strand braided fishing line 300 yards', 'Casts smoothly from 4000-size spinning reels into fast-moving blitzes.'),
            ('Single Inline Replacement Hooks', 'inline single replacement hooks saltwater lures', 'Makes catch-and-release faster and safer on thrashing little tunny.'),
        ],
    },
    '/species/pumpkinseed/': {
        'eyebrow': 'ULTRALIGHT PANFISH GEAR',
        'title': 'Ultralight tackle for pumpkinseed sunfish',
        'intro': 'Small mouths and shallow weedy bays make ultralight rods, micro jigs, and tiny barbless hooks the cleanest setup.',
        'items': [
            ('Ultralight Spinning Rod (5 to 6 ft)', 'ultralight spinning fishing rod 5 ft 6 in', 'Loads easily on 1/32 oz panfish jigs and micro floats.'),
            ('1/64 to 1/32 oz Panfish Micro Jigs & Small Floats', 'panfish micro jigs 1/32 oz bobber float kit', 'Matches the small mouth of pumpkinseed along weed edges and docks.'),
            ('4 lb Monofilament or Fluorocarbon Line', '4 lb monofilament fishing line spool', 'Keeps tiny presentations natural in clear shallow ponds and lakes.'),
            ('Small Hemostat Forceps (5.5 in)', 'fishing hemostat forceps 5.5 inch stainless', 'Removes tiny panfish hooks cleanly without harming small fish.'),
        ],
    },
    '/species/swordfish/': {
        'eyebrow': 'DEEP-DROP SWORDFISH GEAR',
        'title': 'Offshore daytime and nighttime swordfish tackle',
        'intro': 'Deep-drop pelagic fishing requires high-capacity braid, wind-on leaders, breakaway weights, and deep-water light sticks.',
        'items': [
            ('65–80 lb Braided Mainline (1,000+ yd)', '80 lb braided fishing line 1000 yards offshore', 'Cuts deep offshore current drag so baits reach the bottom cleanly.'),
            ('Waterproof Deep-Drop LED Fishing Lights', 'deep drop led fishing lights waterproof swordfish', 'Attracts squid and swordfish in dark deep-water zones.'),
            ('Heavy-Duty Offshore Inline Circle & J-Hooks (8/0–11/0)', '10/0 offshore saltwater fishing hooks heavy duty', 'Matches rigged squid or belly strip baits for daytime and night sets.'),
            ('Heavy Crimping Pliers & Chafe-Gear Kit', 'heavy duty fishing crimping tool sleeves kit', 'Builds clean, consistent 150–300 lb wind-on leader connections.'),
        ],
    },
    '/species/greater-amberjack/': {
        'eyebrow': 'REEF & WRECK AMBERJACK GEAR',
        'title': 'Heavy vertical jigging and live-bait gear for greater amberjack',
        'intro': 'Deep wrecks and reef ledges call for stout jigging rods, heavy braided line, non-offset circle hooks, and descending devices.',
        'items': [
            ('Speed & Butterfly Vertical Jigs (150–300 g)', 'saltwater vertical speed fishing jigs 200g', 'Reaches deep wrecks fast and triggers aggressive strikes on a brisk retrieve.'),
            ('60–80 lb Fluorocarbon Leader Spool', '80 lb fluorocarbon fishing leader saltwater', 'Absorbs abrasion from rough reef ledges and heavy amberjack runs.'),
            ('Non-Offset Inline Circle Hooks (7/0–9/0)', '8/0 inline non offset circle hooks saltwater', 'Meets Gulf and Atlantic reef-fish circle-hook rules for live bait.'),
            ('Weighted Fish Descending Device', 'fish descending device barotrauma release tool', 'Returns undersized or out-of-season reef fish safely to depth.'),
        ],
    },
    '/species/atlantic-white-marlin/': {
        'eyebrow': 'OFFSHORE BILLFISH & WHITE MARLIN GEAR',
        'title': 'Circle-hook billfish tackle for Atlantic white marlin',
        'intro': 'U.S. Atlantic HMS tournament and natural-bait billfish rules rely on non-offset circle hooks, light trolling leaders, and safe release tools.',
        'items': [
            ('Non-Offset Inline Circle Hooks (6/0–8/0)', '7/0 non offset inline circle hooks saltwater', 'Promotes clean jaw hooksets when trolling natural ballyhoo or strip baits.'),
            ('60–80 lb Fluorocarbon Trolling Leader', '60 lb fluorocarbon leader saltwater trolling', 'Stays supple for natural ballyhoo swimming action around offshore canyons.'),
            ('Billfish Dehooker & Leader Gloves', 'saltwater billfish dehooker leader gloves', 'Lets crews wire and release active white marlin quickly at boatside.'),
            ('Waxed Rigging Floss & Bait Rigging Needles', 'waxed bait rigging floss needles offshore', 'Secures circle hooks cleanly ahead of ballyhoo baits for tournament trolling.'),
        ],
    },
    '/fishing-licenses/free-fishing-days/': {
        'eyebrow': 'BEGINNER & FAMILY OUTING GEAR',
        'title': 'Simple starter gear for US Free Fishing Days',
        'intro': 'Free Fishing Days are built for first-time outings and family trips—pack an easy spinning combo, barbless-friendly tackle, and sun protection.',
        'items': [
            ('6 ft 6 in Medium Spinning Rod & Reel Combo', '6 ft 6 in medium spinning rod reel combo', 'Ready-to-fish all-around setup for bank, pier, and park-pond outings.'),
            ('Freshwater Starter Tackle Box Kit (Hooks, Bobbers & Split Shot)', 'beginner freshwater fishing tackle box kit bobbers hooks', 'Covers bluegill, trout, catfish, and bass without overcomplicating your rig.'),
            ('Rubber-Mesh Landing Net & Hook Remover Pliers', 'rubber mesh landing net fishing pliers kit', 'Helps new anglers unhook and release fish cleanly and safely.'),
            ('Polarized Sunglasses & Collapsible Folding Stool', 'polarized fishing sunglasses folding camp stool', 'Keeps long shoreline sessions comfortable for kids and guests.'),
        ],
    },
    '/tools/fishing-drag-calculator/': {
        'eyebrow': 'DRAG TESTING & REEL CARE GEAR',
        'title': 'Scales and reel care tools for setting accurate drag',
        'intro': 'Measuring drag through your rod guides with a reliable scale prevents surprise break-offs on big runs.',
        'items': [
            ('Digital Hanging Fishing Scale (50 lb)', 'digital hanging fishing scale 50 lb backlit', 'Reads exact strike drag pull in pounds, ounces, or kilograms through the rod guides.'),
            ('Analog Spring Drag Pull Scale (15–30 lb)', 'spring pull fishing drag scale tubular 30 lb', 'Battery-free inline pull gauge ideal for checking light and medium spinning drags on the boat.'),
            ('Fishing Reel Oil & Carbon Drag Washer Grease Kit', 'fishing reel oil grease drag washer maintenance kit', 'Keeps drag startup smooth and prevents sticky washers after saltwater or heavy use.'),
            ('Fluorocarbon Leader Spool (10–20 lb)', '12 lb fluorocarbon fishing leader line spool', 'Match your weakest link cleanly before dialing in 25%–33% strike drag.'),
        ],
    },
    '/tools/fishing-line-diameter-chart/': {
        'eyebrow': 'LINE & LEADER ESSENTIALS',
        'title': 'Braided, fluorocarbon, and monofilament lines to match the chart',
        'intro': 'Pair your diameter conversion with fresh mainline, abrasion-resistant leader, and clean braid cutters.',
        'items': [
            ('8-Strand Braided Mainline Spool (15–30 lb)', '8 strand braided fishing line 20 lb 300 yards', 'Thin diameter boosts casting distance and spool capacity vs equivalent-test mono.'),
            ('100% Fluorocarbon Leader Spool (8–20 lb)', '100 percent fluorocarbon fishing leader line spool', 'Matches your mainline strength while adding underwater stealth and rock resistance.'),
            ('Clear Monofilament Mainline / Backing Spool (6–12 lb)', 'clear monofilament fishing line spool 8 lb 10 lb', 'Forgiving stretch for treble-hook lures and reliable non-slip arbor backing under braid.'),
            ('Serrated Braid Scissors', 'serrated fishing braid scissors stainless', 'Cuts slick braided fibers cleanly without fraying before tying leader knots.'),
        ],
    },
    '/tools/fish-water-temperature-chart/': {
        'eyebrow': 'WATER TEMPERATURE & THERMOMETER GEAR',
        'title': 'Stream thermometers and catch-and-release tools',
        'intro': 'Measuring exact surface or wading water temperature tells you when fish move shallow to spawn—and when coldwater trout need a break.',
        'items': [
            ('Pocket Fishing Stream Thermometer with Lanyard', 'fishing stream water thermometer metal lanyard', 'Clips to a vest or pack to check exact river and lake temperatures before casting.'),
            ('Digital Instant-Read Waterproof Water Thermometer', 'waterproof digital water thermometer fishing', 'Gives fast Fahrenheit and Celsius readings from shore, kayak, or boat.'),
            ('Rubber-Mesh Catch-and-Release Trout & Bass Net', 'rubber mesh catch and release fishing net', 'Reduces handling stress and protects slime coats in warmer water.'),
            ('Barbless Hook Crimper & Hemostat Forceps', 'fishing hemostat forceps barbless hook crimper', 'Speeds up quick in-water releases when water temperatures climb near stress limits.'),
        ],
    },
    # Cycle 6 (2026-12-09): 15 remaining active /trip-types/ (100% coverage) + 9 species + 3 new tools
    '/trip-types/andros-bonefishing/': {"eyebrow": "RECOMMENDED GEAR", "title": "Flats tackle for Andros bonefishing", "intro": "Core saltwater fly and sight-fishing gear built for clear Bahamian sand and marl flats.", "items": [{"name": "8-Weight Saltwater Fly Rod & Reel Combo", "query": "8 weight saltwater fly rod reel combo bonefish", "why": "Handles steady flats wind and quick pickups for tailing bonefish."}, {"name": "Weight-Forward Tropical Floating Fly Line (WF8F)", "query": "tropical saltwater floating fly line wf8f bonefish", "why": "Stiff tropical core resists tangles on warm skiff decks."}, {"name": "Polarized Copper-Lens Fishing Sunglasses", "query": "polarized copper amber fishing sunglasses flats", "why": "High-contrast tint cuts glare to spot pale bonefish over white sand."}, {"name": "Saltwater Flats Wading Boots", "query": "saltwater flats wading boots zippered bonefish", "why": "Protects feet from coral rubble and stingrays on wadeable flats."}]},
    '/trip-types/costa-rica-fad-marlin/': {"eyebrow": "RECOMMENDED GEAR", "title": "Offshore kit for multi-day FAD marlin trips", "intro": "Personal offshore essentials for overnight bluewater runs beyond coastal seamounts.", "items": [{"name": "Offshore Fighting Belt & Gimbal Pad", "query": "offshore fishing fighting belt gimbal pad", "why": "Supports heavy stand-up rod pressure during long blue marlin fights."}, {"name": "Polarized Blue-Mirror Offshore Sunglasses", "query": "polarized blue mirror offshore fishing sunglasses", "why": "Cuts open-ocean sun glare while watching teaser spreads."}, {"name": "UPF 50+ Hooded Offshore Sun Shirt", "query": "upf 50 hooded offshore fishing shirt", "why": "All-day UV protection on exposed cockpit decks."}, {"name": "Waterproof Roll-Top Boat Dry Bag (30L)", "query": "waterproof roll top boat dry bag 30l", "why": "Keeps dry clothes and electronics protected from ocean spray."}]},
    '/trip-types/detroit-river-walleye-jigging/': {"eyebrow": "RECOMMENDED GEAR", "title": "Vertical jigging tackle for Detroit River walleye", "intro": "Heavy-current jigging rods, braid, and jigs matched to spring Detroit River drifts.", "items": [{"name": "Medium-Light Fast-Action Spinning Rod (6'6\")", "query": "6 ft 6 medium light fast action walleye jigging rod", "why": "Sensitive tip detects light walleye bites while vertical jigging in heavy current."}, {"name": "10–15 lb Hi-Vis Braided Fishing Line", "query": "10 lb hi vis braided fishing line walleye", "why": "Thin diameter slices fast river current so lighter jigs stay vertical."}, {"name": "3/8 oz to 3/4 oz Lead-Head Walleye Jigs", "query": "1/2 oz walleye jig heads assortment", "why": "Heavy jig heads hold bottom cleanly along Detroit River channel edges."}, {"name": "Waterproof Insulated Boat Gloves", "query": "waterproof cold weather fishing gloves", "why": "Keeps hands functional during cold April and May river drifts."}]},
    '/trip-types/el-salto-lobina/': {"eyebrow": "RECOMMENDED GEAR", "title": "Heavy bass tackle for Lake El Salto", "intro": "Heavy-cover rods, line, and sun gear built for Mexican reservoir trophy largemouth bass.", "items": [{"name": "Heavy-Power Baitcasting Rod (7'–7'4\")", "query": "7 ft heavy power baitcasting rod largemouth bass", "why": "Pulls big reservoir bass out of submerged mesquite and timber."}, {"name": "17–20 lb Fluorocarbon Fishing Line", "query": "20 lb fluorocarbon fishing line bass", "why": "Abrasion-resistant leader and mainline for deep brush and rock."}, {"name": "Deep-Diving Crankbaits & Swimbaits", "query": "deep diving bass crankbait lures", "why": "Reaches offshore points and submerged creek channels."}, {"name": "UPF 50+ Sun Gaiter & Fishing Hat", "query": "upf 50 fishing sun gaiter hat", "why": "Blocks high-elevation Sinaloa sun across full reservoir days."}]},
    '/trip-types/grenada-slabs/': {"eyebrow": "RECOMMENDED GEAR", "title": "Crappie tackle for Grenada Lake", "intro": "Long jigging poles, light line, and slab jigs suited for Mississippi reservoir crappie.", "items": [{"name": "10–12 ft Crappie Jigging Rod", "query": "10 ft crappie jigging rod", "why": "Reaches brush and standing timber cleanly without spooking suspended crappie."}, {"name": "6–8 lb Hi-Vis Crappie Monofilament Line", "query": "6 lb hi vis crappie fishing line", "why": "Makes subtle vertical bite twitches easy to spot in stained water."}, {"name": "1/16 oz & 1/8 oz Crappie Jig Heads & Plastics", "query": "1/8 oz crappie jig heads soft plastic tubes", "why": "Core weights for timber pitching and slow vertical presentations."}, {"name": "Rigid Bump Board Fish Ruler", "query": "aluminum fishing bump board ruler 18 inch", "why": "Fast, accurate check against Grenada Lake’s 12-inch crappie minimum."}]},
    '/trip-types/kona-blue-marlin-grander/': {"eyebrow": "RECOMMENDED GEAR", "title": "Personal kit for Kona offshore marlin charters", "intro": "Comfort, sun, and heavy-tackle personal gear for deep Hawaiian leeward drops.", "items": [{"name": "Polarized Blue-Mirror Sunglasses", "query": "polarized blue mirror fishing sunglasses", "why": "Reduces glare on deep Pacific blue water right outside Honokohau Harbor."}, {"name": "UPF 50+ Long-Sleeve Fishing Shirt", "query": "upf 50 long sleeve fishing shirt", "why": "Breathable sun coverage for full-day offshore trolling."}, {"name": "Non-Marking Boat Deck Shoes", "query": "non marking boat deck fishing shoes", "why": "Secure wet-deck traction in the cockpit during hookups."}, {"name": "Offshore Fishing Gloves (Fingerless)", "query": "saltwater fishing gloves fingerless", "why": "Protects palms when gripping heavy stand-up or chair tackle."}]},
    '/trip-types/lake-erie-walleye-charter/': {"eyebrow": "RECOMMENDED GEAR", "title": "Personal gear for a Lake Erie walleye charter", "intro": "Weatherproof outerwear, cooler storage, and motion comfort for Great Lakes drift and troll trips.", "items": [{"name": "Waterproof Windproof Fishing Rain Jacket", "query": "waterproof windproof fishing rain jacket", "why": "Blocks spray and sudden Lake Erie squalls on open-water crossings."}, {"name": "Non-Slip Waterproof Deck Boots", "query": "waterproof deck boots fishing", "why": "Keeps feet dry and steady on wet charter cockpit floors."}, {"name": "Insulated Fish Fillet Cooler Bag", "query": "insulated fish cooler bag leakproof", "why": "Keeps cleaned walleye fillets cold for the drive home from Port Clinton."}, {"name": "Polarized Fishing Sunglasses", "query": "polarized fishing sunglasses", "why": "Cuts bright Great Lakes surface glare on long summer drifts."}]},
    '/trip-types/louisiana-bull-reds/': {"eyebrow": "RECOMMENDED GEAR", "title": "Marsh tackle for Louisiana bull redfish", "intro": "Medium-heavy inshore rods, braid, and lip grippers built for heavy delta red drum.", "items": [{"name": "7 ft Medium-Heavy Inshore Spinning Rod", "query": "7 ft medium heavy inshore spinning rod redfish", "why": "Provides backbone to turn 20–30+ lb bull reds around marsh grass and pilings."}, {"name": "30 lb Saltwater Braided Fishing Line", "query": "30 lb saltwater braided fishing line", "why": "Abrasion-resistant strength for oyster reefs and delta jetties."}, {"name": "Saltwater Fish Lip Gripper & Pliers Set", "query": "saltwater fishing pliers lip gripper", "why": "Safe hook removal and quick water-level release of oversized breeders."}, {"name": "Non-Offset Circle Hooks (5/0–7/0)", "query": "non offset circle hooks 6/0 saltwater", "why": "Corner-of-mouth hookups keep release survival high on bull redfish."}]},
    '/trip-types/new-jersey-tog-fishing/': {"eyebrow": "RECOMMENDED GEAR", "title": "Wreck tackle for New Jersey tautog (blackfish)", "intro": "Stiff conventional rods, abrasion-resistant leaders, and tog jigs for rocky structure.", "items": [{"name": "Heavy-Action Fast-Tip Tog Rod (6'6\"–7')", "query": "tautog blackfish jigging rod heavy fast", "why": "Sensitive tip feels crab taps while heavy butt lifts tog clear of wrecks."}, {"name": "40–50 lb Fluorocarbon Leader Spool", "query": "50 lb fluorocarbon leader saltwater", "why": "Resists sharp mussel shells and wreck edges around reef piles."}, {"name": "1–2 oz Tautog Crab Jigs & Sinker Rigs", "query": "tautog blackfish crab jigs", "why": "Presents green and white-legger crabs cleanly on rock piles."}, {"name": "Insulated Waterproof Fall Boat Gloves", "query": "waterproof neoprene fishing gloves", "why": "Warmth and grip for chilly November and December Jersey shore trips."}]},
    '/trip-types/rio-negro-tucunare-acu/': {"eyebrow": "RECOMMENDED GEAR", "title": "Heavy jungle tackle for Rio Negro peacock bass", "intro": "Stout casting gear, heavy braid, and tropical sun protection for Amazon lagoon trips.", "items": [{"name": "6'6\"–7' Heavy Baitcasting Rod", "query": "heavy baitcasting rod peacock bass", "why": "Drives hooks into hard-mouthed tucunaré açu and turns fish away from submerged timber."}, {"name": "50–65 lb Braided Fishing Line", "query": "65 lb braided fishing line", "why": "Zero-stretch power for violent topwater prop-bait strikes."}, {"name": "Heavy-Duty Split-Ring Pliers & Braid Cutters", "query": "saltwater split ring fishing pliers", "why": "Upgrades treble hooks and handles toothy Amazon bycatch safely."}, {"name": "Lightweight UPF 50+ Jungle Shirt & Insect Repellent", "query": "upf 50 fishing shirt breathable", "why": "Covers skin against equatorial sun and riverbank insects."}]},
    '/trip-types/san-diego-night-jig-bluefin/': {"eyebrow": "RECOMMENDED GEAR", "title": "Heavy night-jigging tackle for San Diego bluefin tuna", "intro": "Two-speed reels, glow knife jigs, and heavy fluorocarbon for Southern California night bites.", "items": [{"name": "250g–400g Glow Saltwater Knife Jigs", "query": "300g glow knife jig bluefin tuna", "why": "Reaches deep 200–400 ft nighttime tuna marks quickly in offshore drift."}, {"name": "100–130 lb Fluorocarbon Bite Leader", "query": "100 lb fluorocarbon fishing leader", "why": "Protects against tuna teeth and chafing during long heavy-drag fights."}, {"name": "Heavy-Duty Assist Hooks & Solid Rings", "query": "heavy duty jigging assist hooks tuna", "why": "Withstands high drag pressure without straightening on 100+ lb bluefin."}, {"name": "Waterproof Deck Boots & Foul-Weather Bibs", "query": "waterproof fishing deck boots", "why": "Keeps feet warm and dry during overnight offshore rail sessions."}]},
    '/trip-types/seward-halibut-salmon-combo/': {"eyebrow": "RECOMMENDED GEAR", "title": "Personal kit for Seward halibut and salmon combos", "intro": "Layered waterproof gear and insulated fish transport for Gulf of Alaska long-range boats.", "items": [{"name": "Waterproof Marine Rain Bibs & Jacket", "query": "waterproof fishing rain bibs jacket", "why": "Essential spray and rain protection on Resurrection Bay and Gulf crossings."}, {"name": "Insulated Waterproof Boat Boots", "query": "insulated waterproof fishing boots", "why": "Cold-water deck traction and warmth during all-day bottom fishing."}, {"name": "Merino Wool Midweight Base Layer Set", "query": "merino wool base layer fishing", "why": "Retains warmth under rain gear through shifting coastal Alaska temperatures."}, {"name": "Motion Sickness Relief Wristbands", "query": "motion sickness relief bands sea travel", "why": "Drug-free option for rolling Gulf of Alaska swells."}]},
    '/trip-types/sight-fishing/': {"eyebrow": "RECOMMENDED GEAR", "title": "Essential optics and tackle for sight fishing", "intro": "Optics, stealth clothing, and accurate casting gear built for shallow clear water.", "items": [{"name": "Polarized Copper or Amber Fishing Sunglasses", "query": "polarized copper amber fishing sunglasses", "why": "Maximizes contrast to pick out cruising fish over grass, mud, and sand."}, {"name": "Dark-Underbrim Fishing Hat", "query": "fishing hat dark underbrim", "why": "Eliminates reflected underside glare so polarized lenses perform at peak clarity."}, {"name": "15–20 lb Low-Stretch Braided Line", "query": "15 lb braided fishing line inshore", "why": "Delivers long, pinpoint casts to moving targets in shallow water."}, {"name": "Fluorocarbon Leader Spool (12–20 lb)", "query": "15 lb fluorocarbon leader fishing", "why": "Low underwater visibility for spooky fish in skinny, sunlit water."}]},
    '/trip-types/texoma-stripers/': {"eyebrow": "RECOMMENDED GEAR", "title": "Tackle and comfort gear for Lake Texoma stripers", "intro": "Medium-heavy rods, topwater plugs, and sun gear for Oklahoma–Texas border striper trips.", "items": [{"name": "7 ft Medium-Heavy Spinning or Casting Rod", "query": "7 ft medium heavy striped bass rod", "why": "Handles schooling stripers on swimbaits, slabs, and topwater plugs."}, {"name": "20–30 lb Braided Line & 15–20 lb Mono Leader", "query": "20 lb braided fishing line", "why": "Long casting distance for surface blitzes and solid hooksets on deep slabs."}, {"name": "1 oz to 2 oz Striper Jigging Slabs & Bucktails", "query": "striper jigging spoons slabs 1 oz", "why": "Reaches suspended schools quickly along main-lake channel ledges."}, {"name": "Polarized Sunglasses & UPF 50+ Sun Shirt", "query": "upf 50 fishing shirt", "why": "Essential glare and UV protection on open reservoir water."}]},
    '/trip-types/top-end-barra-run-off/': {"eyebrow": "RECOMMENDED GEAR", "title": "Heavy baitcasting kit for Top End barramundi", "intro": "Stout short casting rods, abrasion-resistant leaders, and tropical sun gear for Northern Territory run-off creeks.", "items": [{"name": "6 ft Medium-Heavy Baitcasting Rod", "query": "6 ft heavy baitcasting rod barramundi", "why": "Compact length makes accurate casts into mangrove snags and flooded drains."}, {"name": "30–50 lb Braided Fishing Line", "query": "40 lb braided fishing line", "why": "Stops heavy barramundi from burying into submerged timber."}, {"name": "40–60 lb Abrasion-Resistant Monofilament Leader", "query": "50 lb monofilament leader fishing", "why": "Withstands raspy barramundi gill plates and jaw pads."}, {"name": "UPF 50+ Sun Shirt & Tropical Insect Repellent", "query": "upf 50 hooded fishing shirt", "why": "All-day UV and biting-insect coverage in humid floodplains."}]},
    '/species/cutthroat-trout/': {"eyebrow": "RECOMMENDED GEAR", "title": "Fly and light-spin gear for cutthroat trout", "intro": "Barbless river tackle and landing tools suited to Western streams and coastal estuaries.", "items": [{"name": "4- or 5-Weight Fly Rod Combo (9 ft)", "query": "5 weight 9 ft fly rod reel combo trout", "why": "Versatile setup for dry flies and nymphs on Western cutthroat rivers."}, {"name": "Rubber-Mesh Catch-and-Release Landing Net", "query": "rubber mesh trout landing net", "why": "Protects slime coat during seasonal catch-and-release windows."}, {"name": "Barbless Dry Fly & Nymph Assortment", "query": "barbless trout fly assortment dry nymph", "why": "Meets artificial-only and single-barbless rules on cutthroat streams."}, {"name": "Forceps & Nippers Tool Kit", "query": "fly fishing hemostat forceps nippers", "why": "Fast, low-handling hook removal in cold water."}]},
    '/species/bonefish/': {"eyebrow": "RECOMMENDED GEAR", "title": "Flats fishing essentials for bonefish", "intro": "Sight-fishing optics and saltwater flats tackle built for skinny water.", "items": [{"name": "8-Weight Saltwater Fly Rod & Sealed Reel", "query": "8 weight saltwater fly rod reel combo", "why": "Balances delicate presentations with stopping power on long flats runs."}, {"name": "Polarized Copper-Lens Sunglasses", "query": "polarized copper fishing sunglasses flats", "why": "Highlights subtle bonefish shadows and mudding plumes on sunlit flats."}, {"name": "10–12 lb Fluorocarbon Flats Tippet", "query": "12 lb fluorocarbon saltwater tippet", "why": "Low visibility and solid abrasion resistance over coral sand."}, {"name": "Saltwater Flats Wading Boots", "query": "saltwater flats wading boots", "why": "Protects feet while stalking tailing fish across hard-bottom flats."}]},
    '/species/white-bass/': {"eyebrow": "RECOMMENDED GEAR", "title": "Light tackle for spring white bass runs", "intro": "Responsive spinning gear and inline lures for river spawning runs and lake schooling fish.", "items": [{"name": "6'6\" Light or Medium-Light Spinning Rod", "query": "6 ft 6 medium light spinning rod", "why": "Casts small 1/8–1/4 oz jigs and inline spinners accurately into current seams."}, {"name": "6–8 lb Monofilament or 10 lb Braid", "query": "8 lb monofilament fishing line", "why": "Smooth casting distance for chasing surface-feeding schools."}, {"name": "1/8 oz & 1/4 oz Curly-Tail Grubs & Inline Spinners", "query": "white bass fishing lures jigs spinners", "why": "Go-to presentations for spring creek runs and summer jumps."}, {"name": "Rigid Fish Measuring Board", "query": "fishing bump board ruler", "why": "Quickly verifies state 10-inch minimums and separates white bass from hybrids."}]},
    '/species/mutton-snapper/': {"eyebrow": "RECOMMENDED GEAR", "title": "Reef tackle for mutton snapper", "intro": "Long fluorocarbon leaders, circle hooks, and reef release tools for clear Atlantic and Keys water.", "items": [{"name": "30–40 lb Fluorocarbon Leader Spool", "query": "30 lb fluorocarbon fishing leader", "why": "Long stealth leaders fool wary mutton snapper over clear reef edges."}, {"name": "Non-Offset Non-Stainless Circle Hooks (4/0–6/0)", "query": "non offset non stainless circle hooks 5/0", "why": "Meets Florida and federal reef-fish natural-bait circle hook rules."}, {"name": "Fish Descending Device (16 oz+ Weighted)", "query": "fish descending device reef fishing", "why": "Required on board for South Atlantic snapper-grouper and Florida reef waters."}, {"name": "Blunt Reef Fish Dehooking Tool", "query": "saltwater fishing dehooking tool", "why": "Required aboard vessels targeting Gulf and South Atlantic reef fish."}]},
    '/species/walleye/': {"eyebrow": "RECOMMENDED GEAR", "title": "Core jigging and trolling tackle for walleye", "intro": "Sensitive rods, braided line, and accurate measuring tools for slot-limit walleye waters.", "items": [{"name": "6'6\"–7' Medium-Light Fast-Action Spinning Rod", "query": "6 ft 6 medium light fast spinning rod walleye", "why": "Telegraphs subtle bottom taps while jigging gravel bars and reefs."}, {"name": "10 lb Braided Line & 8–10 lb Fluorocarbon Leader", "query": "10 lb braided fishing line walleye", "why": "Zero-stretch sensitivity paired with a clear leader in clear lakes."}, {"name": "1/8 oz to 3/8 oz Walleye Jig Head Assortment", "query": "walleye jig heads assortment 1/4 oz", "why": "Covers shallow spring flats through deeper summer structure."}, {"name": "Aluminum Bump Board Fish Ruler (24–30 in)", "query": "aluminum fish bump board ruler 30 inch", "why": "Exact pinched-tail total length checks on protected walleye slot waters."}]},
    '/species/chinook-salmon/': {"eyebrow": "RECOMMENDED GEAR", "title": "Heavy river and coastal gear for Chinook salmon", "intro": "Strong rods, single-barbless terminal tackle, and landing nets built for king salmon.", "items": [{"name": "8'6\"–9'6\" Heavy Salmon Spinning or Casting Rod", "query": "9 ft salmon steelhead fishing rod heavy", "why": "Absorbs hard runs and casts spinners, spoons, or drift rigs in big rivers."}, {"name": "30–40 lb Braided Mainline & 15–20 lb Leader", "query": "30 lb braided fishing line salmon", "why": "Strong hooksets and abrasion resistance around river rocks and structure."}, {"name": "Single-Point Barbless Octopus Hooks (2/0–4/0)", "query": "barbless octopus salmon hooks 3/0", "why": "Complies with single-hook barbless rules on Pacific Northwest and Alaska salmon rivers."}, {"name": "Large Rubber-Mesh Salmon Landing Net", "query": "large rubber mesh salmon landing net", "why": "Deep hoop handles 20+ lb kings safely for harvest or wild-fish release."}]},
    '/species/channel-catfish/': {"eyebrow": "RECOMMENDED GEAR", "title": "River and lake bait gear for channel catfish", "intro": "Durable medium-heavy rods, circle hooks, and no-roll sinkers for bottom-bait fishing.", "items": [{"name": "7'–8' Medium-Heavy Catfish Rod & Reel Combo", "query": "catfish rod and reel combo medium heavy", "why": "Handles weighted bait rigs and strong runs in river current."}, {"name": "Circle Hooks (3/0–6/0) for Cut & Dip Baits", "query": "catfish circle hooks 4/0", "why": "Self-setting corner-of-mouth hooks reduce gut-hooking on bait rigs."}, {"name": "No-Roll & Egg Sinker Assortment (1–3 oz)", "query": "no roll sinkers catfish 2 oz", "why": "Flat profile holds steady in river current without tumbling into snags."}, {"name": "Bank Rod Holders & Bite Bells", "query": "catfish bank rod holder", "why": "Secures rods during stationary bank and night sessions."}]},
    '/species/black-crappie/': {"eyebrow": "RECOMMENDED GEAR", "title": "Ultralight panfish gear for black crappie", "intro": "Sensitive light-action tackle designed for soft-mouthed crappie around brush and weed edges.", "items": [{"name": "6'6\"–7' Ultralight or Light Spinning Rod", "query": "ultralight crappie spinning rod", "why": "Cushions hooksets so hooks do not tear free from paper-thin crappie mouths."}, {"name": "4–6 lb Monofilament Fishing Line", "query": "4 lb monofilament fishing line crappie", "why": "Casts tiny 1/32–1/16 oz jigs smoothly and adds forgiving stretch."}, {"name": "1/32 oz & 1/16 oz Crappie Jig & Soft Plastic Kit", "query": "crappie jigs 1/16 oz soft plastics kit", "why": "Matches small minnows and insects along timber and submerged weeds."}, {"name": "Slip-Bobber & Split-Shot Rigging Kit", "query": "slip bobber crappie rig kit", "why": "Suspends jigs or live minnows right above brush piles at set depths."}]},
    '/species/brook-trout/': {"eyebrow": "RECOMMENDED GEAR", "title": "Small-stream tackle for brook trout", "intro": "Compact light rods, barbless lures, and wet-handling gear for native headwater creeks.", "items": [{"name": "3-Weight Short Fly Rod (7'–7'6\")", "query": "3 weight 7 ft 6 fly rod brook trout", "why": "Compact length rolls casts cleanly beneath tight mountain creek canopies."}, {"name": "Single-Hook Barbless Inline Spinners (1/16 oz)", "query": "single hook barbless inline trout spinners", "why": "Matches single-hook artificial rules on native brook trout streams."}, {"name": "Compact Rubber-Mesh Creek Net", "query": "compact rubber mesh trout net", "why": "Protects delicate brook trout skin for fast coldwater release."}, {"name": "Stream Thermometer", "query": "fishing stream water thermometer", "why": "Confirms cold water below thermal stress thresholds before fishing."}]},
    '/tools/fish-mercury-safe-eating-chart/': {"eyebrow": "RECOMMENDED GEAR", "title": "Clean catch-and-cook tools for keeping fish fresh", "intro": "Practical field-care and kitchen tools for anglers harvesting low-mercury table fish.", "items": [{"name": "Flexible Stainless Fillet Knife with Sheath", "query": "stainless steel fish fillet knife sheath", "why": "Cleanly trims dark fatty tissue and skin when preparing fresh-caught fillets."}, {"name": "Digital Kitchen Food Scale (Ounces & Grams)", "query": "digital kitchen food scale ounces grams", "why": "Weighs raw 1 oz to 4 oz FDA/EPA serving sizes accurately before cooking."}, {"name": "Insulated Leakproof Fish Cooler Bag", "query": "insulated fish cooler bag leakproof", "why": "Chills harvested fish immediately on ice to preserve flesh quality."}, {"name": "Waterproof Instant-Read Food Thermometer", "query": "waterproof instant read digital food thermometer", "why": "Checks safe internal cooking temperatures for fish and shellfish."}]},
    '/tools/how-to-measure-a-fish/': {"eyebrow": "RECOMMENDED GEAR", "title": "Accurate fish measuring tools for legal compliance", "intro": "Flat-surface bump boards and flexible offshore tapes matched to state and federal rules.", "items": [{"name": "Rigid Aluminum Bump Board Ruler (32 in)", "query": "rigid aluminum fishing bump board ruler 32 inch", "why": "Solid nose stop gives exact straight-line pinched-tail total length and fork length."}, {"name": "Folding Kayak & Boat Bump Board (26 in)", "query": "folding fishing measuring board kayak", "why": "Stows flat in tackle crates while staying rigid during slot-limit checks."}, {"name": "Flexible Waterproof Offshore Tape (120 in)", "query": "waterproof flexible fish measuring tape 120 inch", "why": "Required for curved fork length (CFL) tuna measurements along the body contour."}, {"name": "Caliper-Style Straight-Line Measuring Stick", "query": "saltwater fish measuring stick 60 inch", "why": "Takes accurate straight-line lower-jaw fork length (LJFL) checks on pelagics."}]},
    '/tools/fish-barotrauma-descending-guide/': {"eyebrow": "RECOMMENDED GEAR", "title": "Descending devices and reef release gear", "intro": "Recompression tools, weights, and dehooking gear built to meet Pacific and Atlantic/Gulf reef rules.", "items": [{"name": "Pressure-Activated Fish Descending Device", "query": "pressure activated fish descending device", "why": "Clamps the lower jaw and releases automatically at preset target depths."}, {"name": "Inverted Barbless Fish Descender Hook", "query": "inverted barbless fish descender hook", "why": "Simple weighted release tool that frees rockfish with a firm tug at depth."}, {"name": "16 oz–32 oz Lead-Free or Bank Sinkers", "query": "16 oz bank sinker fishing weight", "why": "Meets the 16-ounce (454 g) minimum weight rule for South Atlantic snapper-grouper."}, {"name": "Blunt Saltwater Dehooking Tool", "query": "blunt saltwater fish dehooking tool", "why": "Removes embedded hooks cleanly before descending deepwater reef fish."}]},
    '/tools/fishing-rigs-chart/': {
        'eyebrow': 'TERMINAL TACKLE & RIGGING GEAR',
        'title': 'Terminal tackle for building classic freshwater and saltwater rigs',
        'intro': 'Stock hooks, sinkers, swivels, and floats so you can switch between weedless, bottom, and suspended presentations.',
        'items': [
            ('Barrel Swivels & Glass Beads Kit', 'fishing barrel swivels glass beads carolina rig kit', 'Protects main-line knots from sliding egg sinkers and prevents line twist.'),
            ('Tungsten Bullet & Egg Sinker Assortment', 'tungsten bullet weights egg sinkers fishing kit', 'Covers weedless Texas rigs, Carolina rigs, and sliding fish-finder bottom setups.'),
            ('Slip-Bobber & Bobber-Stop Assortment', 'slip bobber fishing float stops beads kit', 'Suspends live bait or jigs cleanly at exact depths deeper than rod length.'),
            ('Drop-Shot & EWG Worm Hook Assortment', 'drop shot fishing hooks ewg worm hooks kit', 'Pairs with soft plastics for clear-water finesse and heavy-cover bass fishing.'),
        ],
    },
    '/tools/fish-fillet-yield-calculator/': {
        'eyebrow': 'FILLETING & COOLER CARE GEAR',
        'title': 'Fillet knives, coolers, and cold-chain tools',
        'intro': 'Chilling fish fast and cutting clean fillets maximizes usable yield and keeps table catch safe under FDA guidelines.',
        'items': [
            ('Flexible Stainless Fish Fillet Knife (7 in)', 'flexible stainless fish fillet knife 7 inch sheath', 'Bends cleanly along ribs and skin to maximize intact fillet recovery.'),
            ('Cut-Resistant Fish Filleting Glove', 'cut resistant fish fillet glove food safe', 'Improves grip on wet fish while protecting your non-knife hand.'),
            ('Rotomolded Insulated Fish Cooler (45–65 qt)', 'insulated marine fish cooler ice retention', 'Holds crushed ice and keeps harvested catch at or below 40 degrees F.'),
            ('Waterproof Instant-Read Food Thermometer', 'waterproof instant read digital food thermometer', 'Verifies the FDA 145 degrees F internal cooking temperature for fish.'),
        ],
    },
    '/tools/barometric-pressure-fishing-chart/': {
        'eyebrow': 'MARINE WEATHER & SAFETY GEAR',
        'title': 'Weather, barometer, and marine safety essentials',
        'intro': 'Track local pressure trends and stay alert to NWS Small Craft Advisories and shifting fronts on open water.',
        'items': [
            ('Handheld Marine VHF Radio with NOAA Weather', 'handheld waterproof marine vhf radio noaa weather', 'Receives continuous NOAA Weather Radio marine forecasts and Small Craft Advisories.'),
            ('Digital Barometer & Altimeter Fishing Watch', 'digital barometer pressure trend watch waterproof', 'Logs local inHg and hPa pressure changes directly on the water.'),
            ('Waterproof Breathable Fishing Rain Jacket', 'waterproof breathable fishing rain jacket hood', 'Protects against squalls and wind-driven spray when low-pressure fronts arrive.'),
            ('USCG-Approved Inflatable Life Jacket (PFD)', 'uscg approved inflatable fishing life jacket pfd', 'Keeps casting motion unrestricted while adding critical protection in rough chop.'),
        ],
    },
    '/tools/fishing-boat-safety-checklist/': {
        'eyebrow': 'USCG MARINE SAFETY GEAR',
        'title': 'Core safety gear to complete your USCG launch checklist',
        'intro': 'Check USCG approval labels, UL marine fire-extinguisher ratings, and flare expiration dates before launching.',
        'items': [
            ('USCG-Approved Inflatable Life Jacket (PFD)', 'uscg approved inflatable fishing life jacket pfd', 'Comfortable wearable PFD sized for adult anglers; check user weight and approval statement.'),
            ('USCG Type IV Throwable Flotation Cushion', 'uscg approved type iv throwable flotation cushion boat', 'Meets the federal throwable requirement on recreational fishing boats 16 feet and longer.'),
            ('USCG Marine 5-B:C Fire Extinguisher with Bracket', 'uscg approved marine fire extinguisher 5-b bracket', 'UL-rated marine extinguisher meeting 33 CFR 175.320 requirements for model year 2018+ boats.'),
            ('USCG Electric SOS Distress Light & Orange Flag Kit', 'uscg approved electronic sos boat flare distress light flag', 'Non-pyrotechnic coastal VDS kit with no 42-month flare expiration window.'),
            ('Pealess Marine Safety Whistle & Air Horn', 'uscg marine safety whistle air horn lanyard', 'Reliable sound-producing device for restricted visibility and navigation signals.'),
        ],
    },
    '/species/gray-rockfish/': {
        'eyebrow': 'PACIFIC ROCKFISH TACKLE',
        'title': 'Deepwater rockfish jigs, rods, and release gear',
        'intro': 'Heavy-duty vertical jigging setups and barotrauma descending gear suited to cool North Pacific reefs.',
        'items': [
            ('Medium-Heavy Conventional Jigging Rod (6\'6"–7\')', 'medium heavy conventional saltwater jigging rod 7ft', 'Handles 4–10 oz jigs and deep-reef current while telegraphing light rockfish taps.'),
            ('30–50 lb Braided Main Line Spool', '40 lb braided fishing line 300 yards saltwater', 'Low-stretch thin diameter cuts deep reef current and improves bottom contact.'),
            ('4–8 oz Vertical Metal Speed Jigs', 'saltwater vertical metal jigging lures 6 oz', 'Reaches deep rockfish structure quickly over rocky reefs and drop-offs.'),
            ('Pressure-Activated Fish Descending Device', 'pressure activated fish descending device rockfish', 'Returns released deepwater rockfish safely to depth to reverse barotrauma.'),
        ],
    },
    '/species/lake-sturgeon/': {
        'eyebrow': 'STURGEON RIVER TACKLE',
        'title': 'Heavy river rods, barbless hooks, and measuring gear for sturgeon',
        'intro': 'Heavy-current sturgeon tackle built for bottom-pinned bait rigs and safe in-water measurement.',
        'items': [
            ('Heavy-Action Sturgeon Rod & Conventional Reel', 'heavy action sturgeon catfish rod conventional reel', 'High line capacity and backbone for river current and long sturgeon runs.'),
            ('65–80 lb Braided Main Line', '65 lb braided fishing line 300 yards', 'Resists abrasion along river gravel and signals subtle bottom bites.'),
            ('Barbless Single-Point Circle Hooks (4/0–6/0)', 'inline circle fishing hooks 5/0 6/0 sturgeon', 'Promotes clean corner-of-mouth hooksets; pinch barbs where local rules require.'),
            ('72-Inch Waterproof Fish Measuring Tape', 'waterproof fish measuring tape 72 inch', 'Checks slot limits quickly in the water without stressing large sturgeon.'),
        ],
    },
    '/species/vermilion-snapper/': {
        'eyebrow': 'OFFSHORE REEF SNAPPER TACKLE',
        'title': 'Bottom-fishing rigs, circle hooks, and release gear for vermilion snapper',
        'intro': 'Multi-hook chicken rigs, small inline circle hooks, and descending gear built for deep Atlantic and Gulf reefs.',
        'items': [
            ('Inline Non-Offset Circle Hooks (1/0–3/0)', 'inline non offset circle hooks 2/0 saltwater', 'Smaller sizes fit vermilion snapper mouths while meeting reef-fish circle-hook rules.'),
            ('30–40 lb Fluorocarbon Leader Spool', '30 lb fluorocarbon leader saltwater fishing', 'Abrasion-resistant leader for tying two-hook dropper rigs around hard reef structure.'),
            ('4–12 oz Bank Sinkers', 'bank fishing sinkers 6 oz 8 oz saltwater', 'Holds bottom cleanly over 80–250 ft offshore ledges and wrecks.'),
            ('Reef Fish Descending Device & Dehooker', 'fish descending device saltwater reef fishing', 'Recompresses released deepwater reef snappers and keeps hands clear of spines.'),
        ],
    },
    '/species/coho-salmon/': {
        'eyebrow': 'COHO SALMON TACKLE',
        'title': 'Rods, lures, and terminal gear for coho salmon',
        'intro': 'Medium-heavy drift and casting tackle built for coastal rivers, estuaries, and Great Lakes silver salmon.',
        'items': [
            ('8\'6"–9\' Medium-Heavy Salmon Spinning Rod', '8ft 6 medium heavy salmon spinning rod', 'Long blank absorbs sudden headshakes and cushions light barbless hooksets.'),
            ('Size 4–5 Inline Spinners (Single Hook)', 'salmon inline spinners size 4 single hook', 'Classic flash presentation for staging river coho; pinch barbs where required.'),
            ('20–30 lb Braided Main Line & 12 lb Fluorocarbon Leader', '20 lb braided fishing line fluorocarbon leader', 'Casts spoons and twitching jigs cleanly while resisting abrasion near snags.'),
            ('Rubber-Mesh Salmon Landing Net', 'rubber mesh salmon landing net long handle', 'Supports large coho cleanly for safe wild-fish release in selective fisheries.'),
        ],
    },
    '/species/bluegill/': {
        'eyebrow': 'ULTRALIGHT PANFISH GEAR',
        'title': 'Ultralight tackle for bluegill and sunfish',
        'intro': 'Light rods, small hooks, and sensitive floats match small bluegill mouths on ponds, weed edges, and beds.',
        'items': [
            ('6\'–6\'6" Ultralight Spinning Rod & Reel Combo', 'ultralight spinning rod and reel combo panfish', 'Casts tiny 1/32 oz jigs and bobber rigs cleanly while keeping hooksets fun.'),
            ('Size 8–10 Long-Shank Aberdeen Panfish Hooks', 'size 8 aberdeen panfish fishing hooks', 'Fine wire keeps bait lively and simplifies unhooking small-mouthed bluegill.'),
            ('1/32 oz & 1/64 oz Panfish Micro Jigs', '1/32 oz panfish micro jigs bluegill kit', 'Imitates insects and fry around docks, lily pads, and shallow gravel.'),
            ('Slim Pencil Bobbers & Tin Split Shot', 'slim pencil fishing bobbers tin split shot', 'Signals subtle bluegill taps without spooking pressured pond fish.'),
        ],
    },
    '/species/spotted-seatrout/': {
        'eyebrow': 'INSHORE SPECKLED TROUT TACKLE',
        'title': 'Flats and bay tackle for spotted seatrout',
        'intro': 'Light-action inshore rods, popping corks, and soft plastics protect soft mouths over grass flats and oyster bars.',
        'items': [
            ('7\' Medium-Light Fast Inshore Spinning Rod', '7ft medium light inshore saltwater spinning rod', 'Forgiving tip prevents pulled hooks in soft speckled trout mouths.'),
            ('Weighted Popping Corks with Beads', 'saltwater popping cork fishing float brass beads', 'Suspends live shrimp or soft plastics over shallow grass flats.'),
            ('3"–4" Soft Plastic Shrimp & Paddle-Tail Swimbaits', 'saltwater soft plastic shrimp paddle tail jigs', 'Versatile inshore profiles for 1/8 oz to 1/4 oz saltwater jig heads.'),
            ('15–20 lb Fluorocarbon Leader Spool', '20 lb fluorocarbon fishing leader saltwater', 'Stays inconspicuous in clear bay water while guarding against oyster shells.'),
        ],
    },
    '/species/yellow-perch/': {
        'eyebrow': 'YELLOW PERCH TACKLE',
        'title': 'Open-water and ice tackle for yellow perch',
        'intro': 'Sensitive tips, tungsten jigs, and perch rigs detect light winter and deep-basin perch bites.',
        'items': [
            ('6\'6" Light-Action Spinning Rod', '6ft 6 light action spinning rod perch', 'Detects gentle perch taps over mud flats and deep Great Lakes basins.'),
            ('Tungsten Drop-Jig & Spoon Assortment (1/16–1/8 oz)', 'tungsten ice fishing jigs yellow perch kit', 'Drops quickly to deep schools and adds crisp flash for suspended fish.'),
            ('Perch Double-Dropper Rig & Bell Sinkers', 'yellow perch fishing rig bell sinkers', 'Presents two baits cleanly right above lake-bottom structure where allowed.'),
            ('4–6 lb Fluorocarbon Fishing Line', '4 lb fluorocarbon fishing line perch', 'Low stretch improves bite detection in deep clear water and through the ice.'),
        ],
    },
    '/species/sauger/': {
        'eyebrow': 'RIVER SAUGER TACKLE',
        'title': 'Current-ready jigging tackle for river sauger',
        'intro': 'Compact heavy jigs and braided main line hold bottom cleanly below river wing dams and lock-and-dam tailwaters.',
        'items': [
            ('6\'6"–7\' Medium-Fast Vertical Jigging Rod', '6ft 6 medium fast spinning rod walleye jigging', 'Transmits light bottom taps when vertically jigging deep tailwater holes.'),
            ('1/4 oz to 1/2 oz Stand-Up & Round Jig Heads', '1/4 oz 3/8 oz fishing jig heads walleye sauger', 'Cuts strong winter and spring river current to keep plastics and minnows near bottom.'),
            ('10 lb Braided Main Line & 8 lb Fluorocarbon Leader', '10 lb braided fishing line 8 lb fluorocarbon leader', 'Thin braid slices current drag while fluorocarbon handles rocky riverbeds.'),
            ('3" Ringworm & Paddle-Tail Soft Plastics', '3 inch soft plastic ringworm grubs walleye', 'Produces subtle tail vibration in cold, stained river water.'),
        ],
    },
    '/species/king-mackerel/': {
        'eyebrow': 'KING MACKEREL TACKLE',
        'title': 'High-speed offshore and pier tackle for king mackerel',
        'intro': 'Long-running drags, wire leaders, and stinger rigs handle blistering runs and razor-sharp teeth.',
        'items': [
            ('Conventional Live-Bait Kingfish Reel (20–30 lb Class)', 'conventional saltwater live bait reel kingfish', 'High line capacity and smooth light-drag settings absorb screaming initial runs.'),
            ('Single-Strand Stainless Wire & Stinger Rig Kit', 'king mackerel wire stinger rig treble hooks', 'Protects against razor-sharp kingfish teeth when slow-trolling live baitfish.'),
            ('7\' Medium-Action Live-Bait Boat Rod', '7ft saltwater live bait fishing rod 15 30 lb', 'Soft tip keeps small treble stinger hooks pinned through high-speed runs.'),
            ('Saltwater Crimping Pliers & Wire Cutters', 'saltwater fishing wire cutters crimping pliers', 'Builds clean haywire twists and trims stainless leader cleanly on deck.'),
        ],
    },
    '/species/atlantic-salmon/': {
        'eyebrow': 'ATLANTIC & LANDLOCKED SALMON GEAR',
        'title': 'Fly and coldwater tackle for landlocked and Atlantic salmon',
        'intro': 'Balanced fly outfits, single barbless flies, and water-temperature tools for cold northern rivers and lakes.',
        'items': [
            ('9\' 7-Weight or 8-Weight Fly Rod & Disc-Drag Reel', '9ft 8 weight fly rod and reel combo salmon', 'Casts wet flies and streamers cleanly across broad rivers and controls leaping fish.'),
            ('Floating Weight-Forward & Sink-Tip Fly Line', '8 weight floating sink tip fly line', 'Adjusts swing depth for spring cold water and summer low-flow pools.'),
            ('Single-Hook Barbless Salmon Wet Flies & Streamers', 'atlantic salmon wet flies streamers barbless', 'Matches single-hook barbless river regulations across eastern North America.'),
            ('Pocket Fishing Stream Thermometer', 'fishing stream water thermometer aluminum', 'Checks river water temperatures against warm-water conservation thresholds.'),
        ],
    },
    '/species/sockeye-salmon/': {
        'eyebrow': 'SOCKEYE SALMON TACKLE',
        'title': 'River drift and flossing gear for sockeye salmon',
        'intro': 'Stout medium-heavy rods, abrasion-resistant leaders, and single-hook flies built for fast glacial salmon rivers.',
        'items': [
            ('8\'6"–9\' Medium-Heavy Salmon Drift Rod', '9ft medium heavy salmon drift spinning rod', 'Controls surging sockeye in swift glacial current without breaking light leaders.'),
            ('15–20 lb Fluorocarbon Leader Spool', '15 lb fluorocarbon fishing leader salmon', 'Withstands rocky riverbeds while drifting coho and sockeye flies cleanly.'),
            ('Size 2–1/0 Single-Hook Salmon Flies & Split Shot', 'sockeye salmon flies single hook split shot', 'Meets strict single-hook and gap-size rules on Alaska and Pacific Northwest rivers.'),
            ('Polarized River Sunglasses & Wading Staff', 'collapsible fishing wading staff polarized sunglasses', 'Improves footing in turbid glacial currents and cuts glare on shallow gravel bars.'),
        ],
    },
    '/species/white-crappie/': {
        'eyebrow': 'WHITE CRAPPIE TACKLE',
        'title': 'Brush-pile and dock tackle for white crappie',
        'intro': 'Long sensitive rods and small tube jigs reach stained-water cover and protect delicate crappie mouths.',
        'items': [
            ('7\'–10\' Light-Action Crappie Jigging Rod', '9ft crappie jigging fishing rod light action', 'Extends cleanly over brush piles and dock pilings for vertical presentations.'),
            ('1/16 oz & 1/8 oz Crappie Tube Jigs', 'crappie tube jigs 1/16 oz chartreuse white', 'High-visibility profiles stand out in stained reservoirs where white crappie thrive.'),
            ('4–6 lb High-Visibility Monofilament Line', '6 lb high vis monofilament fishing line crappie', 'Makes subtle vertical slack-line bites easy to spot against dark water.'),
            ('Slip-Float & Minnow Rigging Kit', 'slip bobber crappie minnow rig kit', 'Holds live minnows right above submerged timber at any reservoir depth.'),
        ],
    },
    '/species/muskellunge/': {
        'eyebrow': 'MUSKELLUNGE TACKLE & RELEASE GEAR',
        'title': 'Heavy casting gear and safe-release tools for muskellunge',
        'intro': 'Heavy rods, bite-proof leaders, and rapid unhooking tools protect giant esocids during figure-eights and release.',
        'items': [
            ('8\'–8\'6" Heavy-Action Musky Casting Rod', '8ft 6 heavy musky casting fishing rod', 'Throws oversized bucktails and glide baits and steers big fish cleanly into the net.'),
            ('80–100 lb Fluorocarbon or Titanium Musky Leaders', '100 lb fluorocarbon musky fishing leaders', 'Guards against razor-sharp teeth while keeping lure action natural.'),
            ('Oversized Coated-Mesh Musky Cradle Landing Net', 'large coated mesh musky landing net', 'Acts as an in-water holding pen while unhooking large fish safely.'),
            ('Long-Nose Release Pliers & Mini Bolt Cutters', 'long nose musky hook remover pliers bolt cutters', 'Removes deep treble hooks quickly or cuts a stubborn hook point to save the fish.'),
        ],
    },
    '/species/pink-salmon/': {
        'eyebrow': 'PINK SALMON TACKLE',
        'title': 'Beach and river tackle for pink salmon',
        'intro': 'Light-to-medium casting rods and compact pink jigs shine during odd-year coastal beach and estuary runs.',
        'items': [
            ('8\'–8\'6" Medium-Light Salmon Spinning Rod', '8ft 6 medium light salmon spinning rod', 'Casts compact jigs and buzz-bombs long distances from Puget Sound and Alaska beaches.'),
            ('3/8 oz–1/2 oz Pink Jigs & Casting Spoons', 'pink salmon fishing jigs buzz bomb lures', 'High-visibility pink lures that trigger aggressive strikes from schooling humpies.'),
            ('12–15 lb Braided Line & 10 lb Fluorocarbon Leader', '12 lb braided fishing line 10 lb fluorocarbon', 'Boosts shoreline casting distance and handles quick runs in light surf.'),
            ('Single Barbless Replacement Hooks', 'single barbless siwash replacement fishing hooks', 'Swaps out factory treble hooks to comply with selective-gear coastal rules.'),
        ],
    },
    '/species/permit/': {
        'eyebrow': 'FLATS PERMIT TACKLE',
        'title': 'Flats fly and spinning tackle for sight-fishing permit',
        'intro': 'Fast-action saltwater rods, clear fluorocarbon, and realistic crab presentations built for wary shallow-water fish.',
        'items': [
            ('9\' 9-Weight or 10-Weight Saltwater Fly Rod', '9ft 10 weight saltwater fly rod flats', 'Delivers weighted crab flies into steady trade winds with fast accuracy.'),
            ('Large-Arbor Sealed-Drag Saltwater Fly Reel', 'sealed drag saltwater fly reel 10 weight', 'Handles blistering flats runs with 250+ yards of 30 lb backing.'),
            ('Weighted Saltwater Permit Crab Flies (Sizes 2–6)', 'permit crab saltwater fly fishing assortment', 'Sinks cleanly to sandy troughs and turtle-grass edges without spooking fish.'),
            ('12–16 lb Fluorocarbon Saltwater Leader & Tippet', '16 lb fluorocarbon saltwater fly tippet', 'Low-visibility abrasion resistance over coral rubble and shallow turtle grass.'),
        ],
    },
    '/species/red-grouper/': {
        'eyebrow': 'Pro tackle setup: red grouper',
        'title': 'Bottom-Fishing Tackle for Reef & Ledge Red Grouper',
        'intro': 'Heavy-drag conventional reels, abrasion-proof fluorocarbon leaders, and reef-safe descending gear built for Gulf and Atlantic limestone ledges.',
        'items': [
            ('Conventional Bottom-Fishing Reel (50–65 lb Braid Class)', 'conventional saltwater bottom fishing reel 50 lb', 'High-torque gears and smooth carbon drag turn hard-pulling reef grouper away from rock ledges.'),
            ('Seaguar Fluorocarbon Saltwater Leader (60–80 lb)', 'Seaguar fluorocarbon saltwater leader 60 lb', 'Stands up to sharp coral edges, limestone crevices, and abrasive grouper jaws.'),
            ('Non-Offset Inline Circle Hooks (7/0–9/0)', 'inline non offset circle hooks 8/0 saltwater', 'Meets federal and state reef-fish natural-bait circle hook rules for clean corner-of-mouth hooksets.'),
            ('Fish Descending Device with Heavy Release Weight', 'fish descending device barotrauma saltwater release', 'Required on many reef boats to return undersized or closed-season grouper safely to bottom depth.'),
        ],
    },
    '/species/golden-redfish/': {
        'eyebrow': 'Pro tackle setup: golden redfish',
        'title': 'Deep-Water Jigging & Bait Tackle for Golden Redfish',
        'intro': 'Low-stretch braided mainline, heavy vertical jigs, and saltwater-sealed reels designed for deep North Atlantic rocky slopes.',
        'items': [
            ('PowerPro Spectra Braided Fishing Line (40–50 lb)', 'PowerPro Spectra braided fishing line 50 lb', 'Minimal line stretch keeps bottom contact crisp in deep offshore currents.'),
            ('Heavy Vertical Metal Jigging Lures (150–300 g)', 'deep water saltwater vertical metal jig 200g', 'Reaches deep coldwater ledges quickly with strong flutter on the drop.'),
            ('Heavy-Duty Fluorocarbon Leader (40–60 lb)', 'Seaguar fluorocarbon leader 50 lb saltwater', 'Resists rocky bottom structure and sharp dorsal spines on deep-drop multi-hook rigs.'),
            ('Corrosion-Resistant Saltwater Pliers & Dehooker', 'stainless saltwater fishing pliers hook remover', 'Handles spiny deepwater catches cleanly without nicking fingers or leaders.'),
        ],
    },
    '/species/blue-marlin/': {
        'eyebrow': 'Pro tackle setup: blue marlin',
        'title': 'Offshore Big-Game Essentials for Blue Marlin',
        'intro': 'Personal offshore optics, rigging hardware, and heavy leader tools that complement a charter boat’s 50W–80W trolling spread.',
        'items': [
            ('Costa Polarized Blue-Mirror Offshore Sunglasses', 'Costa Del Mar polarized blue mirror offshore sunglasses', 'Cuts open-ocean glare so you spot billfish lit up behind teasers and outrigger baits.'),
            ('Heavy Offshore Wire-Gripper & Crimping Pliers', 'heavy duty fishing crimping tool pliers saltwater', 'Builds clean mono and fluorocarbon wind-on connections for heavy trolling leaders.'),
            ('Non-Offset Inline Billfish Circle Hooks (9/0–11/0)', 'inline saltwater circle hooks 10/0 billfish', 'Matches tournament and federal billfish natural-bait circle-hook regulations for healthy releases.'),
            ('UPF 50+ Breathable Offshore Sun Hoodie & Gloves', 'upf 50 offshore fishing sun hoodie rigging gloves', 'Protects against full-day open-deck UV reflection and leader friction.'),
        ],
    },
    '/species/atlantic-sailfish/': {
        'eyebrow': 'Pro tackle setup: Atlantic sailfish',
        'title': 'Live-Bait & Kite Tackle Essentials for Atlantic Sailfish',
        'intro': 'Light-tackle conventional gear, non-offset circle hooks, and glare-cutting blue-mirror optics built for winter reef-edge sailfish runs.',
        'items': [
            ('Non-Offset Inline Sailfish Circle Hooks (6/0–7/0)', 'inline non offset saltwater circle hooks 7/0', 'Promotes clean jaw hooksets on live-bait kite and flatline drops for fast boatside release.'),
            ('Seaguar Fluorocarbon Leader (50–60 lb)', 'Seaguar fluorocarbon leader 50 lb saltwater', 'Stays low-visibility in clear Gulf Stream water while resisting rough sailfish bills.'),
            ('Costa Polarized Blue-Mirror Offshore Sunglasses', 'Costa Del Mar polarized blue mirror sunglasses', 'Tracks subtle bait showers, color changes, and free-jumping sailfish along reef edges.'),
            ('Saltwater Dehooking Tool & Rigging Gloves', 'saltwater billfish dehooking tool fishing gloves', 'Keeps hands safe while unhooking lit-up sailfish water-side without lifting them aboard.'),
        ],
    },
    '/species/albacore/': {
        'eyebrow': 'Pro tackle setup: albacore tuna',
        'title': 'Offshore Trolling & Live-Bait Tackle for Albacore',
        'intro': 'Smooth-drag two-speed reels, fluorocarbon live-bait leaders, and feathered trolling clones built for fast Pacific and Atlantic tuna schools.',
        'items': [
            ('Penn Fathom / Saltwater Lever-Drag Reel (25–40 lb Class)', 'Penn saltwater lever drag fishing reel', 'Delivers steady drag pressure during sustained open-ocean albacore runs.'),
            ('Seaguar Blue Label Fluorocarbon Leader (30–40 lb)', 'Seaguar Blue Label fluorocarbon leader 30 lb', 'Stealthy connection for live anchovy or sardine fly-lining once a school holds near the boat.'),
            ('Offshore Tuna Feathered Trolling Lures & Cedar Plugs', 'albacore tuna trolling feather lures cedar plug', 'Classic surface trolling spread to locate fast-moving temperate tuna schools.'),
            ('Polarized Blue-Mirror Offshore Fishing Sunglasses', 'polarized blue mirror offshore fishing sunglasses', 'Spots diving terns, temperature breaks, and offshore surface jumpers.'),
        ],
    },
    '/species/bigeye-tuna/': {
        'eyebrow': 'Pro tackle setup: bigeye tuna',
        'title': 'Canyon Trolling & Chunking Gear for Bigeye Tuna',
        'intro': 'Heavy canyon leaders, high-capacity braided backing, and dawn-to-dusk offshore optics for deep shelf-edge tuna.',
        'items': [
            ('Heavy Fluorocarbon Offshore Leader (80–130 lb)', 'Seaguar fluorocarbon leader 100 lb saltwater', 'Essential abrasion margin for long canyon battles and rough tuna mouths.'),
            ('PowerPro Hollow-Core / Heavy Braided Backing (80–100 lb)', 'PowerPro braided fishing line 80 lb offshore', 'Maximizes spool capacity on 50-class offshore trolling and chunking reels.'),
            ('Heavy-Duty Inline Tuna Circle Hooks (7/0–9/0)', 'heavy duty inline circle hooks 8/0 tuna', 'Holds deep canyon chunk baits cleanly with strong hookset geometry.'),
            ('Offshore Fighting Harness / Gimbal Belt', 'offshore fishing fighting belt gimbal harness', 'Stabilizes the rod butt during prolonged deep-water bigeye slugfests.'),
        ],
    },
    '/species/arctic-grayling/': {
        'eyebrow': 'Pro tackle setup: Arctic grayling',
        'title': 'Ultralight Fly & Spin Tackle for Arctic Grayling',
        'intro': 'Crisp 3- to 4-weight fly rods, barbless dry flies, and fine tippet tailored to clear northern rivers and tundra creeks.',
        'items': [
            ('4-Weight 4-Piece Travel Fly Rod & Reel Combo', '4 weight 4 piece travel fly rod reel combo', 'Packs cleanly for bush flights and casts dry flies delicately across clear northern runs.'),
            ('Barbless Dry Fly & Small Nymph Assortment (Sizes 14–18)', 'barbless dry fly nymph assortment trout grayling', 'Matches midges, caddis, and small mayflies while respecting barbless catch-and-release rules.'),
            ('5X–6X Fluorocarbon Fly Tippet Spools', '5x 6x fluorocarbon fly fishing tippet', 'Fine diameter drifts naturally across glassy clear pools without spooking finicky fish.'),
            ('Rubber-Mesh Trout & Grayling Landing Net', 'rubber mesh trout landing net lightweight', 'Protects delicate dorsal sails and scales during quick wet-hand releases.'),
        ],
    },
    '/species/black-seabass/': {
        'eyebrow': 'Pro tackle setup: black sea bass',
        'title': 'Wreck & Reef Bottom Tackle for Black Sea Bass',
        'intro': 'Sensitive braided line, hi-lo bottom rigs, and sturdy bump boards built for Atlantic artificial reefs and rocky structure.',
        'items': [
            ('PowerPro Spectra Braided Line (20–30 lb)', 'PowerPro Spectra braided fishing line 20 lb', 'Zero-stretch sensitivity detects crisp taps right above wrecks and rock piles.'),
            ('Saltwater Bucktail Jigs & Vertical Metal Jigs (1–3 oz)', 'saltwater bucktail jigs 2 oz sea bass', 'Triggers aggressive strikes from larger knothead sea bass over hard bottom.'),
            ('Hi-Lo Bottom Rig & Bank Sinker Assortment (2–6 oz)', 'saltwater bottom fishing hi lo rigs bank sinkers', 'Holds clams or squid steady on the bottom across changing coastal tidal drift.'),
            ('Aluminum Rigid Fish Bump Board Ruler (24 in)', 'aluminum fishing bump board ruler 24 inch', 'Verifies exact state total-length minimums excluding the tail filament.'),
        ],
    },
    '/species/florida-pompano/': {
        'eyebrow': 'Pro tackle setup: Florida pompano',
        'title': 'Surf-Casting & Goofy-Jig Tackle for Florida Pompano',
        'intro': 'Long surf rods, double-drop pompano rigs, and chartreuse-pink jigs matched to clean Gulf and Atlantic beach troughs.',
        'items': [
            ('9–10 ft Medium Surf Spinning Rod & Sealed Reel', '10 ft medium surf spinning rod reel combo', 'Launches sputnik sinkers and double-drop rigs cleanly into the outer sandbar trough.'),
            ('Double-Drop Pompano Surf Rigs with Floats & Circle Hooks', 'florida pompano surf fishing rigs floats circle hooks', 'Keeps sand fleas or cut shrimp suspended just above crabs in the surf wash.'),
            ('Sputnik & Pyramid Surf Sinkers (2–4 oz)', 'sputnik pyramid surf fishing sinkers 3 oz', 'Anchors bait rigs firmly in brisk longshore surf current.'),
            ('3/8–1/2 oz Pompano Jigs with Teaser', 'florida pompano jigs chartreuse pink 3/8 oz', 'Effective sight-casting lure for clear passes, piers, and calm beach troughs.'),
        ],
    },
    '/species/crevalle-jack/': {
        'eyebrow': 'Pro tackle setup: jack crevalle',
        'title': 'Heavy Inshore Tackle for Hard-Pulling Jack Crevalle',
        'intro': 'High-drag saltwater spinning combos, 30 lb braid, and tough topwater plugs built for explosive coastal surface blitzes.',
        'items': [
            ('Penn Battle III 4000–5000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 4000 5000', 'Rigid metal frame and carbon drag handle relentless head-shakes and long canal runs.'),
            ('PowerPro Spectra Braided Line (30 lb)', 'PowerPro Spectra braided fishing line 30 lb', 'Casts heavy topwaters and spoons far into erupting offshore or inlet blitzes.'),
            ('Topwater Popper & Walk-the-Dog Saltwater Plugs', 'saltwater topwater popper lure inshore jack', 'Through-wired plugs draw violent surface strikes around seawalls, bridges, and passes.'),
            ('Seaguar Blue Label Fluorocarbon Leader (30–40 lb)', 'Seaguar Blue Label fluorocarbon leader 40 lb', 'Protects against bridge barnacles and seawall pilings during bulldoggish runs.'),
        ],
    },
    '/species/great-barracuda/': {
        'eyebrow': 'Pro tackle setup: great barracuda',
        'title': 'Toothy-Predator Flats & Reef Tackle for Great Barracuda',
        'intro': 'Single-strand wire leaders, fast-retrieve tube lures, and long-nose pliers built for razor-sharp teeth on tropical flats and wrecks.',
        'items': [
            ('Single-Strand Stainless Wire Leader (40–60 lb)', 'stainless steel single strand wire fishing leader', 'Prevents instant bite-offs from barracuda fangs on both flats and offshore reefs.'),
            ('Saltwater Tube Lures for Barracuda (Green/Orange)', 'barracuda tube lures saltwater flats', 'High-speed skipping profile triggers fierce reaction strikes across shallow sand flats.'),
            ('Penn Battle III 4000 Saltwater Spinning Combo', 'Penn Battle III saltwater spinning combo 4000', 'Fast line retrieve keeps tube lures planing while smooth drag cushions blazing runs.'),
            ('Long-Nose Stainless Hook-Remover Pliers (9–11 in)', '11 inch long nose saltwater fishing pliers', 'Keeps fingers well clear of razor teeth during fast boatside hook removal.'),
        ],
    },
    '/species/burbot/': {
        'eyebrow': 'Pro tackle setup: burbot',
        'title': 'Night Ice-Fishing & Coldwater Tackle for Burbot',
        'intro': 'Glow-in-the-dark jigging spoons, sturdy medium-heavy ice combos, and headlamps built for after-dark winter burbot sessions.',
        'items': [
            ('Medium-Heavy Ice Fishing Rod & Reel Combo (32–36 in)', 'medium heavy ice fishing rod reel combo 36 inch', 'Strong backbone lifts heavy bottom-hugging burbot cleanly through deep winter ice holes.'),
            ('Glow-in-the-Dark Rattling Jigging Spoons (3/8–3/4 oz)', 'glow ice fishing jigging spoons rattling 1/2 oz', 'Pounds the mud or gravel bottom to call in nocturnal burbot with flash and vibration.'),
            ('UV Glow Lure Charge Flashlight & Waterproof Headlamp', 'waterproof fishing headlamp uv glow lure charger', 'Keeps glow lures bright and hands free during sub-freezing night bites.'),
            ('Heavy-Duty Ice Safety Picks & Insulated Grip Gloves', 'ice fishing safety picks waterproof winter gloves', 'Baseline personal safety and warm grip for late-night walks across frozen lakes.'),
        ],
    },
    '/species/wahoo/': {
        'eyebrow': 'Pro tackle setup: wahoo',
        'title': 'High-Speed Trolling & Wire-Leader Tackle for Wahoo',
        'intro': 'Heavy trolling lures, multi-strand wire leaders, and 50-class offshore outfits built to survive blistering 50+ mph wahoo strikes.',
        'items': [
            ('High-Speed Wahoo Trolling Lure Kit (Rigged)', 'high speed wahoo trolling lures rigged offshore', 'Tracks straight at 12–18 knots along offshore ledges and weedlines without blowing out.'),
            ('Cable & Single-Strand Stainless Wire Leader (90–275 lb)', 'stainless steel cable fishing leader wahoo trolling', 'Protects against razor-sharp wahoo teeth during violent initial strikes.'),
            ('Heavy-Duty Offshore Trolling Weight (16–32 oz)', 'high speed trolling weight lead wahoo inline', 'Keeps high-speed trolling lures running cleanly below surface chop.'),
            ('Heavy-Duty Offshore Crimping Pliers & Chafe Gear Kit', 'offshore fishing crimping tool sleeves kit', 'Builds reliable cable and heavy mono leader connections for pelagic runs.'),
        ],
    },
    '/species/roosterfish/': {
        'eyebrow': 'Pro tackle setup: roosterfish',
        'title': 'Surf & Inshore Popping Tackle for Roosterfish',
        'intro': 'Long-casting saltwater spinning combos, high-capacity 40 lb braid, and surface poppers matched to Baja and Central American surf zones.',
        'items': [
            ('Saltwater Surf & Inshore Spinning Combo (5000–6000)', 'saltwater spinning reel rod combo 6000 surf', 'High line capacity and sealed drag withstand blistering beach and panga runs.'),
            ('PowerPro Spectra Braided Line (40–50 lb)', 'PowerPro Spectra braided fishing line 40 lb', 'Launches heavy poppers and ranger lures beyond breaking coastal swells.'),
            ('Cupped Surface Poppers & Pencil Poppers (2–3 oz)', 'saltwater pencil popper lure roosterfish surf', 'High-speed surface commotion triggers aggressive chases along sandy beaches.'),
            ('Seaguar Blue Label Fluorocarbon Leader (40–60 lb)', 'Seaguar Blue Label fluorocarbon leader 50 lb', 'Resists rocky headland abrasion and tough jaw edges during long fights.'),
        ],
    },
    '/species/lingcod/': {
        'eyebrow': 'Pro tackle setup: lingcod',
        'title': 'Heavy Reef-Jigging & Swimbait Tackle for Lingcod',
        'intro': 'Stout jigging rods, heavy swimbaits, and abrasion-resistant mono leaders built to pull toothy Pacific lingcod out of rocky kelp structure.',
        'items': [
            ('Heavy-Action Saltwater Jigging Rod & Lever-Drag Reel', 'saltwater jigging rod conventional reel combo heavy', 'Immediate lifting power turns big lingcod away from jagged rock crevices.'),
            ('6–9 Inch Paddle-Tail Swimbaits with 4–8 oz Leadheads', 'lingcod swimbait jig heads 6 oz saltwater', 'Hugs rocky reef contours where ambush lingcod wait in strong current.'),
            ('Vertical Metal Reef Jigs (6–12 oz)', 'vertical saltwater metal jig lingcod rockfish 8 oz', 'Drops fast to deep offshore pinnacles with minimal drift bow.'),
            ('Heavy Monofilament Abrasion Leader (60–80 lb)', '60 lb monofilament fishing leader spool saltwater', 'Cushions sharp lingcod teeth and rocky bottom contact better than thin braid.'),
        ],
    },
    '/species/yellowtail-snapper/': {
        'eyebrow': 'Pro tackle setup: yellowtail snapper',
        'title': 'Light-Line Reef & Chum-Line Tackle for Yellowtail Snapper',
        'intro': 'Sensitive 3000–4000 spinning outfits, 15 lb fluorocarbon leaders, and micro jig heads matched to clear Florida Keys and Caribbean reefs.',
        'items': [
            ('Shimano Stradic or Penn Battle 3000–4000 Spinning Reel', 'saltwater spinning reel 3000 4000 inshore reef', 'Smooth bail and fine line lay let baits free-line naturally down the chum slick.'),
            ('Seaguar Blue Label Fluorocarbon Leader (12–20 lb)', 'Seaguar Blue Label fluorocarbon leader 15 lb', 'Low-visibility leader fools leader-shy yellowtail snapper in gin-clear reef water.'),
            ('Yellowtail Snapper Leadhead Jigs (1/8–1/4 oz)', 'yellowtail snapper jigs 1/8 oz 1/4 oz', 'Matches the slow sink rate of drifting chum pieces along the reef edge.'),
            ('Mesh Chum Bag & Stainless Reef Hook Remover', 'saltwater fishing chum bag mesh dehooker', 'Builds a steady reef chum slick and speeds up clean releases of undersized fish.'),
        ],
    },
    '/species/gag/': {
        'eyebrow': 'Pro tackle setup: gag grouper',
        'title': 'Bottom-Fishing & Deep-Diving Plug Tackle for Gag Grouper',
        'intro': 'Heavy conventional rods, 60–80 lb fluorocarbon leaders, and inline circle hooks built to wrench reef-hugging gag grouper off ledges.',
        'items': [
            ('Heavy Conventional Bottom-Fishing Rod & Reel Combo', 'heavy saltwater bottom fishing rod reel combo', 'High-drag torque stops gag grouper before they wedge into limestone ledges.'),
            ('Inline Non-Offset Circle Hooks (6/0–8/0)', 'inline non offset circle hooks 7/0 8/0 saltwater', 'Required in Gulf and South Atlantic reef fisheries for clean corner hooksets.'),
            ('Deep-Diving Lipped Trolling Plugs (20–30 ft)', 'deep diving saltwater trolling plug grouper 30 ft', 'Reaches hard-bottom ledges when trolling shallow Gulf rocks and channels.'),
            ('Fish Descending Device & Reef Venting Kit', 'fish descending device barotrauma reef grouper', 'Safely returns out-of-season or undersized gag grouper from deep reef structure.'),
        ],
    },
    '/species/grey-snapper/': {
        'eyebrow': 'Pro tackle setup: gray (mangrove) snapper',
        'title': 'Structure & Finesse Tackle for Gray (Mangrove) Snapper',
        'intro': 'Medium-fast spinning combos, clear 20 lb fluorocarbon leaders, and small knocker-rig terminal tackle built for docks, bridges, and reefs.',
        'items': [
            ('Inshore Medium-Fast Spinning Rod & Reel Combo (3000)', 'inshore saltwater spinning rod reel combo 3000', 'Crisp tip detects light snapper taps around mangrove roots and dock pilings.'),
            ('Seaguar Blue Label Fluorocarbon Leader (20–25 lb)', 'Seaguar Blue Label fluorocarbon leader 20 lb', 'Combines clear-water invisibility with abrasion protection against barnacles.'),
            ('Live-Bait Octopus & Inline Circle Hooks (1/0–3/0)', 'live bait saltwater hooks 1/0 2/0 circle octopus', 'Compact hook size hides cleanly inside live shrimp or pilchards for wary snapper.'),
            ('Sliding Egg Sinkers & Fluorocarbon Rigging Kit (1/4–1 oz)', 'egg sinker fishing weights kit 1/2 oz saltwater', 'Builds free-sliding knocker and Carolina rigs for bridge pilings and nearshore patch reefs.'),
        ],
    },
    '/species/southern-flounder/': {
        'eyebrow': 'Pro tackle setup: southern flounder',
        'title': 'Bottom-Dragging Jig & Carolina-Rig Tackle for Southern Flounder',
        'intro': 'Sensitive medium spinning rods, scented soft plastics, and sliding Carolina rigs built for muddy channels, marsh drains, and sandy drop-offs.',
        'items': [
            ('7 ft Medium-Fast Inshore Spinning Rod & 2500–3000 Reel', '7 ft medium fast inshore spinning rod reel combo', 'Transmits subtle flatfish thumps while dragging jigs slowly across soft bottom.'),
            ('Scented Soft-Plastic Swimming Mullet & Curl-Tail Grubs', 'saltwater scented soft plastic swimming mullet flounder', 'Slow tail action calls ambush flounder off marsh points and channel edges.'),
            ('1/4–1/2 oz Round & Swim-Head Jigheads', 'saltwater jig heads 1/4 oz 3/8 oz inshore', 'Keeps soft plastics ticking along sand and mud contours in moving tide.'),
            ('Egg Sinkers, Glass Beads & Wide-Gap Live-Bait Hooks', 'carolina rig fishing kit egg sinkers hooks', 'Classic bottom rig for slow-dragging live mud minnows or finger mullet.'),
        ],
    },
    '/species/california-flounder/': {
        'eyebrow': 'Pro tackle setup: California halibut',
        'title': 'Drift-Bait & Bounce-Ball Tackle for California Halibut',
        'intro': 'Sensitive baitcasting or spinning setups, trap-rig treble stingers, and surf swimbaits built for sandy California bays and kelp-edge drifts.',
        'items': [
            ('7–8 ft Medium-Heavy Inshore Baitcasting or Spinning Rod', '7 ft 6 in inshore saltwater fishing rod medium heavy', 'Soft tip lets halibut inhale live anchovies or sardines before setting the hook.'),
            ('4–5 Inch Paddle-Tail Swimbaits & 1/2–1 oz Leadheads', 'california halibut swimbait jig head 3/4 oz', 'Covers sandy surf troughs and harbor channels cleanly on steady retrieves.'),
            ('Torpedo Sinkers & Three-Way Drift Rig Terminal Kit', 'torpedo fishing sinkers 2 oz 4 oz saltwater', 'Holds live-bait dropper-loop and bounce-ball rigs cleanly near sandy bottom.'),
            ('Rubber-Mesh Folding Boat Landing Net', 'rubber mesh saltwater boat landing net halibut', 'Wide hoop secures thrashing flatfish boatside without tangling stinger hooks.'),
        ],
    },
    '/species/atlantic-spanish-mackerel/': {
        'eyebrow': 'Pro tackle setup: Atlantic Spanish mackerel',
        'title': 'Fast-Retrieve Spoon & Plug Tackle for Spanish Mackerel',
        'intro': 'High-speed spinning reels, flashy metal jigs, and light wire or heavy fluorocarbon leaders built for fast-moving coastal bait blitzes.',
        'items': [
            ('High-Speed Saltwater Spinning Reel (3000–4000)', 'high speed saltwater spinning reel 3000 4000', 'High gear ratio keeps spoons and jigs zipping fast enough to trigger strikes.'),
            ('Silver Metal Casting Spoons & Glass Minnow Jigs (1/2–1 oz)', 'spanish mackerel casting spoons metal jigs 3/4 oz', 'Casts long distances into surface-feeding schools off piers, inlets, and beaches.'),
            ('40–50 lb Fluorocarbon or Light Titanium Wire Leader', '40 lb fluorocarbon leader saltwater mackerel', 'Reduces cut-offs from needle-sharp teeth without killing lure action.'),
            ('Long-Nose Stainless Dehooking Pliers', 'long nose stainless saltwater fishing pliers', 'Keeps fingers safe from sharp mackerel teeth during rapid catch-and-release.'),
        ],
    },
    '/species/atlantic-mackerel/': {
        'eyebrow': 'Pro tackle setup: Atlantic mackerel',
        'title': 'Sabiki Rig & Light-Spinning Tackle for Atlantic Mackerel',
        'intro': 'Multi-hook mackerel feather rigs, compact casting tins, and medium spinning rods built for New England and North Atlantic piers, rocks, and boats.',
        'items': [
            ('Mackerel Sabiki & Feather Rig Assortment (Size 4–1/0)', 'mackerel sabiki feather fishing rigs saltwater', 'Matches schooling sand eels and herring to load baitwells or dinner coolers quickly.'),
            ('1–2 oz Chrome Diamond Jigs & Casting Tins', 'chrome diamond jig saltwater mackerel 1 oz', 'Anchors the bottom of a sabiki string or fishes solo on light casting tackle.'),
            ('7 ft Medium Saltwater Spinning Rod & Reel Combo', '7 ft medium saltwater spinning rod reel combo', 'Handles multiple hooked mackerel cleanly from piers, jetties, or drifting skiffs.'),
            ('Insulated Soft Cooler Bag for Ice Slurry', 'insulated fishing cooler bag saltwater soft', 'Chills oily mackerel rapidly on ice to preserve firm texture for table fare or bait.'),
        ],
    },
    '/species/snakehead/': {
        'eyebrow': 'Pro tackle setup: northern snakehead',
        'title': 'Heavy-Cover Frog & Braid Tackle for Snakehead',
        'intro': 'Heavy-action casting rods, 50–65 lb braided line, and hollow-body frogs built to haul aggressive snakeheads out of thick lily pads and grass.',
        'items': [
            ('7 ft 3 in Heavy-Action Baitcasting Rod & Reel Combo', 'heavy action frog baitcasting rod reel combo', 'Locks down drag and drives heavy frog hooks through bony snakehead jaws.'),
            ('PowerPro Spectra Braided Line (50–65 lb)', 'PowerPro Spectra braided fishing line 50 lb', 'Slices cleanly through matted spatterdock, hydrilla, and tidal marsh grass.'),
            ('Hollow-Body Topwater Frogs & Weedless Swimbaits', 'hollow body topwater frog fishing lures snakehead', 'Walks over heavy vegetation where ambush snakeheads hide in shallow tidal creeks.'),
            ('Heavy-Duty Fish Grips & Long-Nose Pliers', 'stainless fish lip grip long nose pliers', 'Controls thrashing, sharp-toothed fish safely during hook removal.'),
        ],
    },
    '/species/guadalupe-bass/': {
        'eyebrow': 'Pro tackle setup: Guadalupe bass',
        'title': 'Hill Country Creek & River Tackle for Guadalupe Bass',
        'intro': 'Light spinning or 5-weight fly outfits, crawfish crankbaits, and wet-wading sandals matched to clear limestone Texas Hill Country streams.',
        'items': [
            ('6 ft 6 in Medium-Light Spinning Rod & 2000–2500 Reel', 'medium light spinning rod reel combo 6 ft 6 in', 'Delivers accurate short-range casts to limestone eddies and cypress roots.'),
            ('Compact Crawfish Crankbaits & Ned-Rig Soft Plastics', 'ned rig jig heads finesse crawfish lures bass', 'Matches native creek forage in clear Guadalupe, Blanco, and Llano river runs.'),
            ('6–8 lb Fluorocarbon Fishing Line Spool', '8 lb fluorocarbon fishing line clear creek', 'Stays low-visibility in gin-clear spring-fed currents while resisting limestone rock.'),
            ('Quick-Dry River Wet-Wading Shoes', 'river wet wading shoes fishing grip', 'Grippy soles stabilize wet-wading anglers across slick Hill Country bedrock.'),
        ],
    },
    '/species/lake-whitefish/': {
        'eyebrow': 'Pro tackle setup: lake whitefish',
        'title': 'Ice-Jigging & Light-Line Tackle for Lake Whitefish',
        'intro': 'Sensitive medium-light ice combos, fluorocarbon leaders, and small rattling spoons built for soft-mouthed winter lake whitefish.',
        'items': [
            ('Medium-Light Ice Fishing Rod & Inline Reel (28–32 in)', 'medium light ice fishing rod reel combo sensitive', 'Soft tip absorbs headshakes without tearing hooks out of delicate whitefish mouths.'),
            ('Small Rattling Jigging Spoons & Swedish Pimples (1/4–3/8 oz)', 'ice fishing jigging spoons whitefish 1/4 oz', 'Flashes and thumps bottom silt to draw cruising winter schools into view.'),
            ('6–8 lb Fluorocarbon Ice Leader Spool', '6 lb fluorocarbon fishing line ice leader', 'Virtually invisible in clear Great Lakes bays like Green Bay and Lake Simcoe.'),
            ('Compact Ice Fishing Flasher / Sonar & Skimmer Scoop', 'ice fishing hole skimmer scoop safety picks', 'Keeps ice holes clear and pairs with flashers to track suspended whitefish bites.'),
        ],
    },
    '/species/european-sea-bass/': {
        'eyebrow': 'Pro tackle setup: European sea bass',
        'title': 'Estuary & Rocky-Coast Lure Tackle for European Sea Bass',
        'intro': '8–9 ft lure spinning rods, weedless soft paddletails, and sleek surface walkers matched to Atlantic and English Channel tide rips.',
        'items': [
            ('8–9 ft Medium Saltwater Lure Spinning Rod & 3000–4000 Reel', '9 ft saltwater lure spinning rod reel combo 4000', 'Long blank launches slender minnow plugs and soft plastics into coastal surf rips.'),
            ('Weedless Soft-Plastic Sand Eels & Paddletail Lures', 'weedless soft plastic sand eel sea bass lures', 'Glides cleanly over kelp beds and rocky gullies where sea bass ambush baitfish.'),
            ('Slender Topwater Walk-the-Dog Plugs & Shallow Minnows', 'saltwater walk the dog topwater lure sea bass', 'Draws explosive dawn and dusk strikes over shallow estuaries and sandbars.'),
            ('15–20 lb Braided Mainline & 15 lb Fluorocarbon Leader', '20 lb braided fishing line fluorocarbon leader', 'Maximizes casting distance in coastal crosswinds while resisting barnacle abrasion.'),
        ],
    },
    '/species/european-perch/': {
        'eyebrow': 'Pro tackle setup: European perch',
        'title': 'Finesse Dropshot & Light-Lure Tackle for European Perch',
        'intro': 'Sensitive ultralight spinning rods, 6–8 lb fluorocarbon leaders, and compact soft-plastic shad rigs built for clear canals, lakes, and rivers.',
        'items': [
            ('Ultralight-to-Light Spinning Rod & 1000–2000 Reel Combo', 'ultralight finesse spinning rod reel combo 2000', 'Detects subtle canal and drop-off perch taps on light jig heads and dropshot rigs.'),
            ('Dropshot Hooks, Pencil Weights & 2–3 in Soft Shads', 'dropshot fishing rig kit hooks weights soft shad', 'Suspends small minnow imitations right in front of schooling perch along pilings.'),
            ('6–8 lb Fluorocarbon Leader & Micro Braided Mainline', '8 lb fluorocarbon leader braided fishing line', 'Pairs zero-stretch sensitivity with near-invisible terminal stealth in clear water.'),
            ('Compact Inline Spinners & Micro Crankbaits (1/8–1/4 oz)', 'inline spinner lures micro crankbait perch kit', 'Covers weed edges and harbor walls quickly when perch chase fry.'),
        ],
    },
    '/species/goldfish/': {
        'eyebrow': 'Pro tackle setup: feral goldfish & pond carp',
        'title': 'Ultralight Float & Panfish Tackle for Pond Goldfish',
        'intro': 'Soft-tip ultralight rods, fine wire hooks, and sensitive quill floats matched to shy, small-mouthed feral goldfish in warm ponds and canals.',
        'items': [
            ('Ultralight 5 ft 6 in–6 ft 6 in Panfish Spinning Combo', 'ultralight panfish spinning rod reel combo 6 ft', 'Protects light 2–4 lb monofilament and cushions sudden short runs.'),
            ('Barbless Fine-Wire Micro Hooks (Sizes #12–#16)', 'barbless fine wire panfish hooks size 14 16', 'Fits tiny mouths cleanly for easy catch-and-release or selective removal.'),
            ('Sensitive Slip Bobbers & Split-Shot Weight Assortment', 'sensitive quill slip bobber float split shot kit', 'Registers delicate nibbles immediately in still park ponds and slow ditches.'),
            ('2–4 lb Clear Monofilament Line & Rubber-Mesh Landing Net', '4 lb clear monofilament line rubber landing net', 'Keeps presentation natural and handles fish gently without tangling fins.'),
        ],
    },
    '/species/grass-carp/': {
        'eyebrow': 'Pro tackle setup: grass carp',
        'title': 'Medium-Heavy Stalking & Surface Tackle for Grass Carp',
        'intro': 'Long forgiving rods, strong 15–20 lb line, and sturdy short-shank hooks built to absorb explosive bank-side grass carp runs.',
        'items': [
            ('7 ft 6 in–9 ft Medium-Heavy Carp or Spinning Combo', 'medium heavy carp spinning rod reel combo', 'Long progressive blank cushions blistering first runs without pulling small hooks.'),
            ('Strong Short-Shank Carp Hooks (Sizes #4–#6)', 'carp fishing hooks size 4 6 strong short shank', 'Holds firm in tough rubbery lips during prolonged shoreline battles.'),
            ('15–20 lb Braided Mainline & 15 lb Fluorocarbon Leader', '20 lb braided fishing line 15 lb fluorocarbon', 'Cuts through submerged weeds while keeping terminal tackle discreet in clear shallows.'),
            ('Wide Rubber-Mesh Landing Net & Polarized Sunglasses', 'wide rubber fishing landing net polarized glasses', 'Helps spot cruising fish along vegetated banks and land heavy carp safely.'),
        ],
    },
    '/species/king-george-whiting/': {
        'eyebrow': 'Pro tackle setup: King George whiting',
        'title': 'Estuary Sand-Flat & Light-Paternoster Tackle for Whiting',
        'intro': 'Whiting-tip light spinning rods, long-shank hooks, and running ball sinkers matched to southern Australian seagrass beds and sand holes.',
        'items': [
            ('7 ft Light-Action Estuary Spinning Rod & 2500 Reel', '7 ft light saltwater spinning rod reel combo 2500', 'Soft tip telegraphs rapid whiting taps without spooking fish on the pick-up.'),
            ('Long-Shank Whiting Hooks (Sizes #4–#6) & Red Tubing', 'long shank fishing hooks size 4 6 bait', 'Makes unhooking slender-mouthed whiting clean and adds subtle visual attraction.'),
            ('Running Ball Sinkers, Brass Swivels & 8–10 lb Leader', 'fishing egg ball sinker assortment swivel kit', 'Keeps pipi or squid strips drifting naturally across tidal sand channels.'),
            ('Insulated Catch Cooler Bag & Precision Fillet Knife', 'insulated fishing cooler bag 7 inch fillet knife', 'Chills delicate white fillets immediately in the boat for prime table quality.'),
        ],
    },
    '/species/ladyfish/': {
        'eyebrow': 'Pro tackle setup: ladyfish',
        'title': 'Light Inshore & Dock-Light Tackle for Ladyfish',
        'intro': 'Fast 7 ft medium-light spinning combos, abrasion-resistant 20 lb fluorocarbon leaders, and flashy jigs built for acrobatic coastal flats.',
        'items': [
            ('7 ft Medium-Light Inshore Spinning Rod & 2500–3000 Reel', 'medium light inshore saltwater spinning combo 3000', 'Handles blazing aerial leaps along passes, bridges, and warm flats.'),
            ('1/4–3/8 oz Soft-Plastic Paddle Tails & Bucktail Jigs', 'inshore saltwater paddle tail swimbait jig head kit', 'Draws nonstop strikes when retrieved fast through baitfish schools.'),
            ('20–25 lb Fluorocarbon Shock Leader Spool', '20 lb fluorocarbon leader saltwater fishing', 'Prevents rasp-like ladyfish jaws from fraying through light braided mainline.'),
            ('Barbless-Ready Needle-Nose Pliers & Rubber Landing Net', 'saltwater stainless needle nose fishing pliers', 'Speeds up safe boatside releases without touching slimy thrashing fish.'),
        ],
    },
    '/species/murray-cod/': {
        'eyebrow': 'Pro tackle setup: Murray cod',
        'title': 'Heavy Baitcasting & Big-Lure Tackle for Murray Cod',
        'intro': 'Stout baitcasting combos, 30–50 lb braid, and deep-diving timber crankbaits or noisy surface paddlers built for snag-choked Australian rivers.',
        'items': [
            ('Heavy Baitcasting Rod & Low-Profile Reel (200–300 Size)', 'heavy baitcasting rod reel combo 300 muskie cod', 'Delivers the torque needed to turn heavy cod away from submerged red-gum snags.'),
            ('Deep-Diving Timber Crankbaits & Surface Paddler Lures', 'deep diving crankbait topwater crawler lure big fish', 'Calls territorial ambush predators out of shadowed willow banks and log jams.'),
            ('30–50 lb Braided Mainline & 40–60 lb Monofilament Leader', '50 lb braided fishing line 50 lb mono leader', 'Withstands rough drowned timber and raspy jaw pads during heavy hooksets.'),
            ('Large Rubber-Mesh Cradle Net & Heavy Split-Ring Pliers', 'large rubber landing net muskie pike heavy', 'Supports long, heavy native fish horizontally in the water during quick releases.'),
        ],
    },
    '/species/pacific-cod/': {
        'eyebrow': 'Pro tackle setup: Pacific cod',
        'title': 'North Pacific Bottom-Jigging Tackle for Pacific Cod',
        'intro': 'Medium-heavy boat jigging rods, 40–50 lb braided line, and 6–12 oz leadhead jigs built for deep gravel banks and rocky shelves.',
        'items': [
            ('6 ft 6 in–7 ft Medium-Heavy Boat Jigging Rod & Reel', 'saltwater vertical jigging rod conventional reel', 'Maintains direct bottom contact in strong North Pacific currents and 150–400 ft depths.'),
            ('Heavy Saltwater Metal Jigs & Leadhead Grub Rigs (6–12 oz)', 'heavy saltwater jig 8 oz cod halibut lure', 'Drops straight to deep benthic schools and triggers reaction strikes on the lift.'),
            ('40–50 lb Braided Mainline & 50 lb Fluorocarbon Leader', '50 lb braided saltwater fishing line fluorocarbon', 'Cuts water drag so lighter jigs stay vertical over rocky bottom structure.'),
            ('Fish Descending Device & Heavy Bottom-Fishing Rig Kit', 'fish descending device barotrauma saltwater release', 'Recompresses released rockfish and deep bottom bycatch safely back to depth.'),
        ],
    },
    '/species/roach/': {
        'eyebrow': 'Pro tackle setup: common roach',
        'title': 'Match Float & Light-Feeder Tackle for Common Roach',
        'intro': '11–13 ft light float rods, fine 2–4 lb line, and delicate waggler floats built for shy-biting silverfish in rivers, canals, and stillwaters.',
        'items': [
            ('11–12 ft Light Match Float or Coarse Spinning Rod', 'light action float fishing rod coarse match', 'Long forgiving blank casts featherweight rigs smoothly and prevents hook pulls.'),
            ('Crystal Waggler & Stick Float Assortment with Split Shot', 'waggler fishing floats kit split shot weights', 'Shows the faintest lift bites from cautious roach in calm or flowing water.'),
            ('Fine-Wire Barbless Coarse Hooks (Sizes #16–#20)', 'barbless coarse fishing hooks size 16 18', 'Presents single maggots, hemp, or bread punch naturally on fine hooklengths.'),
            ('Disgorger Set & Soft Micro-Mesh Landing Net', 'fishing hook disgorger tool micro mesh landing net', 'Unhooks small-mouthed silverfish cleanly and protects delicate scales.'),
        ],
    },
    '/species/sablefish/': {
        'eyebrow': 'Pro tackle setup: sablefish (black cod)',
        'title': 'Deep-Drop Saltwater Tackle for Sablefish',
        'intro': 'High-capacity conventional reels, low-drag 50–65 lb braid, and glow-skirted deep-drop circle-hook rigs engineered for 600–1,500 ft canyon slopes.',
        'items': [
            ('High-Capacity Deep-Drop Conventional Reel & Boat Rod', 'deep drop saltwater fishing rod reel heavy', 'Handles heavy sinkers and long vertical retrieves from deep continental shelves.'),
            ('50–65 lb Multicolor Metered Braided Mainline (500+ yd)', 'metered multicolor braided fishing line 65 lb', 'Tracks exact depth and minimizes current bow far below the boat.'),
            ('Glow Deep-Drop Rigs with 5/0–7/0 Circle Hooks & LED Lights', 'deep drop fishing rig glow circle hook led light', 'Attracts deep-water sablefish in pitch-black depths while promoting clean corner hooksets.'),
            ('Heavy Deep-Drop Lead Weights (2–4 lb) & Terminal Swivels', 'heavy deep drop fishing weights ball bearing swivels', 'Holds bottom steadily on steep Pacific canyon edges without twisting mainline.'),
        ],
    },
    '/species/suwannee-bass/': {
        'eyebrow': 'Pro tackle setup: Suwannee bass',
        'title': 'Spring-Fed River & Crawfish Tackle for Suwannee Bass',
        'intro': 'Medium-light casting or spinning rods, crawfish-colored jigs, and 8–10 lb fluorocarbon matched to clear tannin-and-spring Florida and Georgia rivers.',
        'items': [
            ('6 ft 6 in–7 ft Medium-Light River Spinning Rod & 2500 Reel', 'medium light spinning rod reel combo 2500 bass', 'Delivers pinpoint casts into limestone shoals and spring-run eddies.'),
            ('Finesse Crawfish Jigs & Ned-Rig Soft Plastics (1/8–1/4 oz)', 'finesse crawfish bass jig 1/4 oz ned rig', 'Imitates the crayfish that make up the majority of Suwannee bass forage.'),
            ('8–10 lb 100% Fluorocarbon Fishing Line Spool', '10 lb fluorocarbon fishing line clear water', 'Stays low-visibility in clear spring runs while shrugging off sharp limestone edges.'),
            ('Polarized Amber-Lens Sunglasses & Barbless-Ready Pliers', 'polarized amber fishing sunglasses river', 'Cuts surface glare across limestone ledges so you can spot staging river bass.'),
        ],
    },
    '/species/white-perch/': {
        'eyebrow': 'Pro tackle setup: white perch',
        'title': 'Brackish Estuary & Lake Jigging Tackle for White Perch',
        'intro': 'Light spinning combos, tandem shad darts, and inline spinners matched to schooling tidal-river and reservoir white perch.',
        'items': [
            ('6 ft 6 in Light-Action Spinning Rod & 1500–2000 Reel', 'light action spinning rod reel combo 2000', 'Loads cleanly for small 1/16–1/4 oz jigs and makes every schooling fish fun.'),
            ('Small Blade Baits, Shad Darts & Inline Spinners (1/8 oz)', 'shad dart jigs inline spinner lures perch kit', 'Finds aggressive schools holding on tidal bridge pilings, humps, and creek mouths.'),
            ('Bottom-Rig Bloodworm Hooks (#6–#8) & 1/2–1 oz Sinkers', 'top and bottom fishing rig size 6 hooks', 'Keeps natural bait right in the strike zone along channel drop-offs.'),
            ('6–8 lb Monofilament or Fluorocarbon & Compact Cooler', '8 lb monofilament fishing line compact cooler', 'Handles abrasion around oyster shells and keeps sweet fillets fresh on ice.'),
        ],
    },
    '/species/zander/': {
        'eyebrow': 'Pro tackle setup: zander',
        'title': 'Fast-Action Jigging & Vertical Tackle for Zander',
        'intro': 'Extra-fast medium spinning rods, sensitive 12–15 lb braid, and slender paddle-tail shads built to punch through hard zander jaws in low light.',
        'items': [
            ('7 ft–8 ft Fast-Action Medium Jigging Rod & 2500–3000 Reel', 'fast action medium spinning rod jigging 7 ft 6 in', 'Crisp backbone drives single jig hooks home on subtle dusk and drop-off taps.'),
            ('3.5–5 in Slender Paddle-Tail Shads & 3/8–5/8 oz Jig Heads', 'slender paddle tail soft plastic shad lures jig heads', 'Matches narrow river baitfish while hugging deep channel edges cleanly.'),
            ('12–15 lb Braided Mainline & 15–20 lb Fluorocarbon Leader', '15 lb braided fishing line 20 lb fluorocarbon leader', 'Transmits featherlight bottom strikes while shielding against sharp canine teeth.'),
            ('Long-Nose Dehooking Pliers & Waterproof Dawn/Dusk Headlamp', 'long nose fishing pliers waterproof headlamp', 'Safely unhooks toothy zander during prime twilight and after-dark feeding windows.'),
        ],
    },
    '/species/alligator-gar/': {
        'eyebrow': 'Pro tackle setup: alligator gar',
        'title': 'Heavy Wire-Leader & Free-Spool Tackle for Alligator Gar',
        'intro': 'Heavy-action baitcasting combos, 65–80 lb braid, and kink-resistant steel wire leaders handle long soaking runs and bony jaws without cut-offs.',
        'items': [
            ('7 ft–8 ft Heavy Conventional or Catfish Rod & Baitfeeder Reel', 'heavy action catfish rod baitfeeder reel combo', 'Lets gar run cleanly with cut bait before you engage the spool and drive a solid hookset.'),
            ('65–80 lb Braided Mainline & 100 lb Coated Steel Wire Leader', '80 lb braided fishing line 100 lb steel wire leader', 'Resists jagged gar teeth and submerged cypress roots along slow river bends and bayous.'),
            ('Heavy-Wire 4/0–6/0 Treble or Inline Circle Hooks & Large Floats', 'heavy duty 4/0 treble hooks large slip float gar', 'Suspends natural cut shad or carp cleanly off muddy river bottoms.'),
            ('Long-Reach Heavy Dehooking Pliers & Cut-Resistant Landing Gloves', 'long reach stainless fishing hook remover pliers gloves', 'Protects your hands during safe boatside catch-and-release of trophy gar.'),
        ],
    },
    '/species/arapaima/': {
        'eyebrow': 'Pro tackle setup: arapaima',
        'title': 'Heavy-Duty Amazon Swimbaits & Fly Tackle for Arapaima',
        'intro': 'Reinforced 80–100 lb braided outfits, single-hook jungle swimbaits, and 11–12 wt fly gear built to survive violent gill-plate shakes and submerged timber.',
        'items': [
            ('Heavy-Action Travel Rod & High-Drag 6000–8000 Reel', 'heavy travel fishing rod 8000 saltwater spinning reel', 'Packs cleanly for remote Amazon basin lodges while delivering steady stopping power.'),
            ('80–100 lb Braided Mainline & 100 lb Fluorocarbon Shock Leader', '80 lb braided fishing line 100 lb fluorocarbon leader', 'Protects against rough gill plates and sunken rainforest branches during blistering runs.'),
            ('7–9 in Reinforced Single-Hook Swimbaits & Jungle Poppers', 'heavy duty swimbait single hook amazon peacock arapaima', 'Upgraded split rings and strong inline single hooks hold up under crushing jaw pressure.'),
            ('11–12 wt Saltwater Fly Rod, Tropical Floating Line & Baitfish Flies', '12wt fly rod tropical floating fly line tarpon arapaima', 'Delivers large 6-inch articulated streamers accurately to rolling fish in calm oxbow lagoons.'),
        ],
    },
    '/species/atlantic-goliath-grouper/': {
        'eyebrow': 'Pro tackle setup: atlantic goliath grouper',
        'title': 'Heavy Reef Catch-and-Release Tackle for Goliath Grouper',
        'intro': 'Stand-up 80–130 lb conventional rigs, non-offset circle hooks, and rapid reef-release gear built to turn massive reef fish quickly and release them safely.',
        'items': [
            ('Stand-Up 80–130 lb Conventional Boat Rod & Lever-Drag Reel', 'stand up 80 lb offshore conventional rod lever drag reel', 'Delivers immediate locked-down lift to keep grouper out of wrecks and bridge pilings.'),
            ('130–200 lb Hollow-Core Braid & 200–300 lb Monofilament Leader', '130 lb braided fishing line 200 lb mono leader', 'Withstands jagged barnacles, wreck steel, and abrasive coral structure.'),
            ('12/0–16/0 Non-Offset Inline Circle Hooks & Heavy Fighting Belt', '16/0 inline circle hooks offshore fighting belt', 'Promotes clean jaw-corner hooksets and supports your hips on heavy vertical pulls.'),
            ('Heavy-Duty Descending Device & Long-Handle Dehooker', 'heavy duty fish descending device offshore dehooker', 'Helps return protected deep-reef grouper safely to bottom pressure after quick boatside release.'),
        ],
    },
    '/species/atlantic-halibut/': {
        'eyebrow': 'Pro tackle setup: atlantic halibut',
        'title': 'Deep-Drop Jigging & Circle-Hook Tackle for Atlantic Halibut',
        'intro': 'Stout slow-pitch or boat jigging rods, 65–80 lb braid, and heavy spreader-bar rigs built to hold bottom in deep North Atlantic current.',
        'items': [
            ('Heavy Boat Jigging Rod & High-Capacity Two-Speed Lever-Drag Reel', 'heavy boat jigging rod two speed lever drag reel', 'Handles 16–32 oz lead weights and shifts into low gear for steady lifts off deep shelves.'),
            ('65–80 lb Braided Mainline & 150–200 lb Heavy Mono Leader', '80 lb braided fishing line 150 lb mono leader', 'Cuts strong deepwater tide sweep while resisting bottom abrasion and sharp teeth.'),
            ('12/0–16/0 Inline Circle Hooks, Heavy Jigs & Spreader Bars', 'halibut spreader bar 14/0 circle hooks heavy jig', 'Presents whole herring or mackerel cleanly near gravelly banks and deep drop-offs.'),
            ('Heavy-Duty Aluminum Pliers & Waterproof Thermal Deck Gloves', 'saltwater aluminum fishing pliers waterproof thermal gloves', 'Keeps hands functional in cold North Atlantic spray when rigging heavy terminal tackle.'),
        ],
    },
    '/species/black-marlin/': {
        'eyebrow': 'Pro tackle setup: black marlin',
        'title': 'Heavy Trolling & Live-Bait Tackle for Black Marlin',
        'intro': '50W–130W two-speed lever-drag outfits, wind-on leaders, and skirted trolling plugs built for blistering bluewater runs and reef-edge live-bait drops.',
        'items': [
            ('50W–80W Two-Speed Offshore Trolling Reel & Bent-Butt Rod', '50w two speed offshore trolling reel bent butt rod', 'Provides smooth high-drag heat dissipation and deep line capacity for long greyhounding runs.'),
            ('80–130 lb Braided Backing, Mono TopsShot & 200–400 lb Wind-On Leader', 'wind on leader 200 lb 300 lb offshore marlin', 'Lets the wireman handle big billfish cleanly at the transom for quick safe release.'),
            ('10–14 in Skirted Marlin Trolling Lures & 10/0–12/0 Circle Hooks', 'skirted marlin trolling lures 11/0 inline circle hooks', 'Creates bold surface smoke trails offshore or rigs live scad and tuna along reef drop-offs.'),
            ('Stand-Up Harness, Fighting Belt & Heavy-Duty Leader Gloves', 'offshore stand up fishing harness leader gloves', 'Transfers heavy drag pressure to your legs and protects hands when bill-handling fish.'),
        ],
    },
    '/species/bowfin/': {
        'eyebrow': 'Pro tackle setup: bowfin',
        'title': 'Weedless Heavy-Cover Tackle for Bowfin',
        'intro': 'Medium-heavy fast rods, 30–50 lb braided line, and durable chatterbaits or spinnerbaits hold up to violent strikes and teeth in thick cypress sloughs.',
        'items': [
            ('7 ft Medium-Heavy Casting or Spinning Rod & 3000–4000 Reel', '7ft medium heavy baitcasting rod reel combo', 'Provides the backbone to horse hard-fighting bowfin out of lily pads and submerged timber.'),
            ('30–50 lb Braided Mainline & 20–30 lb Fluorocarbon or Light Wire Leader', '40 lb braided fishing line 25 lb fluorocarbon leader', 'Slices through thick aquatic vegetation and resists sharp conical bowfin teeth.'),
            ('3/8–1/2 oz Vibrating Jigs, Inline Spinners & Cut-Bait Circle Hooks', 'chatterbait vibrating jig inline spinner lures bass pike', 'Triggers aggressive reaction strikes in tannic, low-visibility backwaters and oxbows.'),
            ('Heavy-Duty Long-Nose Pliers & Rubber-Mesh Landing Net', 'long nose fishing pliers rubber mesh landing net', 'Safely controls thrashing fish and removes hooks cleanly away from sharp jaws.'),
        ],
    },
    '/species/bull-trout/': {
        'eyebrow': 'Pro tackle setup: bull trout',
        'title': 'Single-Barbless Streamer & River Tackle for Bull Trout',
        'intro': '6–8 wt fly rods, medium-fast spinning outfits, and single barbless hooks match strict coldwater catch-and-release rules across Pacific Northwest and Rocky Mountain rivers.',
        'items': [
            ('9 ft 7 wt or 8 wt Fly Rod & Sink-Tip Fly Line', '9ft 7wt fly rod sink tip fly line streamer', 'Casts large sculpin and whitefish streamers deep into glacial pools and boulder pockets.'),
            ('7 ft Medium-Fast Spinning Rod & 2500–3000 Reel', '7ft medium fast spinning rod 2500 reel trout', 'Delivers casting spoons and minnow plugs accurately across broad coldwater rivers.'),
            ('Single Barbless Replacement Hooks & Articulated Streamer Flies', 'single barbless inline replacement hooks streamer flies', 'Meets selective-gear catch-and-release regulations and protects threatened native char.'),
            ('Rubber-Mesh Wading Net & Studded Breathable Chest Waders', 'rubber mesh trout wading net studded wading boots', 'Keeps fish submerged during unhooking and grips slick glacial cobble safely.'),
        ],
    },
    '/species/dolly-varden/': {
        'eyebrow': 'Pro tackle setup: dolly varden',
        'title': 'River Drift, Egg-Pattern & Light-Tackle Setup for Dolly Varden',
        'intro': '5–6 wt fly rods, light-to-medium spinning tackle, and bead or flesh-fly drift rigs excel behind spawning Pacific salmon in coastal streams.',
        'items': [
            ('9 ft 5 wt or 6 wt Fly Rod & Weight-Forward Floating Line', '9ft 6wt fly rod floating fly line combo', 'Mends cleanly across swift gravel runs while fighting sea-run char on light tippet.'),
            ('6 ft 6 in–7 ft Light-to-Medium Spinning Rod & 2000–2500 Reel', '7ft light medium spinning rod 2500 reel trout', 'Casts 1/8–1/4 oz spoons and inline spinners cleanly in clear coastal rivers and estuaries.'),
            ('6–8 mm Drift Beads, Barbless Octopus Hooks (#6–#8) & Flesh Flies', 'fishing drift beads 8mm barbless hooks salmon trout', 'Matches drifting salmon eggs cleanly when dollies stack behind redds.'),
            ('Breathable Stockingfoot Waders & Waterproof Pack', 'breathable stockingfoot chest waders waterproof sling pack', 'Keeps you dry and organized through rainy coastal Alaska and British Columbia streams.'),
        ],
    },
    '/species/golden-dorado/': {
        'eyebrow': 'Pro tackle setup: golden dorado',
        'title': 'Wire-Leader Casting & Fly Tackle for Golden Dorado',
        'intro': 'Medium-heavy fast casting rods, 8–9 wt fly gear, and supple 30–40 lb bite wire stand up to bone-crushing strikes and acrobatic leaps in South American rivers.',
        'items': [
            ('6 ft 6 in–7 ft Medium-Heavy Casting Rod & High-Speed Baitcaster', 'medium heavy baitcasting rod high speed reel combo', 'Makes pinpoint bank casts into logjams and picks up slack fast during explosive jumps.'),
            ('40–50 lb Braided Mainline & 30–40 lb Knotable Titanium Bite Wire', 'knotable titanium wire leader 40 lb 50 lb braid', 'Prevents instant bite-offs from razor-sharp interlocking dorado teeth without killing lure action.'),
            ('4–5 in Heavy-Duty Diving Minnows, Topwater Pencils & 8–9 wt Fly Rod', 'heavy duty diving minnow crankbait 8wt fly rod', 'Swims tightly in swift Parana and Bolivian freestone currents with upgraded strong hooks.'),
            ('Split-Ring Pliers, Hook File & Polarized Copper Sunglasses', 'saltwater split ring pliers polarized copper fishing sunglasses', 'Keeps hook points razor-sharp for hard bony mouths and spots cruisers along sandbars.'),
        ],
    },
    '/species/golden-trout/': {
        'eyebrow': 'Pro tackle setup: golden trout',
        'title': 'Ultralight Backcountry Pack-Rod Setup for Golden Trout',
        'intro': 'Packable 4-piece 2–4 wt fly rods, ultralight travel spinning rods, and fine 6X–7X tippets match gin-clear high-alpine Sierra and Wind River lakes.',
        'items': [
            ('7 ft 6 in–8 ft 6 in 3 wt or 4 wt 4-Piece Pack Fly Rod', '4 piece 3wt 4wt travel fly rod tube combo', 'Straps neatly to a backpacking pack and presents tiny dry flies softly on glassy alpine water.'),
            ('Ultralight 4-Piece Travel Spinning Rod & 500–1000 Reel', 'ultralight 4 piece travel spinning rod 1000 reel', 'Throws tiny 1/16 oz gold spoons and bubble-and-fly rigs across windy timberline tarns.'),
            ('Size 16–20 Barbless Dry Flies, Midges, Ants & 6X Fluorocarbon Tippet', 'size 18 dry flies ant beetle 6x fluorocarbon tippet', 'Deceives spooky wild alpine fish feeding along rocky drop-offs and inlet trickles.'),
            ('Compact Rubber-Mesh Net & Lightweight Polarized Sunglasses', 'compact rubber mesh trout net polarized sunglasses', 'Spots cruising golden trout in clear granite basins and releases delicate wild fish wet.'),
        ],
    },
    '/species/grayling/': {
        'eyebrow': 'Pro tackle setup: grayling',
        'title': 'Dry-Fly & Finesse Nymphing Tackle for Arctic & European Grayling',
        'intro': 'Supple 3–4 wt fly rods, barbless dry flies, and light Euro-nymph rigs protect soft grayling mouths while delivering drag-free drifts in clear gravel rivers.',
        'items': [
            ('8 ft 6 in–10 ft 3 wt or 4 wt Fly Rod & Floating Fly Line', '9ft 4wt fly rod weight forward floating line', 'Soft tip cushions delicate mouths during quick takes on surface flies or light nymphs.'),
            ('5X–6X Fluorocarbon Tippet & Biodegradable Strike Indicators', '5x 6x fluorocarbon tippet small strike indicators', 'Keeps small nymphs drifting naturally along deep clear tailouts and gravel shelves.'),
            ('Size 14–18 Barbless Caddis, Parachute Adams & Tungsten Bead Nymphs', 'barbless dry fly assortment tungsten bead head nymphs', 'Matches the hatch across cold northern rivers and chalkstream riffles.'),
            ('Ultralight 1/16 oz Inline Spinners (Barbless) & Rubber-Mesh Net', 'ultralight inline spinner trout lures rubber landing net', 'Offers a reliable spin-fishing backup while protecting fragile dorsal fins during release.'),
        ],
    },
    '/species/shortfin-mako/': {
        'eyebrow': 'Pro tackle setup: shortfin mako',
        'title': 'Offshore Wire-Leader Catch-and-Release Tackle for Shortfin Mako',
        'intro': 'Heavy 50W–80W lever-drag reels, single-strand wire leaders, and non-offset circle hooks handle extreme offshore speeds while supporting mandatory catch-and-release rules.',
        'items': [
            ('50W–80W Two-Speed Offshore Reel & Stand-Up Roller Rod', '50w offshore two speed reel roller boat rod', 'Handles blistering high-speed runs and aerial jumps along offshore temperature breaks.'),
            ('80–130 lb Braided Backing, 80 lb Mono & 300–400 lb Cable/Wire Leader', '400 lb stainless shark wire leader offshore crimps', 'Resists serrated mako teeth and rough skin during boatside leader handling.'),
            ('10/0–14/0 Non-Offset Inline Circle Hooks & Chum Dispenser Bag', '12/0 inline circle hooks offshore chum bag', 'Encourages clean jaw-corner hookups required in regulated Atlantic and Pacific shark fisheries.'),
            ('Long-Handle Cable Bolt Cutters & Heavy-Duty Leader Gloves', 'stainless offshore cable cutters heavy leader gloves', 'Lets crews cut the leader cleanly at the boat to release protected mako sharks immediately.'),
        ],
    },
    '/species/tautog/': {
        'eyebrow': 'Pro tackle setup: tautog',
        'title': 'Wreck & Reef Bottom-Fishing Tackle for Tautog (Blackfish)',
        'intro': 'Fast-tip medium-heavy jigging or boat rods, high-visibility 30–40 lb braid, and dedicated tog jigs detect subtle crab taps right on sticky rock piles.',
        'items': [
            ('7 ft Medium-Heavy Fast-Action Inshore Boat Rod & 4000 Reel', '7ft medium heavy fast inshore spinning rod 4000 reel', 'Sensitive tip telegraphs light crab-nibbling taps while the butt section locks fish out of rocks.'),
            ('30–40 lb Braided Mainline & 40–50 lb Fluorocarbon Abrasion Leader', '30 lb braided fishing line 40 lb fluorocarbon leader', 'Zero-stretch sensitivity detects subtle bites and resists barnacle-encrusted pilings and boulders.'),
            ('1/2–2 oz Tautog Jigs & Size 3/0–5/0 Octopus Crab Hooks', 'tautog blackfish jigs 1 oz 4/0 octopus hooks', 'Presents halved green crabs cleanly in tidal current with fewer snags than multi-hook rigs.'),
            ('Heavy-Duty Crab Shears, Bank Sinkers (2–6 oz) & Rigid Bump Board', 'fishing bait shears bank sinkers aluminum bump board', 'Trims crab baits cleanly and verifies strict state minimum-size limits before harvest.'),
        ],
    },
    '/species/white-sturgeon/': {
        'eyebrow': 'Pro tackle setup: white sturgeon',
        'title': 'Heavy Barbless River-Current Tackle for White Sturgeon',
        'intro': '8 ft heavy sturgeon rods, 80–100 lb braid, and sliding pyramid-sinker rigs with single barbless hooks hold bottom in big Pacific Northwest rivers.',
        'items': [
            ('8 ft Heavy-Action Sturgeon Rod & High-Drag Conventional Reel', 'heavy action sturgeon rod conventional reel combo', 'Provides steady parabolic bend for long, heavy runs in the Fraser, Columbia, and Sacramento rivers.'),
            ('80–100 lb Braided Mainline & 100–130 lb Heavy Dacron/Mono Leader', '80 lb braided fishing line 100 lb mono leader', 'Cuts strong river current so lighter lead holds bottom along deep channel troughs.'),
            ('7/0–10/0 Single Barbless Octopus Hooks, Sinker Slides & 6–12 oz Weights', 'barbless 8/0 sturgeon hooks heavy sinker slides', 'Allows fish to pick up bait cleanly without feeling sinker weight while meeting barbless rules.'),
            ('Waterproof Measuring Tape & Heavy-Duty Rod Holder', 'waterproof fishing measuring tape heavy duty rod holder', 'Secures heavy outfits in strong current and checks exact fork length in water before release.'),
        ],
    },
    '/tools/': {
        'eyebrow': 'FIELD MEASUREMENT & SAFETY ESSENTIALS',
        'title': 'Core measuring, rigging, and safety tools for every tackle bag',
        'intro': 'Pair Castward’s 21 free calculators and safety charts with reliable field measuring tools, knot cutters, and USCG-compliant safety gear.',
        'items': [
            ('Aluminum Rigid Fish Bump Board Ruler', 'aluminum fishing bump board fish measuring ruler', 'Verifies exact pinched-tail Total Length and Fork Length against state slot limits.'),
            ('Waterproof Digital Hanging Fish Scale & Drag Tester', 'waterproof digital fishing scale drag tester', 'Sets reel drag to 20–33% of line breaking strength and weighs catches accurately.'),
            ('Stainless Braided-Line Scissors & Split-Ring Pliers', 'stainless fishing pliers braid line cutter', 'Trims clean knot tags and swaps hooks cleanly on freshwater and coastal rigs.'),
            ('Floating Waterproof Dry Box & Barometer/Thermometer Kit', 'waterproof floating dry box fishing boat safety', 'Protects your phone, fishing licence, and tide notes on boats, kayaks, and winter ice.'),
        ],
    },
    '/countries/bahamas/': {
        'modified': '2026-12-23',
        'eyebrow': 'BAHAMAS FLATS & REEF TACKLE',
        'title': 'Saltwater flats and reef fishing gear for The Bahamas',
        'intro': 'Pack tropical floating fly lines, fluorocarbon leaders, and high-contrast polarized optics for Bahamian bonefish flats and outer reef ledges.',
        'items': [
            ('8–9 wt Saltwater Flats Fly Line & Sealed-Drag Reel Setup', '8 wt saltwater bonefish fly line tropical floating', 'Holds stiffness in warm shallow flats and handles long bonefish runs cleanly.'),
            ('10–16 lb Fluorocarbon Flats Leader & Tippet Spools', 'Seaguar fluorocarbon tippet 12 lb saltwater flats', 'Stays nearly invisible over white coral sand and resists coral-head abrasion.'),
            ('Polarized Copper/Amber Saltwater Flats Sunglasses', 'polarized copper lens saltwater flats fishing sunglasses', 'Reveals cruising bonefish and permit shadows across bright turquoise sand flats.'),
            ('UPF 50+ Hooded Sun Shirt, Stripping Guards & Flats Boots', 'saltwater flats wading boots sun hoody fishing', 'Protects ankles from coral rubble and fingers from fast fly-line strips.'),
        ],
    },
    '/countries/iceland/': {
        'modified': '2026-12-23',
        'eyebrow': 'ICELAND SALMON & CHAR GEAR',
        'title': 'Cold-water fly and wading gear for Iceland rivers and lakes',
        'intro': 'Prepare for clear glacial and spring-fed Icelandic waters with breathable waders, single- and double-handed fly setups, and windproof thermal layers.',
        'items': [
            ('Breathable Chest Waders & Non-Felt Cleated Wading Boots', 'breathable chest waders rubber sole wading boots', 'Rubber-soled boots clean and disinfect rapidly to meet strict Iceland biosecurity rules.'),
            ('200–250 g/m² Merino Wool Base Layer Top & Bottom', 'merino wool 250 thermal base layer cold water wading', 'Retains warmth during long days standing in cold North Atlantic salmon rivers.'),
            ('Floating & Sink-Tip Spey / Single-Hand Salmon Fly Lines', 'Atlantic salmon floating fly line sink tip', 'Presents hitch tubes and small double hooks cleanly across clear volcanic runs.'),
            ('Waterproof Windproof Wading Shell & Polarized Amber Glasses', 'waterproof fly fishing wading jacket shell', 'Blocks sudden sub-arctic squalls while keeping fly boxes dry and accessible.'),
        ],
    },
    '/countries/slovenia/': {
        'modified': '2026-12-23',
        'eyebrow': 'SLOVENIA ALPINE FLY TACKLE',
        'title': 'Clear-river fly fishing gear for Slovenia marble trout and grayling',
        'intro': 'Crystal-clear Soča and Sava valley rivers reward long fine fluorocarbon leaders, barbless nymphs, and light-to-medium fly outfits.',
        'items': [
            ('4–5 wt Medium-Fast Trout Fly Rod & Weight-Forward Floating Line', '5 wt fly rod floating weight forward fly line', 'Delivers delicate dry-fly and Euro-nymph drifts for wary grayling and brown trout.'),
            ('6X–4X Fluorocarbon Tippet & Tapered 9–12 ft Leaders', 'fluorocarbon fly fishing tippet 5X 6X leader', 'Sinks quickly and minimizes line shadow in ultra-clear alpine limestone currents.'),
            ('Barbless Jig Nymphs, Dry Flies & Sighter Indicator Material', 'barbless euro nymphing flies assortment tungsten', 'Matches catch-and-release barbless fly-only rules on Slovenia river beats.'),
            ('Compact Rubber-Mesh Trout Net & Polarized Copper Lenses', 'rubber mesh fly fishing trout landing net', 'Protects marble trout and grayling slime coats during quick in-water releases.'),
        ],
    },
    '/countries/sweden/': {
        'modified': '2026-12-23',
        'eyebrow': 'SWEDEN PIKE, ZANDER & TROUT TACKLE',
        'title': 'Nordic freshwater and archipelago gear for Sweden',
        'intro': 'Cover Baltic pike bays, clear Lapland trout streams, and deep zander lakes with wire/fluoro bite leaders, braided lines, and weatherproof outer layers.',
        'items': [
            ('30–50 lb Braided Mainline & Heavy Fluorocarbon Pike Leaders', '40 lb braided fishing line fluorocarbon pike leader', 'Resists razor-sharp northern pike teeth when casting swimbaits and jerkbaits.'),
            ('Long-Nose Dehooking Pliers, Jaw Spreaders & Unhooking Mat', 'long nose pike fishing pliers unhooking mat', 'Enables safe, fast releases of large trophy pike and zander from boats or shore.'),
            ('4–6 wt Fly Line & Barbless Streamers for Arctic Char & Grayling', '5 wt floating fly line trout streamer box', 'Covers northern Swedish rivers and tundra lakes during summer hatches.'),
            ('Waterproof Floating Dry Bag & Merino Thermal Layer', 'waterproof fishing dry bag backpack merino base layer', 'Keeps spare layers and electronics dry across changeable Nordic lake weather.'),
        ],
    },
    '/local-classics/': {
        'modified': '2026-12-23',
        'eyebrow': 'REGIONAL TRIP TACKLE ESSENTIALS',
        'title': 'Versatile travel tackle for iconic regional fisheries',
        'intro': 'Whether chasing coastal salmon runs, prairie walleye, or mountain trout, a travel-ready core kit covers line, hooks, optics, and weather protection.',
        'items': [
            ('Multi-Piece Travel Spinning or Fly Rod Tube Case', '4 piece travel fishing rod hard tube case', 'Fits airline overhead or truck storage cleanly for multi-water road trips.'),
            ('15–30 lb Braided Line & 10–20 lb Fluorocarbon Leader Kit', 'PowerPro braided line Seaguar fluorocarbon leader', 'Adapts quickly between clear freshwater trout rivers and structure-heavy bays.'),
            ('Stainless Split-Ring Pliers, Line Nippers & Digital Fish Scale', 'stainless fishing pliers digital scale lanyard', 'Handles quick hook swaps, drag checks, and accurate catch verification.'),
            ('Polarized Fishing Sunglasses & Waterproof Tackle Dry Box', 'polarized fishing sunglasses waterproof tackle tray', 'Improves underwater visibility and protects terminal tackle from spray and rain.'),
        ],
    },
    '/north-america/canada/newfoundland-and-labrador/': {
        'modified': '2026-12-23',
        'eyebrow': 'NEWFOUNDLAND & LABRADOR TACKLE',
        'title': 'Atlantic salmon and brook trout gear for Newfoundland and Labrador',
        'intro': 'Pack breathable waders, single-barbless Atlantic salmon flies, and bug-and-rain protection for rugged coastal rivers and remote Labrador waters.',
        'items': [
            ('7–8 wt Single-Hand or Switch Fly Line for Atlantic Salmon', '8 wt weight forward floating salmon fly line', 'Turns over classic bombers, wet flies, and riffling hitch tubes in steady river wind.'),
            ('Barbless Atlantic Salmon & Brook Trout Fly Assortment', 'barbless Atlantic salmon flies bomber wet fly box', 'Matches the barbless-hook rule on scheduled salmon rivers.'),
            ('Breathable Waders, Studded Boots & Waterproof Wading Jacket', 'breathable fishing waders wading jacket raincoat', 'Handles cool maritime squalls and slick cobble riverbeds comfortably.'),
            ('Head Net & Insect Repellent for Northern River Banks', 'fishing mosquito head net insect repellent', 'Essential for blackfly and mosquito season along interior Labrador streams.'),
        ],
    },
    '/north-america/canada/quebec/': {
        'modified': '2026-12-23',
        'eyebrow': 'QUEBEC SALMON, BROOK TROUT & PIKE GEAR',
        'title': 'Field gear for Quebec rivers, lakes, and Gaspé salmon waters',
        'intro': 'Outfit for Gaspé Atlantic salmon rivers, Laurentian brook trout lakes, and northern walleye or pike waters with reliable line, waders, and terminal tackle.',
        'items': [
            ('7–8 wt Floating Fly Line & 10–15 lb Salmon Leader Spools', '8 wt floating fly line fluorocarbon salmon leader', 'Delivers clean drifts across clear Gaspé salmon pools and tailouts.'),
            ('Medium Spinning Combo Line (15 lb Braid + 10 lb Fluoro) & Jigheads', '15 lb braided line fluorocarbon leader walleye jigheads', 'Covers Quebec walleye, lake trout, and speckled trout across shield lakes.'),
            ('Waterproof Breathable Wading Shell & Rubber-Mesh Landing Net', 'waterproof fishing rain jacket rubber mesh net', 'Built for fast-changing northern weather and gentle catch-and-release handling.'),
            ('Stainless Fishing Pliers, Line Cutters & Waterproof Map/Licence Pouch', 'stainless fishing pliers waterproof license holder', 'Keeps ZEC permits and provincial licences dry while trimming tags cleanly.'),
        ],
    },
    '/north-america/canada/regions/atlantic-canada/': {
        'modified': '2026-12-23',
        'eyebrow': 'ATLANTIC CANADA ANGLER KIT',
        'title': 'Salmon, striped bass, and coastal tackle for Atlantic Canada',
        'intro': 'Match Maritime river salmon pools, Bay of Fundy tides, and Gulf of St. Lawrence striped bass flats with saltwater-safe terminal tackle and breathable layers.',
        'items': [
            ('Corrosion-Resistant 8–9 wt Fly or Medium-Heavy Spinning Tackle', 'saltwater spinning reel braided line striped bass', 'Stands up to tidal river currents and hard-running coastal striped bass.'),
            ('Single Barbless Salmon Hooks & Inline Circle Hooks (3/0–6/0)', 'inline circle hooks 4/0 barbless salmon hooks', 'Follows regional barbless salmon rules and reduces deep-hooking on bait rigs.'),
            ('Breathable Chest Waders & Windproof Coastal Rain Jacket', 'breathable chest waders waterproof fishing shell', 'Keeps anglers dry through cool maritime fog and coastal showers.'),
            ('Polarized Copper/Amber Sunglasses & Aluminum Dehooking Pliers', 'polarized fishing sunglasses aluminum saltwater pliers', 'Cuts tidal glare and speeds safe releases on rocky shoreline ledges.'),
        ],
    },
    '/north-america/canada/regions/central-canada/': {
        'modified': '2026-12-23',
        'eyebrow': 'ONTARIO & QUEBEC SHIELD TACKLE',
        'title': 'Great Lakes, Canadian Shield, and fly-in tackle essentials',
        'intro': 'Cover walleye, smallmouth bass, lake trout, and northern pike across Ontario and Quebec with braided lines, fluorocarbon bite leaders, and cold-weather layers.',
        'items': [
            ('15–30 lb Braided Mainline & 10–40 lb Fluorocarbon Leader Spools', 'PowerPro 20 lb braided fishing line fluorocarbon leader', 'Pairs sensitive walleye jigging with abrasion-resistant pike and bass leaders.'),
            ('1/8–3/8 oz Lead-Free Tungsten Jigs & Casting Spoons', 'tungsten walleye jig heads fishing casting spoons', 'Reaches deep shield rock humps and drop-offs cleanly in wind and current.'),
            ('Rubber-Coated Boat Landing Net & Long-Nose Release Pliers', 'rubber coated fishing landing net long pliers', 'Prevents tangled treble hooks and protects trophy pike, muskie, and walleye.'),
            ('Waterproof Tackle Trays & Dry Bag for Boat or Floatplane', 'waterproof fishing tackle box tray 3700 dry bag', 'Keeps hooks rust-free and gear compact for portages and remote fly-in camps.'),
        ],
    },
    '/north-america/united-states/arkansas/': {
        'modified': '2026-12-23',
        'eyebrow': 'ARKANSAS TAILWATER & RESERVOIR GEAR',
        'title': 'White River trout and Ozark bass tackle for Arkansas',
        'intro': 'Outfit for cold White and Norfork tailwater brown trout plus clear Ozark Highland smallmouth and striped bass reservoirs with fluorocarbon leaders and wading gear.',
        'items': [
            ('5–6 wt Fly Line or Ultralight Spinning Line (4–6 lb Fluoro)', 'Seaguar 6 lb fluorocarbon fishing line trout', 'Presents small midges, scuds, and marabou jigs naturally in clear tailwaters.'),
            ('Breathable Chest Waders & Cleated Wading Boots for Cold Releases', 'breathable chest waders cleated wading boots', 'Insulates legs in chilly dam-release flows while gripping slick Ozark shoals.'),
            ('1/16–1/4 oz Tungsten Jigheads, Crankbaits & Barbless Trout Hooks', 'tungsten marabou trout jigs barbless hooks', 'Adapts quickly between low-water wading and high-water drift-boat flows.'),
            ('Polarized Amber Sunglasses & Waterproof Thermometer/Dry Pouch', 'polarized amber fishing sunglasses waterproof phone pouch', 'Spots tailwater trout lanes and protects Arkansas licences on the river.'),
        ],
    },
    '/north-america/united-states/nevada/': {
        'modified': '2026-12-23',
        'eyebrow': 'NEVADA DESERT LAKE & STREAM GEAR',
        'title': 'Pyramid Lake cutthroat, Tahoe trout, and desert reservoir gear',
        'intro': 'Prepare for high-desert wind at Pyramid Lake, deep Lake Tahoe mackinaw, and clear Ruby Mountain creeks with sinking lines, warm wind layers, and sun protection.',
        'items': [
            ('7–8 wt Shooting-Head / Indicator Fly Line or Medium Spinning Setup', '7 wt sinking tip fly line shooting head trout', 'Cuts afternoon high-desert wind and reaches steep Pyramid Lake drop-offs.'),
            ('8–12 lb Fluorocarbon Leader & Barbless Single-Hook Spoons/Flies', 'Seaguar 10 lb fluorocarbon leader barbless trout spoons', 'Matches tribal and state barbless-hook rules while standing up to trophy cutthroat.'),
            ('Insulated Breathable Waders, Windproof Shell & Merino Layers', 'breathable chest waders merino base layer windproof jacket', 'Essential for winter and spring desert mornings standing in cold alkaline water.'),
            ('Polarized Sunglasses, UPF Sun Hoody & Stripping Basket', 'fly fishing stripping basket polarized sunglasses UPF hoody', 'Keeps running line tangle-free in gusty shore chop and shields high-elevation UV.'),
        ],
    },
    '/species/common-dace/': {
        'modified': '2026-12-23',
        'eyebrow': 'COARSE RIVER FLOAT TACKLE',
        'title': 'Light trotting and float tackle for common dace',
        'intro': 'Fast, clear river glides reward sensitive stick floats, fine monofilament hooklengths, and small barbless hooks for quick bites.',
        'items': [
            ('River Stick Float & Balsa Trotting Float Assortment', 'stick fishing float assortment river trotting', 'Tracks cleanly down brisk gravel glides so subtle dace takes register immediately.'),
            ('Size 16–20 Barbless Coarse Fishing Hooks', 'size 18 barbless coarse fishing hooks match', 'Light-wire hooks present single maggots, casters, or bread flake naturally.'),
            ('2–4 lb Supple Monofilament Mainline & Hooklength Spool', '3 lb monofilament fishing line coarse float', 'Keeps trotting rigs supple in clear water without spooking schooling silver fish.'),
            ('Non-Toxic Split Shot Dispenser & Disgorger Tool', 'non toxic split shot fishing weights disgorger', 'Balances fine floats accurately and unhooks small-mouthed river fish safely.'),
        ],
    },
    '/species/argentine-hake/': {
        'modified': '2026-12-23',
        'eyebrow': 'DEEP-DROP BOTTOM TACKLE',
        'title': 'Deep-water bottom and jigging gear for Argentine hake',
        'intro': 'Offshore shelf drops require low-stretch braided mainline, abrasion-resistant dropper leaders, and heavy pyramid or bank sinkers to hold bottom.',
        'items': [
            ('30–50 lb Braided Mainline Spool for Deep Drops', '40 lb braided saltwater fishing line 300 yards', 'Cuts current drag and transmits light bottom taps from deep continental shelf waters.'),
            ('30–40 lb Fluorocarbon Leader & High-Low Bottom Rigs', '30 lb fluorocarbon leader saltwater bottom rig', 'Resists sharp hake teeth and rocky bottom abrasion on two-hook dropper rigs.'),
            ('6–12 oz Bank & Torpedo Saltwater Sinkers', '8 oz saltwater bank fishing sinkers deep drop', 'Gets bait down fast through offshore drift without tangling neighboring lines.'),
            ('Inline Circle Hooks (4/0–6/0) & Stainless Pliers', '5/0 inline circle hooks stainless fishing pliers', 'Promotes clean corner-of-mouth hooksets and speeds dehooking on rolling decks.'),
        ],
    },
    '/species/bluefish/': {
        'modified': '2026-12-23',
        'eyebrow': 'TOOTHY SURF & INSHORE TACKLE',
        'title': 'Wire leaders, metal jigs, and release tools for bluefish',
        'intro': 'Razor-sharp bluefish teeth shred bare line in seconds, so pair stout surf or boat gear with wire leaders, single-hook metals, and long pliers.',
        'items': [
            ('Stainless Steel Wire Fishing Leaders (30–60 lb)', 'stainless steel wire fishing leaders 45 lb saltwater', 'Prevents instant bite-offs from feeding blitzes of chopper and tailor bluefish.'),
            ('1–3 oz Saltwater Metal Casting Jigs & Topwater Pencil Poppers', 'saltwater metal casting jigs pencil popper bluefish', 'Casts into stiff onshore wind and stands up to heavy hits without shredding.'),
            ('Single Inline Replacement Hooks & Heavy Split Rings', 'inline single replacement hooks saltwater 3/0 4/0', 'Swapping trebles for single hooks makes releasing thrashing bluefish far safer.'),
            ('Long-Nose Saltwater Pliers & Fish Grips', 'long nose saltwater fishing pliers aluminum', 'Keeps fingers well clear of snapping jaws during fast beach or boat releases.'),
        ],
    },
    '/species/atlantic-bonito/': {
        'modified': '2026-12-23',
        'eyebrow': 'FAST PELAGIC CASTING TACKLE',
        'title': 'Long-casting epoxy jigs and fluorocarbon leaders for Atlantic bonito',
        'intro': 'Spooky, fast-moving bonito schools demand slender baitfish-profile metals, thin braided line for long casts, and clear 15–20 lb fluorocarbon.',
        'items': [
            ('15–20 lb 8-Strand Braided Line for Distance Casting', '20 lb 8 strand braided fishing line saltwater', 'Adds casting range to reach breaking pods before the fish sound.'),
            ('15–20 lb 100% Fluorocarbon Leader Spool', 'Seaguar 15 lb fluorocarbon leader saltwater', 'Reduces visibility in clear coastal water while holding up to sharp gill plates.'),
            ('3/4–1.5 oz Slender Epoxy Jigs & Metal Casting Spoons', 'epoxy jig fishing lure saltwater bonito albacore', 'Matches small bay anchovies and sand eels at high-speed retrieves.'),
            ('Corrosion-Resistant 4000-Size High-Speed Spinning Reel', '4000 saltwater high speed spinning reel sealed', 'Delivers fast line pickup and smooth drag during blistering initial runs.'),
        ],
    },
    '/species/indo-pacific-blue-marlin/': {
        'modified': '2026-12-23',
        'eyebrow': 'HEAVY OFFSHORE TROLLING GEAR',
        'title': 'Big-game trolling lures, heavy leaders, and safety gear for blue marlin',
        'intro': 'Offshore bluewater trolling calls for heavy-duty leader crimping gear, skirted pusher lures, fighting harnesses, and long-handle release tools.',
        'items': [
            ('Skirted Offshore Marlin Trolling Lures (10–14 in)', 'offshore marlin trolling lures rigged saltwater', 'Pushes a clean smoke trail across bluewater swells at 7–9 knots.'),
            ('Heavy Monofilament Shock Leader (200–400 lb) & Crimping Kit', 'heavy duty fishing crimping tool sleeves leader', 'Builds dependable wind-on and hookset connections for billfish abrasion.'),
            ('Heavy-Duty Offshore Fighting Belt & Stand-Up Harness', 'offshore stand up fishing fighting belt harness', 'Transfers sustained drag load safely to the hips during long deep fights.'),
            ('Leader Wiring Gloves & Stainless Dehooking / Release Tool', 'offshore fishing wiring gloves leather saltwater', 'Protects hands when leadering green billfish boatside for clean releases.'),
        ],
    },
    '/species/black-drum/': {
        'modified': '2026-12-23',
        'eyebrow': 'INSHORE BAY & PIER TACKLE',
        'title': 'Bottom rigs, circle hooks, and braided setups for black drum',
        'intro': 'From shallow grass flats to deep bridge pilings, black drum favor crab and shrimp baits presented on sliding sinker rigs with abrasion-resistant leaders.',
        'items': [
            ('20–40 lb Braided Mainline & 30–50 lb Fluorocarbon Leader', 'PowerPro 30 lb braided line Seaguar 40 lb fluorocarbon', 'Pulls heavy fish away from barnacle-encrusted bridge pilings and oyster reefs.'),
            ('Inline Non-Offset Circle Hooks (2/0–7/0 Assortment)', 'inline non offset circle hooks saltwater 3/0 6/0', 'Sizes down for slot puppy drum and scales up for spawning bull black drum.'),
            ('Egg Sinkers (1–4 oz), Beads & Barrel Swivels (Fish-Finder Kit)', 'egg sinkers saltwater fish finder rig kit', 'Lets bottom-feeding drum pick up crab or shrimp baits without feeling weight.'),
            ('Rigid 36-Inch Aluminum Bump Board & Dehooking Pliers', 'aluminum fishing bump board 36 inch pliers', 'Checks exact state slot limits quickly before returning oversized bull drum.'),
        ],
    },
    '/north-america/united-states/california/': {
        'modified': '2026-12-23',
        'eyebrow': 'CALIFORNIA COAST & SIERRA GEAR',
        'title': 'Saltwater surf, kelp, and Sierra trout tackle for California',
        'intro': 'California waters span alpine Sierra creeks, Delta striped bass sloughs, and Pacific kelp beds—pack adaptable line weights, barbless hooks, and sun layers.',
        'items': [
            ('15–30 lb Braided Mainline & 10–25 lb Fluorocarbon Leader Spools', 'PowerPro 20 lb braided line Seaguar fluorocarbon leader', 'Covers Delta bass, rocky coastal kelp beds, and clear surf perch beaches.'),
            ('4–6 lb Trout Line & Barbless Single-Hook Spoons/Flies', 'barbless trout spoons fluorocarbon 4 lb line', 'Meets California special-regulation barbless river and Sierra stream rules.'),
            ('Fish Descending Device & Long-Nose Saltwater Pliers', 'fish descending device barotrauma rockfish', 'Supports safe deep-water rockfish releases where descending devices are required.'),
            ('Polarized Sunglasses, UPF 50+ Hoody & Waterproof Dry Pouch', 'polarized fishing sunglasses upf 50 hoody dry pouch', 'Handles bright Pacific glare and protects your digital or paper CDFW licence.'),
        ],
    },
    '/north-america/united-states/colorado/': {
        'modified': '2026-12-23',
        'eyebrow': 'COLORADO GOLD MEDAL TROUT GEAR',
        'title': 'Tailwater fly, wading, and high-country tackle for Colorado',
        'intro': 'Technical tailwaters and alpine creeks across Colorado call for fine fluorocarbon tippet, breathable waders, and compact rubber-mesh nets.',
        'items': [
            ('4–5 wt Weight-Forward Floating Fly Line & 9 ft 5X–6X Leaders', '5 wt floating fly line 5X 6X fluorocarbon tippet', 'Delivers drag-free midge and Baetis drifts on clear Front Range and Western Slope rivers.'),
            ('Breathable Chest Waders & Non-Felt Cleated Wading Boots', 'breathable chest waders rubber sole wading boots', 'Rubber soles dry quickly and help stop aquatic nuisance species between drainages.'),
            ('Barbless Trout Dry Fly & Tungsten Nymph Assortment', 'barbless trout flies tungsten nymph assortment box', 'Ready for catch-and-release artificial-fly-and-lure Gold Medal stretches.'),
            ('Rubber-Mesh Trout Net & Polarized Amber/Copper Sunglasses', 'rubber mesh trout landing net polarized sunglasses', 'Protects cold-water trout slime coats and highlights feeding seams in bright sun.'),
        ],
    },
    '/north-america/united-states/michigan/': {
        'modified': '2026-12-23',
        'eyebrow': 'MICHIGAN GREAT LAKES & RIVER GEAR',
        'title': 'Great Lakes salmon, steelhead, walleye, and bass gear for Michigan',
        'intro': 'Match Michigan tributary steelhead runs, Saginaw Bay walleye, and clear northern trout streams with versatile spinning/fly lines and weatherproof layers.',
        'items': [
            ('15–30 lb Braided Line & 8–15 lb Fluorocarbon Leader Spools', '20 lb braided fishing line 10 lb fluorocarbon leader', 'Switches cleanly from Lake Erie/Saginaw walleye jigs to clear river steelhead drifts.'),
            ('1/8–3/8 oz Walleye Jigheads & Great Lakes Casting Spoons', 'walleye jig heads assortment Great Lakes casting spoons', 'Covers river mouths, breakwalls, and offshore structure across all four bordering lakes.'),
            ('Insulated Breathable Chest Waders & Merino Wool Layers', 'breathable chest waders merino wool base layer', 'Extends comfort through chilly spring and autumn tributary salmon and steelhead runs.'),
            ('Rubber-Coated Boat Landing Net & Long-Nose Pliers', 'rubber coated fishing landing net long pliers', 'Handles heavy Great Lakes salmon, lake trout, and toothy northern pike cleanly.'),
        ],
    },
    '/north-america/united-states/minnesota/': {
        'modified': '2026-12-23',
        'eyebrow': 'MINNESOTA WALLEYE, PIKE & ICE GEAR',
        'title': 'Four-season lake, river, and ice fishing tackle for Minnesota',
        'intro': 'From Boundary Waters smallmouth and Mille Lacs walleye to midwinter sleeper houses, pack lead-free tungsten jigs, bite leaders, and verified ice safety gear.',
        'items': [
            ('10–20 lb Braided Line & 8–12 lb Fluorocarbon Walleye Leaders', '15 lb braided fishing line 10 lb fluorocarbon leader', 'Maintains bottom sensitivity on wind-blown rock reefs and glacial lake drop-offs.'),
            ('Lead-Free Tungsten Walleye Jigs & Slip-Bobber Rig Kit', 'tungsten walleye jigs slip bobber fishing kit', 'Cuts water cleanly and keeps live bait or plastics right over holding fish.'),
            ('Retractable Ice Safety Picks & Traction Boot Cleats', 'ice fishing safety picks traction cleats winter boots', 'Essential personal safety gear for early- and late-season Minnesota lake ice.'),
            ('Rubber-Mesh Boat Net, Bump Board & Long-Nose Pike Pliers', 'rubber mesh fishing net 36 inch bump board pliers', 'Verifies protected walleye slot limits quickly and handles northern pike safely.'),
        ],
    },
    '/north-america/united-states/montana/': {
        'modified': '2026-12-23',
        'eyebrow': 'MONTANA FREESTONE & SPRING CREEK GEAR',
        'title': 'Trout fly, wading, and drift-boat essentials for Montana rivers',
        'intro': 'Big freestone rivers like the Madison, Yellowstone, and Bitterroot demand sturdy wading traction, 5–6 wt lines, and clean catch-and-release nets.',
        'items': [
            ('5–6 wt Weight-Forward Floating Fly Line & Tapered Leaders', '5 wt floating fly line trout tapered leaders 4X 5X', 'Turns over heavy stonefly nymph rigs, hoppers, and streamers in canyon wind.'),
            ('Breathable Chest Waders & Rubber-Sole Cleated Wading Boots', 'breathable chest waders cleated rubber wading boots', 'Grips mossy river cobble while staying easy to clean between Montana drainages.'),
            ('Long-Handle Rubber-Mesh Landing Net & Barbless Hemostats', 'rubber mesh trout net fishing hemostat forceps', 'Allows fast, low-stress wet-hand releases for wild rainbow, brown, and cutthroat trout.'),
            ('Waterproof Boat Dry Bag, UPF Hoody & Polarized Amber Glasses', 'waterproof dry bag fishing upf hoody polarized sunglasses', 'Keeps spare rain shells dry in drift boats while reading shallow riffle seams.'),
        ],
    },
    '/north-america/united-states/new-york/': {
        'modified': '2026-12-23',
        'eyebrow': 'NEW YORK STREAMS, LAKES & SURF GEAR',
        'title': 'Catskill trout, Lake Ontario tributary, and Long Island surf gear',
        'intro': 'New York spans delicate Catskill dry-fly rivers, Salmon River steelhead runs, and Montauk striped bass surf—build a clean saltwater- and freshwater-ready kit.',
        'items': [
            ('20–40 lb Braided Line & 30–50 lb Fluorocarbon Surf Leaders', 'PowerPro 30 lb braided line Seaguar 40 lb fluorocarbon', 'Built for Long Island striped bass, bluefish, and rocky coastal jetty structure.'),
            ('Inline Circle Hooks (4/0–8/0) & Bucktail Jigs', 'inline circle hooks saltwater bucktail jigs striped bass', 'Follows Atlantic striped bass live-bait circle-hook rules and covers surf sweeps.'),
            ('4–5 wt Floating Fly Line & 5X–6X Tippet for Catskill & Finger Lakes', '5 wt floating fly line fluorocarbon tippet 5X 6X', 'Delivers accurate dry-fly and nymph drifts on classic Delaware and Beaverkill pools.'),
            ('Breathable Waders, Studded Boots & Waterproof Rain Shell', 'breathable chest waders waterproof fishing rain jacket', 'Handles chilly Great Lakes tributary banks and wind-driven coastal spray.'),
        ],
    },
    '/species/amur-pike/': {
        'modified': '2026-12-24',
        'eyebrow': 'AMUR PIKE PREDATOR TACKLE',
        'title': 'Heavy-leader pike casting gear for Amur pike',
        'intro': 'Toothy freshwater pike strike large spoons, swimbaits, and jerkbaits aggressively—pair braided mainline with bite-resistant wire or heavy fluorocarbon leaders.',
        'items': [
            ('30–50 lb Braided Fishing Line (300 yd)', 'PowerPro 40 lb braided fishing line 300 yard', 'Zero-stretch mainline delivers firm hooksets through hard bony pike jaws.'),
            ('Stainless Steel Wire Pike Leaders (40–60 lb)', 'stainless steel wire fishing leaders pike swivels', 'Prevents clean bite-offs when spotted pike engulf spoons or jerkbaits.'),
            ('Large Casting Spoons & Suspending Jerkbaits', 'pike casting spoons suspending jerkbaits fishing lures', 'Covers shallow backwater weedlines and slow-current river eddies.'),
            ('Long-Nose Pike Jaw Pliers & Rubber-Mesh Landing Net', '11 inch long nose fishing pliers rubber mesh landing net', 'Keeps hands away from sharp pike teeth during fast catch-and-release unhooking.'),
        ],
    },
    '/species/alabama-bass/': {
        'modified': '2026-12-24',
        'eyebrow': 'ALABAMA BASS RESERVOIR TACKLE',
        'title': 'Finesse and deep-structure bass gear for Alabama bass',
        'intro': 'Clear highland reservoirs and current-swept river points reward sensitive medium-light spinning outfits, fluorocarbon leaders, and compact finesse plastics.',
        'items': [
            ('10–15 lb Braided Mainline & 8 lb Fluorocarbon Leader', '10 lb braided fishing line 8 lb Seaguar fluorocarbon leader', 'Maximizes cast distance and subtle bite detection over deep rocky points.'),
            ('Shaky Head Jigs & Drop-Shot Terminal Kit', 'shaky head jigs drop shot weights hooks bass kit', 'Keeps compact soft plastics right on steep reservoir ledges and brush piles.'),
            ('Medium-Light Fast-Action Spinning Rod (7 ft)', '7ft medium light fast action spinning fishing rod', 'Balances light-wire hooksets with enough backbone to fight hard-pulling spotted bass.'),
            ('Polarized Amber Bass Fishing Sunglasses', 'polarized amber fishing sunglasses uv400', 'Improves sight lines along shallow rock shelves, docks, and clear shoals.'),
        ],
    },
    '/species/apache-trout/': {
        'modified': '2026-12-24',
        'eyebrow': 'HIGH-ELEVATION TROUT STREAM GEAR',
        'title': 'Light small-stream fly and wading gear for Apache trout',
        'intro': 'Small, clear White Mountains headwater creeks call for short 3–4 wt fly rods, barbless dry flies and nymphs, and low-impact catch-and-release nets.',
        'items': [
            ('3–4 wt Small-Stream Fly Rod & Reel Outfit (7 ft 6 in)', '7ft 6in 4wt fly rod and reel combo trout', 'Casts tight loops cleanly beneath willow overhangs and high-country creek brush.'),
            ('Barbless Dry Fly & Beadhead Nymph Assortment', 'barbless trout dry flies nymphs assortment box', 'Supports single-barbless selective stream rules and quick hook removal.'),
            ('5X–6X Fluorocarbon Tippet Spools & Floatant', 'fluorocarbon fly fishing tippet 5x 6x dry fly floatant', 'Delivers drag-free drifts to spooky native trout in clear mountain pools.'),
            ('Compact Rubber-Mesh Trout Landing Net & Hemostats', 'rubber mesh trout landing net barbless hemostat', 'Protects delicate trout slime coats during wet-hand catch-and-release.'),
        ],
    },
    '/species/alaska-pollock/': {
        'modified': '2026-12-24',
        'eyebrow': 'NORTH PACIFIC JIGGING TACKLE',
        'title': 'Deep-water vertical jigging gear for Alaska pollock',
        'intro': 'Cold North Pacific depths reward low-stretch braided line, heavy glow-accented metal jigs, and corrosion-resistant saltwater terminal tackle.',
        'items': [
            ('40–65 lb Braided Deep-Drop Line', '50 lb braided saltwater fishing line 300 yard', 'Thin diameter slices tidal current so vertical jigs stay directly under the boat.'),
            ('Heavy Saltwater Vertical Metal Jigs (4–8 oz)', 'saltwater vertical jigging lures 4 oz 6 oz glow', 'Drops rapidly into deep schooling water columns and flashes in low light.'),
            ('Heavy-Duty Ball-Bearing Swivels & Fluorocarbon Leaders', '50 lb fluorocarbon saltwater leader ball bearing swivels', 'Eliminates line twist when retrieving deep vertical jigs through cold swells.'),
            ('Saltwater Stainless Split-Ring Pliers & Fillet Knife', 'saltwater stainless fishing pliers fillet knife sheath', 'Swaps corroded assist hooks quickly and cleans cold-water whitefish cleanly.'),
        ],
    },
    '/north-america/united-states/alabama/': {
        'modified': '2026-12-24',
        'eyebrow': 'ALABAMA BASS, CRAPPIE & GULF TACKLE',
        'title': 'Essential tackle for Alabama reservoirs and Gulf Coast waters',
        'intro': 'From Tennessee River largemouth ledges and Mobile Delta crappie to Dauphin Island inshore flats, pack versatile braid-to-fluoro combos and sun protection.',
        'items': [
            ('15–30 lb Braided Mainline & 12–20 lb Fluorocarbon Leaders', 'PowerPro 20 lb braided line Seaguar 15 lb fluorocarbon', 'Handles heavy Guntersville hydrilla, Coosa River current, and coastal oyster beds.'),
            ('Deep-Diving Crankbaits, Football Jigs & Soft Plastic Kit', 'bass football jigs deep diving crankbaits tackle kit', 'Covers Tennessee River main-channel ledges and warm-water reservoir brush piles.'),
            ('Inshore Saltwater Popping Cork & Jighead Assortment', 'inshore saltwater popping cork 1/4 oz jig heads', 'Targets Mobile Bay and Gulf Shores speckled trout, redfish, and flounder.'),
            ('UPF 50+ Sun Hoodie & Polarized Copper Sunglasses', 'upf 50 fishing sun hoodie polarized copper sunglasses', 'Cuts bright Southern glare and keeps skin shielded through humid summer days.'),
        ],
    },
    '/north-america/united-states/arizona/': {
        'modified': '2026-12-24',
        'eyebrow': 'ARIZONA DESERT LAKE & RIM TROUT GEAR',
        'title': 'Desert reservoir bass and Rim country trout gear for Arizona',
        'intro': 'Arizona spans clear canyon bass reservoirs like Havasu and Roosevelt alongside cool Mogollon Rim trout creeks—pack clear-water fluorocarbon and desert sun layers.',
        'items': [
            ('8–12 lb 100% Fluorocarbon Line Spool', '10 lb 100 percent fluorocarbon fishing line', 'Virtually invisible in gin-clear desert reservoirs and abrasion-resistant on canyon rock.'),
            ('Drop-Shot, Ned Rig & Carolina Rig Bass Assortment', 'ned rig drop shot bass fishing terminal tackle kit', 'Produces steady bites along deep desert rock walls and submerged brush.'),
            ('Ultralight Trout Spinning or 4 wt Fly Travel Setup', 'ultralight spinning travel fishing rod trout', 'Packs neatly for Rim creeks, Lees Ferry tailwaters, and high-country lakes.'),
            ('UPF 50+ Breathable Sun Shirt, Hat & Polarized Glasses', 'upf 50 desert fishing sun shirt polarized sunglasses', 'Essential protection from intense high-UV Southwest sun and water reflection.'),
        ],
    },
    '/north-america/united-states/idaho/': {
        'modified': '2026-12-24',
        'eyebrow': 'IDAHO TROUT, STEELHEAD & RIVER GEAR',
        'title': 'Wading, fly, and river gear for Idaho trout and salmon waters',
        'intro': 'From Henrys Fork spring-creek hatches and South Fork Snake float trips to Clearwater steelhead runs, build a kit around reliable wading traction and barbless rigs.',
        'items': [
            ('5 wt Weight-Forward Floating Fly Line & Tapered Leaders', '5 wt floating fly line trout leaders 4x 5x', 'Delivers delicate dry flies on spring creeks and turns over indicator rigs on big rivers.'),
            ('Breathable Stockingfoot Chest Waders & Studded Boots', 'breathable stockingfoot chest waders studded wading boots', 'Stays dry in cold snowmelt flows and grips slick basalt river cobble.'),
            ('Barbless Single Hooks, Split-Shot & Trout Fly Box', 'barbless trout flies split shot weights waterproof box', 'Complies with Idaho barbless steelhead and catch-and-release river rules.'),
            ('Rubber-Mesh Drift-Boat Net & Polarized Amber Glasses', 'rubber mesh trout landing net polarized amber glasses', 'Supports clean wet-hand releases and spots rising trout across glassy tailouts.'),
        ],
    },
    '/north-america/united-states/new-mexico/': {
        'modified': '2026-12-24',
        'eyebrow': 'NEW MEXICO TAILWATER & MOUNTAIN GEAR',
        'title': 'Technical tailwater trout and reservoir gear for New Mexico',
        'intro': 'Technical San Juan tailwater trout and high-desert Rio Grande canyons reward fine fluorocarbon tippet, small barbless nymphs, and packable sun/wind layers.',
        'items': [
            ('5X–7X Fluorocarbon Fly Tippet Spools', 'fluorocarbon fly fishing tippet 5x 6x 7x', 'Essential for clear, heavily pressured San Juan River quality-water trout.'),
            ('Small Barbless Midge & Baetis Nymph Assortment', 'barbless midge baetis trout nymphs size 18 20 22', 'Matches year-round tailwater hatches where single barbless hooks are required.'),
            ('Breathable Waders & Lightweight Wading Staff', 'breathable chest waders collapsible wading staff', 'Adds steady balance on slick tailwater silt, cobble, and rocky gorge runs.'),
            ('UPF 50+ Sun Hoodie & Polarized Low-Light Amber Glasses', 'upf 50 fishing hoodie polarized amber sunglasses', 'Handles high-altitude UV glare while reading subtle tailwater seams.'),
        ],
    },
    '/north-america/united-states/south-dakota/': {
        'modified': '2026-12-24',
        'eyebrow': 'SOUTH DAKOTA WALLEYE & BLACK HILLS GEAR',
        'title': 'Missouri River walleye, prairie lake, and Black Hills trout gear',
        'intro': 'Cover wind-swept Missouri River reservoirs like Oahe and Sharpe plus spring-fed Black Hills trout streams with bottom bouncers, tungsten jigs, and windproof shells.',
        'items': [
            ('Bottom Bouncer Sinkers & Walleye Spinner Rig Kit', 'walleye bottom bouncer weights spinner rigs kit', 'Tracks Missouri River reservoir mudlines, points, and submerged timber cleanly.'),
            ('10–15 lb Braided Line & 10 lb Fluorocarbon Leaders', '10 lb braided fishing line 10 lb fluorocarbon leader', 'Cuts prairie wind bow and telegraphs light walleye and smallmouth strikes.'),
            ('Lead-Free Tungsten Jigs & Waterproof Tackle Tray', 'tungsten walleye jigs waterproof tackle box tray', 'Compact heavy profiles hold bottom in current and double for winter ice fishing.'),
            ('Windproof Waterproof Fishing Rain Jacket & Pliers', 'windproof waterproof fishing rain jacket long nose pliers', 'Blocks sudden Plains gusts on open reservoirs and unhooks deep walleye cleanly.'),
        ],
    },
    '/north-america/united-states/wyoming/': {
        'modified': '2026-12-24',
        'eyebrow': 'WYOMING RIVER & HIGH-COUNTRY TROUT GEAR',
        'title': 'Freestone river, drift-boat, and alpine trout gear for Wyoming',
        'intro': 'Big Wyoming rivers like the Snake, North Platte, and Green pair strong afternoon winds with cold snowmelt—bring 5–6 wt lines, warm merino underlayers, and barbless nets.',
        'items': [
            ('5–6 wt Floating Fly Line & Wind-Cutting Tapered Leaders', '6 wt floating fly line trout tapered leaders 3x 4x', 'Punches hoppers, streamers, and double-nymph rigs cleanly through Wyoming canyon winds.'),
            ('Breathable Chest Waders & Merino Wading Base Layers', 'breathable chest waders merino wool base layer thermal', 'Keeps legs warm through cold tailwater releases and chilly high-country mornings.'),
            ('Long-Handle Rubber-Mesh Landing Net & Barbless Forceps', 'rubber mesh trout landing net fishing hemostat forceps', 'Simplifies quick drift-boat and wade releases on wild cutthroat and brown trout.'),
            ('Waterproof Boat Dry Bag & Polarized Amber Sunglasses', 'waterproof dry bag 20l polarized amber fishing sunglasses', 'Protects spare rain shells from sudden mountain squalls while spotting submerged boulders.'),
        ],
    },
    '/north-america/united-states/illinois/': {
        'modified': '2026-12-24',
        'eyebrow': 'ILLINOIS GREAT LAKES & RIVER GEAR',
        'title': 'Lake Michigan salmon, Fox/Illinois River walleye, and bass gear',
        'intro': 'Illinois waters span deep Lake Michigan harbors, prairie reservoirs, and river tailraces—pack versatile spinning tackle, crankbaits, and fluorocarbon leaders.',
        'items': [
            ('Medium-Heavy Spinning Combo (7 ft) & 2500–3000 Reel', '7ft medium heavy spinning rod reel combo freshwater', 'Handles Lake Michigan shoreline trout and salmon casts plus river walleye jigs.'),
            ('10–15 lb Braided Line & 10 lb Fluorocarbon Leaders', '15 lb braided fishing line 10 lb fluorocarbon leader', 'Cuts harbor wind bow while staying subtle for clear quarry and reservoir bass.'),
            ('Deep-Diving Walleye Crankbaits & Tungsten Jigs', 'walleye diving crankbait tungsten jig head kit', 'Reaches Illinois River current seams, riprap banks, and Lake Shelbyville drop-offs.'),
            ('Waterproof Tackle Tray & Long-Nose Dehooking Pliers', 'waterproof fishing tackle tray long nose pliers', 'Keeps treble hooks organized and simplifies clean releases on toothy walleye and pike.'),
        ],
    },
    '/north-america/united-states/indiana/': {
        'modified': '2026-12-24',
        'eyebrow': 'INDIANA RESERVOIR & LAKE MICHIGAN GEAR',
        'title': 'Lake Monroe bass, Tippecanoe River, and Lake Michigan pier gear',
        'intro': 'Cover Indiana glacial lakes, slow-moving rivers, and Lake Michigan piers with medium-fast rods, jigs, and all-weather rain shells.',
        'items': [
            ('7 ft Medium-Fast Spinning Rod & Corrosion-Resistant Reel', '7ft medium fast spinning fishing rod reel combo', 'Casts weightless plastics on glacial lakes and spoons along Lake Michigan breakwalls.'),
            ('8–12 lb Fluorocarbon Mainline & Finesse Ned Rig Jigs', '10 lb fluorocarbon fishing line ned rig jig heads', 'Excels on clear northern Indiana lakes and pressured smallmouth creeks.'),
            ('3/8 oz Spinnerbaits & Suspending Jerkbait Assortment', '3/8 oz fishing spinnerbait suspending jerkbait kit', 'Covers flooded timber on Monroe and Patoka reservoirs across spring and fall.'),
            ('Polarized Amber Fishing Sunglasses & Rubber Landing Net', 'polarized amber fishing sunglasses rubber mesh landing net', 'Helps spot bedding panfish and shallow structure while protecting released fish.'),
        ],
    },
    '/north-america/united-states/iowa/': {
        'modified': '2026-12-24',
        'eyebrow': 'IOWA DRIFTLESS TROUT & MISSISSIPPI RIVER GEAR',
        'title': 'Driftless Area trout streams, Okoboji walleye, and river gear',
        'intro': 'Iowa shifts from spring-fed limestone trout creeks in the Driftless Area to Mississippi River wing dams and Okoboji walleye basins.',
        'items': [
            ('Ultralight 6 ft Trout & Panfish Spinning Combo', '6ft ultralight trout spinning rod reel combo', 'Delivers small spinners, jigs, and live bait into narrow Driftless limestone creeks.'),
            ('10 lb Braided Line & 8–10 lb Fluorocarbon Leaders', '10 lb braided fishing line 8 lb fluorocarbon leader', 'Maintains bottom contact when vertical jigging Mississippi River wing dams for walleye.'),
            ('Lead-Free Tungsten Jigs & Slip-Bobber Rig Kit', 'tungsten fishing jigs slip bobber rig kit', 'Holds tight in river current and suspends bait cleanly over Okoboji weed edges.'),
            ('Breathable Waders & Barbless Hemostat Forceps', 'breathable chest waders fishing hemostat forceps', 'Keeps anglers comfortable in cold spring creeks and speeds barbless trout releases.'),
        ],
    },
    '/north-america/united-states/kentucky/': {
        'modified': '2026-12-24',
        'eyebrow': 'KENTUCKY LAKE & CUMBERLAND RIVER GEAR',
        'title': 'Kentucky Lake bass, Barkley crappie, and Cumberland trout gear',
        'intro': 'Fish Kentucky Lake ledges, Lake Barkley brush piles, and cold Cumberland River tailwaters with deep-water jigs, fluorocarbon, and sun protection.',
        'items': [
            ('7 ft Medium-Heavy Baitcasting or Spinning Ledge Combo', '7ft medium heavy fishing rod reel combo bass', 'Sets hooks cleanly on deep Tennessee River ledges and main-lake humps.'),
            ('12–15 lb Fluorocarbon Line & 1/2 oz Football Jigs', '15 lb fluorocarbon fishing line football head jigs', 'Resists shell-bed abrasion along Kentucky Lake ledges and riprap points.'),
            ('1/16–1/8 oz Crappie Tube Jigs & Light Spinning Line', 'crappie tube jigs 1/8 oz 6 lb fishing line', 'Works submerged brush piles and stake beds on Lake Barkley and Green River Lake.'),
            ('UPF 50+ Sun Hoodie & Polarized Copper Fishing Glasses', 'upf 50 fishing hoodie polarized copper sunglasses', 'Cuts summer reservoir glare while reading shallow gravel bars and tailwater seams.'),
        ],
    },
    '/north-america/united-states/maryland/': {
        'modified': '2026-12-24',
        'eyebrow': 'MARYLAND CHESAPEAKE BAY & COASTAL GEAR',
        'title': 'Chesapeake Bay striped bass, coastal surf, and western trout gear',
        'intro': 'Chesapeake Bay tides, Ocean City surf troughs, and western Maryland tailwaters call for corrosion-resistant spinning gear, inline circle hooks, and braided line.',
        'items': [
            ('7 ft Medium-Heavy Saltwater Spinning Combo (4000 Reel)', '7ft saltwater spinning rod reel combo 4000', 'Casts bucktails, topwaters, and live-bait rigs cleanly across Chesapeake Bay rips.'),
            ('20–30 lb Braided Line & 20–30 lb Fluorocarbon Leader', '20 lb braided fishing line 25 lb fluorocarbon leader', 'Handles bridge pilings, oyster bars, and tidal currents without stretching.'),
            ('Non-Offset Inline Circle Hooks & 1–2 oz Bucktail Jigs', 'inline non offset circle hooks saltwater bucktail jigs', 'Matches Maryland striped bass live-bait rules and works bay channel edges.'),
            ('Saltwater Stainless Dehooking Pliers & Waterproof Dry Bag', 'saltwater stainless fishing pliers waterproof dry bag', 'Resists brackish Chesapeake spray and unhooks fish quickly for safe release.'),
        ],
    },
    '/species/pacific-dog-snapper/': {
        'modified': '2026-12-24',
        'eyebrow': 'PACIFIC DOG SNAPPER REEF TACKLE',
        'title': 'Heavy reef tackle to stop Pacific dog snapper before the rocks',
        'intro': 'Pacific dog snapper bolt straight into sharp reef caves and volcanic boulders after a strike—step up to heavy braided line, thick fluorocarbon leaders, and locked-down drags.',
        'items': [
            ('Heavy Saltwater Conventional or 8000+ Spinning Reel', 'heavy saltwater spinning reel 8000 high drag', 'Delivers the 25+ lb drag pressure needed to turn big pargo away from sharp reef ledges.'),
            ('65–80 lb Braided Mainline & 80–100 lb Fluorocarbon Leader', '80 lb braided fishing line 80 lb fluorocarbon leader', 'Combines zero-stretch pulling power with heavy abrasion resistance on volcanic rock.'),
            ('Heavy-Wire 6/0–8/0 Inline Circle Hooks & Heavy Poppers', 'heavy duty inline circle hooks 7/0 saltwater popper lure', 'Stands up to crushing dog snapper jaws on live reef baits and dawn surface casts.'),
            ('Heavy-Duty Split-Ring Pliers & Crimping Tool Kit', 'heavy duty saltwater fishing pliers leader crimping kit', 'Builds chafe-resistant heavy leader connections and handles toothy reef fish safely.'),
        ],
    },
    '/species/mozambique-tilapia/': {
        'modified': '2026-12-24',
        'eyebrow': 'MOZAMBIQUE TILAPIA FINESSE GEAR',
        'title': 'Light-line float and dough-bait tackle for Mozambique tilapia',
        'intro': 'Mozambique tilapia inspect baits closely in clear canals, ponds, and warm estuaries—use thin monofilament or fluorocarbon, small sharp hooks, and sensitive floats.',
        'items': [
            ('Light 6–7 ft Spinning Combo (1000–2000 Reel)', 'light action spinning rod reel combo 2000', 'Casts lightweight floats and tiny dough baits smoothly into shallow canals and backwaters.'),
            ('4–6 lb Fluorocarbon or Monofilament Line', '6 lb fluorocarbon fishing line spool', 'Low-visibility diameter keeps wary, clear-water tilapia from rejecting the bait.'),
            ('Size 8–12 Bait-Holder Hooks & Sensitive Pencil Floats', 'size 10 fishing hooks sensitive pencil fishing bobbers', 'Detects subtle grazing bites near weed edges and sandy nesting flats.'),
            ('Split-Shot Sinker Assortment & Fine Needle-Nose Forceps', 'non lead split shot weights fishing hemostat forceps', 'Balances slender floats precisely and removes small hooks cleanly.'),
        ],
    },
    '/species/leopard-coralgrouper/': {
        'modified': '2026-12-24',
        'eyebrow': 'LEOPARD CORALGROUPER REEF GEAR',
        'title': 'Reef-edge jigging and live-bait gear for leopard coralgrouper',
        'intro': 'Leopard coralgrouper (coral trout) ambush prey along steep coral drop-offs and dive immediately into bommies—pair stiff fast-action rods with braid and abrasion-resistant leaders.',
        'items': [
            ('Medium-Heavy Saltwater Jigging & Reef Spinning Combo', 'saltwater jigging rod spinning reel combo 5000', 'Provides fast lift to pull coral trout clear of reef structure in the first three seconds.'),
            ('30–50 lb Braided Line & 40–60 lb Fluorocarbon Leader', '40 lb braided fishing line 50 lb fluorocarbon leader', 'Transmits bottom taps cleanly while resisting jagged coral abrasion.'),
            ('Slow-Pitch Metal Jigs (60–120 g) & 5/0–6/0 Inline Hooks', 'slow pitch metal fishing jigs 80g saltwater inline hooks', 'Flutters past reef ledges and pairs with durable assist hooks for solid hooksets.'),
            ('Saltwater Dehooking Pliers & Heavy Split-Ring Tool', 'saltwater fishing pliers split ring tool', 'Swaps upgraded assist hooks cleanly and handles sharp reef spines safely.'),
        ],
    },
    '/species/pacific-sierra/': {
        'modified': '2026-12-24',
        'eyebrow': 'PACIFIC SIERRA MACKEREL TACKLE',
        'title': 'Fast-retrieve metal jigs and wire-leader gear for Pacific sierra',
        'intro': 'Pacific sierra mackerel strike fast-moving spoons and jigs along beaches and coastal current lines, and their razor teeth slice straight through bare mono.',
        'items': [
            ('7–8 ft Medium-Fast Saltwater Spinning Combo (4000 Reel)', '8ft saltwater spinning rod reel combo 4000', 'Launches heavy metal jigs past surf breaks and retrieves quickly for slashing mackerel.'),
            ('20–30 lb Braided Line & 30–40 lb Single-Strand Wire Leader', '20 lb braided fishing line 30 lb stainless steel wire leader', 'Prevents instant bite-offs from needle-sharp sierra teeth while maintaining lure action.'),
            ('1–2 oz Chrome Casting Spoons & Heavy Metal Jigs', 'saltwater chrome casting spoons 1.5 oz metal jigs', 'Matches anchovy and sardine schools at high retrieve speeds without spinning out.'),
            ('Long-Nose Saltwater Pliers & Single Inline Replacement Hooks', 'long nose saltwater fishing pliers inline single hooks', 'Keeps fingers clear of sharp mackerel teeth and speeds clean catch-and-release.'),
        ],
    },
    '/species/mullet-snapper/': {
        'modified': '2026-12-24',
        'eyebrow': 'MULLET SNAPPER INSHORE & REEF GEAR',
        'title': 'Coastal rocky-point and reef tackle for mullet snapper',
        'intro': 'Mullet snapper patrol rocky headlands, river mouths, and offshore reefs in schools—bring fast-action coastal tackle, fluorocarbon leaders, and strong inline hooks.',
        'items': [
            ('7 ft Medium-Heavy Saltwater Spinning Combo (5000 Reel)', '7ft medium heavy saltwater spinning rod reel combo', 'Handles rocky-point casts with stickbaits and vertical bottom drops over reefs.'),
            ('30–50 lb Braided Line & 40–60 lb Fluorocarbon Leader', '40 lb braided fishing line 40 lb fluorocarbon leader', 'Cuts coastal swell drag while protecting against barnacle-covered boulders and ledges.'),
            ('4/0–6/0 Inline Circle Hooks & 2–4 oz Egg Sinkers', '5/0 inline circle hooks saltwater egg sinkers', 'Presents live sardines, cut bait, and crustacean chunks naturally along rocky structure.'),
            ('Saltwater Stainless Pliers & Waterproof Tackle Box', 'saltwater stainless fishing pliers waterproof tackle box', 'Organizes terminal swivels, sinkers, and hooks cleanly against coastal salt spray.'),
        ],
    },
    '/north-america/united-states/missouri/': {
        'modified': '2026-12-25',
        'eyebrow': 'MISSOURI OZARK RESERVOIRS & TROUT PARKS GEAR',
        'title': 'Table Rock bass, Ozark trout parks, and Lake of the Ozarks gear',
        'intro': 'Missouri shifts from gin-clear Table Rock Lake ledges to spring-fed Ozark trout creeks—pair medium-heavy bass rods with light finesse spinning combos and fluorocarbon.',
        'items': [
            ('7 ft Medium-Heavy Bass Spinning or Casting Combo', '7ft medium heavy bass fishing rod reel combo', 'Handles dock skipping on Lake of the Ozarks and football jigs on Table Rock points.'),
            ('6–12 lb 100% Fluorocarbon Line Spool', '10 lb fluorocarbon fishing line spool clear water', 'Stays low-visibility in clear Ozark impoundments and resists limestone ledge abrasion.'),
            ('Ultralight 6 ft Trout Spinning Combo & 1/32 oz Marabou Jigs', '6ft ultralight trout spinning rod reel marabou jigs', 'Drifts small jigs and micro-spoons cleanly in Bennett Spring and Taneycomo tailwaters.'),
            ('Polarized Copper Fishing Sunglasses & Rubber Landing Net', 'polarized copper fishing sunglasses rubber landing net', 'Spots shallow Ozark gravel beds while protecting released trout and bass.'),
        ],
    },
    '/north-america/united-states/north-carolina/': {
        'modified': '2026-12-25',
        'eyebrow': 'NORTH CAROLINA OUTER BANKS & BLUE RIDGE GEAR',
        'title': 'Outer Banks surf, Pamlico Sound inshore, and mountain trout gear',
        'intro': 'North Carolina spans Atlantic surf troughs, Pamlico Sound drum flats, and Blue Ridge trout streams—match corrosion-resistant saltwater combos with long-casting rigs and braided line.',
        'items': [
            ('10 ft Saltwater Surf Spinning Rod & 5000 Reel Combo', '10ft saltwater surf fishing rod reel combo 5000', 'Launches pyramid sinkers and cut bait cleanly past Outer Banks breakers.'),
            ('20–30 lb Braided Mainline & 30 lb Fluorocarbon Leader', '20 lb braided fishing line 30 lb fluorocarbon leader', 'Cuts coastal surf wind and holds against Pamlico oyster bars and jetty rock.'),
            ('Inline Circle Hooks (4/0–7/0) & Pyramid Sinker Kit', 'inline circle hooks 6/0 saltwater pyramid sinkers kit', 'Matches North Carolina coastal drum rules and holds bottom in strong longshore current.'),
            ('Saltwater Aluminum Pliers & Waterproof Tackle Backpack', 'saltwater aluminum fishing pliers waterproof tackle backpack', 'Resists ocean spray on piers and beaches while keeping rigs dry.'),
        ],
    },
    '/north-america/united-states/north-dakota/': {
        'modified': '2026-12-25',
        'eyebrow': 'NORTH DAKOTA DEVILS LAKE & SAKAKAWEA GEAR',
        'title': 'Devils Lake walleye, Missouri River, and winter ice gear',
        'intro': 'North Dakota fisheries center on wind-swept Devils Lake basins, Lake Sakakawea points, and hard-water winter flats—bring sensitive walleye rods, jigging spoons, and layered protection.',
        'items': [
            ('6 ft 6 in Medium-Light Fast Walleye Spinning Combo', 'medium light fast walleye spinning rod reel combo', 'Telegraphs light jig bites along flooded Devils Lake timber and Sakakawea gravel.'),
            ('10 lb Braided Line & 8–10 lb Fluorocarbon Leaders', '10 lb braided fishing line 8 lb fluorocarbon leader', 'Cuts prairie wind bow so you keep vertical bottom contact on deep walleye humps.'),
            ('1/4–3/8 oz Lead-Free Jigs & Bottom Bouncer Harness Kit', 'walleye bottom bouncer spinner rig jig assortment', 'Covers broad open-water flats and rocky points on Sakakawea and Oahe.'),
            ('Insulated Waterproof Rain Shell & Ice Safety Cleats', 'waterproof fishing rain jacket ice fishing boot cleats', 'Keeps you steady and dry from chilly spring walleye runs through winter hardwater.'),
        ],
    },
    '/north-america/united-states/ohio/': {
        'modified': '2026-12-25',
        'eyebrow': 'OHIO LAKE ERIE WALLEYE & STEELHEAD ALLEY GEAR',
        'title': 'Lake Erie walleye trolling, tributary steelhead, and inland lake gear',
        'intro': 'Ohio pairs open-water Lake Erie walleye drifts with autumn-to-spring Lake Erie tributary steelhead—pack line-counter trolling tackle, drift floats, and abrasion-resistant fluorocarbon.',
        'items': [
            ('Line-Counter Trolling Reel & 7–8 ft Walleye Trolling Rod', 'line counter trolling reel walleye rod combo', 'Repeats exact diving-crankbait and worm-harness depths across Lake Erie reefs.'),
            ('9–10 ft Medium-Light Noodle or Float Rod for Steelhead', '9ft 6in steelhead float spinning rod medium light', 'Cushions light fluorocarbon leaders against hard-running Rocky and Chagrin River steelhead.'),
            ('10–15 lb Braided Mainline & 6–10 lb Fluorocarbon Leaders', '15 lb braided fishing line 8 lb fluorocarbon leader', 'Covers both open-lake Lake Erie trolling harnesses and clear tributary steelhead drifts.'),
            ('Breathable Chest Waders & Rubber-Mesh Landing Net', 'breathable stockingfoot chest waders rubber landing net', 'Supports cold-season tributary wading and speeds clean Lake Erie catch handling.'),
        ],
    },
    '/north-america/united-states/tennessee/': {
        'modified': '2026-12-25',
        'eyebrow': 'TENNESSEE TAILWATER TROUT & TVA RESERVOIR GEAR',
        'title': 'Chickamauga bass, South Holston trout, and Dale Hollow smallmouth gear',
        'intro': 'Tennessee blends TVA grass-and-ledge reservoirs with cold Appalachian tailwaters—pair heavy-cover bass combos with fluorocarbon line and 5-weight trout fly tackle.',
        'items': [
            ('7 ft Medium-Heavy Bass Rod & Reel Combo', '7ft medium heavy bass rod reel combo', 'Pulls Chickamauga and Kentucky Lake bass cleanly out of hydrilla and river ledges.'),
            ('12–15 lb Fluorocarbon & 30–50 lb Braided Mainline', '15 lb fluorocarbon fishing line 40 lb braided line', 'Handles both clear Dale Hollow smallmouth points and thick TVA grass mats.'),
            ('9 ft 5-Weight Fly Rod Outfit & Tungsten Bead Nymphs', '9ft 5wt fly rod reel combo tungsten bead nymphs', 'Targets selective brown and rainbow trout on South Holston, Watauga, and Clinch tailwaters.'),
            ('Polarized Amber Fishing Sunglasses & UPF 50+ Sun Hoodie', 'polarized amber fishing sunglasses upf 50 sun hoodie', 'Cuts summer reservoir glare and reveals shallow tailwater seams.'),
        ],
    },
    '/north-america/united-states/texas/': {
        'modified': '2026-12-25',
        'eyebrow': 'TEXAS GULF FLATS & TROPHY BASS RESERVOIR GEAR',
        'title': 'Gulf Coast redfish flats, Lake Fork bass, and surf fishing gear',
        'intro': 'Texas fishing stretches from Laguna Madre shallow redfish flats to Lake Fork timber—bring saltwater-sealed spinning reels, popping corks, and heavy-cover bass tackle.',
        'items': [
            ('7 ft Medium-Fast Inshore Saltwater Spinning Combo (3000 Reel)', 'inshore saltwater spinning rod reel combo 3000', 'Casts soft-plastic paddletails, spoons, and topwaters across Texas bay flats.'),
            ('15–20 lb Braided Line & 20 lb Fluorocarbon Leader', '15 lb braided fishing line 20 lb fluorocarbon leader', 'Delivers long flats casts while protecting against coastal oyster shells and submerged timber.'),
            ('Inshore Popping Corks, 1/4 oz Jigheads & Weedless Gold Spoons', 'saltwater popping corks gold weedless fishing spoon kit', 'Draws strikes from redfish and speckled trout across shallow grass beds.'),
            ('UPF 50+ Sun Hoodie, Polarized Copper Glasses & Wading Boots', 'upf 50 fishing hoodie saltwater wading boots', 'Protects against intense Texas sun and sharp Gulf bay oyster reefs.'),
        ],
    },
    '/species/pinfish/': {
        'modified': '2026-12-25',
        'eyebrow': 'PINFISH INSHORE & PIER TACKLE',
        'title': 'Light-line sabiki, float, and pier tackle for pinfish',
        'intro': 'Pinfish school thickly around grass flats, bridge pilings, and coastal piers and quickly strip large baits—use tiny sharp hooks, light line, and compact bait rigs.',
        'items': [
            ('Light 6–7 ft Saltwater Spinning Combo (2000–2500 Reel)', 'light saltwater spinning rod reel combo 2500', 'Detects rapid bait-stealing taps around docks, jetties, and shallow seagrass beds.'),
            ('Size 6–10 Long-Shank Bait Hooks & Sabiki Rigs', 'size 8 long shank saltwater fishing hooks sabiki rig', 'Fits small pinfish mouths cleanly and speeds bait-catching along piers and flats.'),
            ('8–10 lb Monofilament or Fluorocarbon Leader & Split Shot', '10 lb fluorocarbon leader non lead split shot weights', 'Keeps tiny squid or shrimp strips natural in clear tidal water.'),
            ('Long-Nose Stainless Pliers & Aerated Live Bait Bucket', 'stainless fishing pliers aerated live bait bucket', 'Unhooks spiny dorsal fins safely and keeps lively pinfish healthy when kept as bait.'),
        ],
    },
    '/species/redbreast-sunfish/': {
        'modified': '2026-12-25',
        'eyebrow': 'REDBREAST SUNFISH RIVER PANFISH TACKLE',
        'title': 'Ultralight river spinning and panfish tackle for redbreast sunfish',
        'intro': 'Redbreast sunfish hug shaded riverbanks, cypress roots, and rocky eddies across Eastern streams—pair ultralight spinning or 3-weight fly gear with tiny spinners and foam poppers.',
        'items': [
            ('6 ft Ultralight Spinning Rod & 1000 Reel Combo', '6ft ultralight spinning rod reel combo 1000', 'Pitches 1/32–1/16 oz spinners and jigs accurately beneath overhanging river brush.'),
            ('4 lb Monofilament or Fluorocarbon Line Spool', '4 lb fluorocarbon fishing line ultralight spool', 'Maximizes casting distance with lightweight panfish lures in clear current.'),
            ('1/16 oz Inline Spinners, Mini Crankbaits & Panfish Poppers', '1/16 oz inline fishing spinners panfish foam poppers', 'Triggers aggressive topwater and mid-depth hits along shaded river eddies.'),
            ('Fine-Tip Hemostat Forceps & Compact River Tackle Box', 'fishing hemostat forceps compact waterproof tackle box', 'Removes small panfish hooks gently for quick catch-and-release while wading.'),
        ],
    },
    '/species/spinner-shark/': {
        'modified': '2026-12-25',
        'eyebrow': 'SPINNER SHARK COASTAL & SURF TACKLE',
        'title': 'Heavy saltwater reels, wire leaders, and circle hooks for spinner shark',
        'intro': 'Spinner sharks make blistering runs and leaping spins along coastal beaches and nearshore bait pods—match high-capacity saltwater reels with abrasion leaders and non-offset circle hooks.',
        'items': [
            ('Heavy Saltwater 6000–8000 Spinning or Conventional Combo', 'heavy saltwater spinning reel 8000 surf shark rod', 'Holds 300+ yards of braided line with smooth drag for screaming coastal runs.'),
            ('50–65 lb Braided Mainline & Coated Wire Shark Leaders', '65 lb braided fishing line saltwater wire shark leader', 'Prevents instant cut-offs from sharp shark teeth while withstanding tail-whip abrasion.'),
            ('Non-Offset Inline Circle Hooks (7/0–10/0) & Heavy Swivels', 'non offset inline circle hooks 9/0 heavy barrel swivels', 'Promotes clean corner-of-mouth hooksets required under federal and state shark rules.'),
            ('Heavy Long-Handle Saltwater Dehooker & Bolt/Wire Cutters', 'long handle saltwater shark dehooker bolt cutters', 'Allows fast, safe in-water releases without bringing toothy sharks onboard.'),
        ],
    },
    '/species/silver-seatrout/': {
        'modified': '2026-12-25',
        'eyebrow': 'SILVER SEATROUT BAY & CHANNEL TACKLE',
        'title': 'Light inshore jigging and double-drop tackle for silver seatrout',
        'intro': 'Silver seatrout school over deeper bay channels, oyster shell pads, and nearshore passes—use sensitive fast-action rods, tandem soft-plastic jigs, and light fluorocarbon leaders.',
        'items': [
            ('7 ft Medium-Light Fast Inshore Spinning Combo (2500–3000 Reel)', '7ft medium light inshore spinning rod reel combo', 'Feels subtle channel-edge strikes and cushions soft seatrout mouths during the fight.'),
            ('10–15 lb Braided Line & 15–20 lb Fluorocarbon Leader', '10 lb braided fishing line 15 lb fluorocarbon leader', 'Cuts deep-channel tide drag so light jigs stay right near schooling fish.'),
            ('1/4–3/8 oz Jigheads, Soft-Plastic Shrimp & Speck Rigs', 'saltwater 1/4 oz jigheads soft plastic shrimp speck rig', 'Covers deeper bay passes and nearshore structure efficiently when fish school up.'),
            ('Saltwater Stainless Pliers & Rubber-Mesh Landing Net', 'saltwater stainless fishing pliers rubber mesh landing net', 'Unhooks tender-mouthed seatrout cleanly without damaging fins or slime coats.'),
        ],
    },
    '/species/shortnose-gar/': {
        'modified': '2026-12-25',
        'eyebrow': 'SHORTNOSE GAR RIVER & BACKWATER TACKLE',
        'title': 'Bony-jaw river tackle, rope lures, and pliers for shortnose gar',
        'intro': 'Shortnose gar cruise warm river backwaters, tailraces, and oxbow lakes with hard, tooth-lined jaws—use medium-heavy braided setups, frayed nylon rope lures or fine wire leaders, and sturdy pliers.',
        'items': [
            ('7 ft Medium-Heavy Freshwater Spinning or Casting Combo', '7ft medium heavy freshwater spinning rod reel combo', 'Delivers crisp hooksets and controls rolling gar around submerged river timber.'),
            ('20–30 lb Braided Mainline & Fine Wire or Heavy Mono Leaders', '30 lb braided fishing line light steel wire leader', 'Resists dozens of needle-like teeth along the gar’s snout during thrashing runs.'),
            ('Nylon Rope Gar Lures & Small Sharp Treble/Inline Hooks', 'nylon rope gar fishing lure sharp size 4 hooks', 'Entangles fine gar teeth cleanly or pairs with cut shad beneath slip floats.'),
            ('Long-Nose Stainless Pliers & Cut-Resistant Handling Gloves', 'long nose fishing pliers cut resistant fishing gloves', 'Keeps fingers safely away from sharp teeth and hard ganoid scales during release.'),
        ],
    },
    '/species/snowy-grouper/': {
        'modified': '2026-12-25',
        'eyebrow': 'SNOWY GROUPER DEEP-DROP REEF TACKLE',
        'title': 'Deep-drop braided line, heavy weights, and descending gear for snowy grouper',
        'intro': 'Snowy grouper inhabit deep continental-shelf ledges and wrecks from 200 to 800+ feet—bring zero-stretch braided mainline, heavy deep-drop rigs, circle hooks, and a barotrauma descending device.',
        'items': [
            ('Heavy Conventional Deep-Drop Reel & Bent-Butt or Jigging Rod', 'heavy saltwater conventional deep drop fishing reel rod', 'Provides low-gear cranking torque to lift deepwater grouper clear of rocky ledges.'),
            ('65–80 lb Braided Mainline & 100–150 lb Monofilament Rig Leader', '80 lb braided fishing line 100 lb monofilament leader', 'Eliminates line stretch at 400+ feet so you detect bites and clear reef snags.'),
            ('Heavy-Wire 8/0–10/0 Inline Circle Hooks & 2–5 lb Deep-Drop Weights', 'heavy duty 9/0 inline circle hooks deep drop fishing weights', 'Meets federal reef-fish circle-hook rules and holds straight down in strong shelf currents.'),
            ('Weighted Fish Descending Device (Barotrauma Release Tool)', 'fish descending device barotrauma weighted release tool', 'Required on many Atlantic and Gulf reef trips to recompress released deepwater grouper safely.'),
        ],
    },
    '/species/speckled-hind/': {
        'modified': '2026-12-25',
        'eyebrow': 'SPECKLED HIND OFFSHORE REEF TACKLE',
        'title': 'Offshore bottom-fishing tackle and release tools for speckled hind',
        'intro': 'Speckled hind live around deep offshore coral reefs and hard-bottom ledges (and are strictly catch-and-release in many federal South Atlantic waters)—always carry circle hooks and a weighted descending device.',
        'items': [
            ('Heavy Offshore Bottom-Fishing Conventional or 8000 Spinning Combo', 'offshore bottom fishing rod reel combo heavy saltwater', 'Delivers immediate lifting backbone to keep reef fish out of sharp ledges.'),
            ('65 lb Braided Mainline & 80–100 lb Fluorocarbon Leader', '65 lb braided fishing line 80 lb fluorocarbon leader', 'Combines bite sensitivity at 150–400 feet with abrasion resistance over hard bottom.'),
            ('Non-Offset Inline Circle Hooks (7/0–9/0) & 8–16 oz Bank Sinkers', 'non offset inline circle hooks 8/0 saltwater bank sinkers', 'Encourages shallow jaw hooksets required in federal South Atlantic and Gulf reef fisheries.'),
            ('Barotrauma Descending Device & Saltwater Dehooker', 'SeaQualizer fish descending device saltwater dehooker', 'Returns protected deep-reef fish rapidly to capture depth so they survive release.'),
        ],
    },
    '/north-america/united-states/utah/': {
        'modified': '2026-12-25',
        'eyebrow': 'UTAH TAILWATER TROUT & RESERVOIR GEAR',
        'title': 'Green River tailwater fly gear and desert reservoir lake tackle',
        'intro': 'Utah spans crystal-clear Green River tailwaters, high Uinta alpine lakes, and big desert reservoirs like Flaming Gorge and Lake Powell—pack technical 5-weight fly gear alongside medium lake tackle.',
        'items': [
            ('9 ft 5-Weight Medium-Fast Fly Rod & Reel Outfit', '9ft 5wt fly rod reel combo trout tailwater', 'Handles delicate midge and dry-fly presentations on the Green and Provo rivers.'),
            ('Breathable Chest Waders & Non-Felt Rubber-Sole Wading Boots', 'breathable chest waders rubber sole wading boots', 'Protects against cold tailwater releases and helps stop aquatic invasive species transfer.'),
            ('Medium Spinning Rod Combo & 10 lb Fluorocarbon Line', 'medium spinning fishing rod reel combo 10 lb fluorocarbon', 'Casts jigging spoons, tube jigs, and crankbaits for lake trout and smallmouth bass.'),
            ('Polarized Amber Sunglasses & UPF 50+ Sun Hoodie', 'polarized amber fishing sunglasses upf 50 hoodie', 'Cuts high-elevation glare on clear tailwater riffles and bright desert reservoirs.'),
        ],
    },
    '/north-america/united-states/vermont/': {
        'modified': '2026-12-25',
        'eyebrow': 'VERMONT TROUT STREAMS & LAKE CHAMPLAIN GEAR',
        'title': 'Green Mountain trout stream and Lake Champlain bass/walleye gear',
        'intro': 'Vermont anglers switch between shaded mountain brook-trout creeks, classic rivers like the Battenkill, and wide Lake Champlain smallmouth shoals—bring light stream tackle and versatile spinning gear.',
        'items': [
            ('8.5 ft 4-Weight Fly Rod & Reel Combo', '8.5ft 4wt fly rod reel combo trout stream', 'Delivers soft presentations for wary brown and brook trout on the Battenkill and Otter Creek.'),
            ('Medium-Light Spinning Combo & 8 lb Braided Line', 'medium light spinning fishing combo 8 lb braided line', 'Covers Lake Champlain rocky shoals with drop-shots, jerkbaits, and tube jigs.'),
            ('Lead-Free Tungsten Jigs & Split Shot Assortment', 'tungsten fishing jigs lead free split shot weights', 'Complies with Vermont lead-sinker restrictions for small weights while keeping bottom feel crisp.'),
            ('Rubber-Mesh Trout Landing Net & Hemostat Forceps', 'rubber mesh trout landing net hemostat forceps', 'Protects cold-water trout slime coats for quick barbless catch-and-release.'),
        ],
    },
    '/north-america/united-states/virginia/': {
        'modified': '2026-12-25',
        'eyebrow': 'VIRGINIA PIEDMONT RIVER & CHESAPEAKE BAY GEAR',
        'title': 'Smallmouth river, Shenandoah trout, and Chesapeake Bay inshore gear',
        'intro': 'Virginia stretches from Shenandoah brook-trout hollows and James River smallmouth ledges to Chesapeake Bay striper and spot waters—match your setup to freshwater rivers or brackish tidal estuaries.',
        'items': [
            ('7 ft Medium-Fast Spinning Combo (2500–3000 Reel)', '7ft medium fast spinning fishing combo 3000 reel', 'Works across James and New River smallmouth rapids as well as Chesapeake Bay piers and flats.'),
            ('15 lb Braided Mainline & 12–15 lb Fluorocarbon Leader', '15 lb braided fishing line 15 lb fluorocarbon leader', 'Resists river rock ledges and tidal oyster bars during steady retrieves.'),
            ('Smallmouth Tube Jigs, Ned Rigs & Inshore Paddletails', 'smallmouth bass tube jigs ned rig paddletail swimbait kit', 'Covers rocky river eddies, tidal grass edges, and bridge pilings across the state.'),
            ('Saltwater Bottom Rigs, 1–2 oz Pyramid Sinkers & Dehooker', 'bottom fishing hi lo rigs pyramid sinkers dehooker', 'Sets up quickly for Chesapeake Bay spot, croaker, and puppy drum along channels and piers.'),
        ],
    },
    '/north-america/united-states/west-virginia/': {
        'modified': '2026-12-25',
        'eyebrow': 'WEST VIRGINIA MOUNTAIN RIVER & SMALLMOUTH GEAR',
        'title': 'Appalachian trout stream and New River smallmouth tackle',
        'intro': 'West Virginia rewards anglers who wade rocky freestone streams for trout and float the New or Gauley rivers for bronzeback smallmouth bass—prioritize secure wading footing and abrasion-resistant line.',
        'items': [
            ('6 ft 6 in Medium-Light Spinning Rod & Reel Combo', '6ft 6in medium light spinning fishing rod reel combo', 'Casts inline spinners, small crankbaits, and crawfish jigs cleanly into rocky river pockets.'),
            ('8–10 lb Fluorocarbon Line & Compact River Tackle Sling', '10 lb fluorocarbon fishing line waterproof tackle sling', 'Stays nearly invisible in clear mountain water while keeping hands free while wading.'),
            ('Rubber-Sole Wading Boots with Studs & Folding Wading Staff', 'studded rubber sole wading boots folding wading staff', 'Improves stability across slick sandstone shelves and fast riffles in Appalachian rivers.'),
            ('Crayfish Soft Plastics, Ned Jigs & Single-Hook Inline Spinners', 'crawfish soft plastic bass jigs inline trout spinners', 'Matches local smallmouth and stocked or wild trout forage from spring through autumn.'),
        ],
    },
    '/north-america/united-states/wisconsin/': {
        'modified': '2026-12-25',
        'eyebrow': 'WISCONSIN NORTHWOODS WALLEYE, MUSKIE & DRIFTLESS GEAR',
        'title': 'Driftless trout, Northwoods walleye, and muskie fishing gear',
        'intro': 'Wisconsin combines spring-fed Driftless trout creeks, Northwoods walleye and muskie lakes, and Great Lakes tributaries—pack sensitive jigging rods for walleye and reliable release tools for toothy predators.',
        'items': [
            ('6 ft 9 in Medium-Light Extra-Fast Walleye Spinning Combo', 'walleye jigging spinning rod reel combo medium light', 'Transmits subtle walleye taps on jigs, live-bait rigs, and slip bobbers.'),
            ('10 lb Braided Mainline & 10 lb Fluorocarbon Leader', '10 lb braided fishing line 10 lb fluorocarbon leader', 'Maintains crisp vertical jigging sensitivity over rocky Northwoods reefs and weedlines.'),
            ('Long-Nose Split-Ring Pliers, Jaw Spreaders & Bolt Cutters', 'muskie pike fishing release pliers jaw spreaders', 'Protects both angler and trophy pike or muskie during fast boatside hook removal.'),
            ('Rubber-Coated Large Landing Net & Waterproof 36 in Bump Board', 'rubber coated large fishing landing net 36 inch bump board', 'Supports safe measurement and tangle-free release for walleye, smallmouth, and northern pike.'),
        ],
    },
    '/species/spot-croaker/': {
        'modified': '2026-12-25',
        'eyebrow': 'SPOT PIER, SURF & BAY BOTTOM TACKLE',
        'title': 'Light bottom-rig tackle and small hooks for spot',
        'intro': 'Spot (Leiostomus xanthurus) have small downward-pointing mouths and feed right on sandy bay and surf bottoms—small sharp hooks and sensitive light rods convert far more rapid taps into clean hookups.',
        'items': [
            ('6 ft 6 in to 7 ft Light or Medium-Light Saltwater Spinning Combo', 'light saltwater spinning rod reel combo 2500', 'Detects quick, light bottom taps along piers, bridges, and bay channels.'),
            ('Size 6 to 8 Long-Shank Baitholder or Small Circle Hooks', 'size 6 size 8 long shank baitholder fishing hooks saltwater', 'Fits the small mouth of spot cleanly for bloodworm strips, shrimp bits, or artificial bait strips.'),
            ('Double-Drop Hi-Lo Bottom Rigs & 1–2 oz Pyramid Sinkers', 'saltwater hi lo bottom fishing rigs 1 oz 2 oz pyramid sinkers', 'Holds two small baits cleanly just off sandy estuary and pier bottoms in moving tide.'),
            ('8–12 lb Braided Mainline & 15 lb Fluorocarbon Rig Leader', '10 lb braided fishing line 15 lb fluorocarbon leader', 'Keeps line profile thin in tidal current while staying sensitive to light bites.'),
        ],
    },
    '/species/warmouth/': {
        'modified': '2026-12-25',
        'eyebrow': 'WARMOUTH WEEDY BACKWATER PANFISH TACKLE',
        'title': 'Light cover-fishing tackle and small jigs for warmouth',
        'intro': 'Warmouth ambush prey from thick cypress roots, submerged brush, and shallow weed edges—step up slightly from ultralight trout gear so you can turn fish quickly out of heavy cover.',
        'items': [
            ('6 ft to 6 ft 6 in Light-Action Spinning Rod & 1000–2000 Reel', 'light action spinning fishing rod reel combo 2000', 'Combines panfish sensitivity with enough backbone to pull warmouth clear of brush and weeds.'),
            ('6–8 lb Monofilament or Fluorocarbon Line', '6 lb 8 lb fluorocarbon fishing line panfish', 'Resists abrasion around cypress knees, dock pilings, and submerged woody cover.'),
            ('1/16 to 1/8 oz Weedless Panfish Jigs & Small Soft-Plastic Craws', '1/16 oz weedless panfish jigs small crawfish soft plastics', 'Slips cleanly into dense lily pads and brush piles where larger-mouthed warmouth hold.'),
            ('Slip-Bobber Kit & Size 6 Aberdeen Live-Bait Hooks', 'slip bobber fishing float kit size 6 aberdeen hooks', 'Suspends worms, crickets, or small minnows right beside shady shoreline structure.'),
        ],
    },
    '/species/yellow-bullhead/': {
        'modified': '2026-12-25',
        'eyebrow': 'YELLOW BULLHEAD NIGHT & BOTTOM FISHING TACKLE',
        'title': 'Bottom rigs, circle hooks, and catfish tools for yellow bullhead',
        'intro': 'Yellow bullhead feed along weedy creek banks, pond bottoms, and slow backwaters mostly at dusk and after dark—simple sliding sinker rigs, small circle hooks, and a headlamp cover every outing.',
        'items': [
            ('6 ft 6 in Medium Spinning Rod & Reel Combo', '6ft 6in medium spinning fishing rod reel combo', 'Handles bottom weights and spirited bullhead pulls around pond weeds and bank roots.'),
            ('10–12 lb Monofilament Line & 1/4–1/2 oz Egg Sinkers', '10 lb monofilament fishing line egg sinkers catfish rig', 'Builds a snag-resistant Carolina bottom rig that lets fish pick up bait without feeling heavy weight.'),
            ('Size 2 to 1/0 Inline Circle Hooks & Swivel Kit', 'size 2 inline circle hooks barrel swivels fishing kit', 'Reduces deep-hooking when fishing nightcrawlers, chicken liver, or cut bait on bottom.'),
            ('Long-Nose Hook Remover Pliers & Hands-Free LED Headlamp', 'long nose fishing hook remover pliers led headlamp', 'Makes unhooking spined bullhead quick and safe during low-light and evening bites.'),
        ],
    },
    '/species/starry-flounder/': {
        'modified': '2026-12-25',
        'eyebrow': 'STARRY FLOUNDER ESTUARY & SURF FLATFISH TACKLE',
        'title': 'Estuary bottom rigs and flatfish tackle for starry flounder',
        'intro': 'Starry flounder patrol sandy Pacific bays, river mouths, and surf troughs from California to Alaska—carry sliding sinker rigs that keep bait near bottom and small sharp hooks suited to their compact mouths.',
        'items': [
            ('7 ft to 8 ft Medium Saltwater Spinning Combo (3000–4000 Reel)', '7ft medium saltwater spinning fishing combo 3000', 'Casts 1–3 oz sinkers cleanly into sandy estuary channels and nearshore surf troughs.'),
            ('20 lb Braided Mainline & 15–20 lb Fluorocarbon Leader', '20 lb braided fishing line 20 lb fluorocarbon leader', 'Cuts through strong Pacific tidal current while staying sensitive to subtle flatfish pickups.'),
            ('Fish-Finder Sliding Sinker Slides, 1–3 oz Pyramid Weights & Beads', 'fish finder rig sinker slides pyramid sinkers fishing beads', 'Adds flash and lets starry flounder move with shrimp, clam, or pileworm bait before feeling weight.'),
            ('Size 2 to 1/0 Baitholder Hooks & Compact 24 in Measuring Board', 'size 1 baitholder fishing hooks saltwater measuring board', 'Matches flatfish mouth size and verifies coastal state size rules quickly.'),
        ],
    },
    '/species/striped-marlin/': {
        'modified': '2026-12-25',
        'eyebrow': 'STRIPED MARLIN OFFSHORE TROLLING & LIVE-BAIT TACKLE',
        'title': 'Offshore billfish trolling, circle-hook, and leader gear for striped marlin',
        'intro': 'Striped marlin hunt baitballs along Pacific temperature breaks and drop-offs—most anglers target them on 30-pound-class conventional tackle with non-offset circle hooks for clean catch-and-release.',
        'items': [
            ('30-Class Two-Speed Lever-Drag Offshore Conventional Reel & Rod', '30 class two speed lever drag offshore trolling reel', 'Delivers smooth high-speed drag curves for long greyhounding runs on open Pacific water.'),
            ('50–65 lb Hollow-Core Braid & 80–150 lb Fluorocarbon Wind-On Leader', '65 lb braided line 100 lb fluorocarbon leader offshore', 'Pairs high spool capacity with bill-abrasion resistance during boatside leader work.'),
            ('Non-Offset Inline Circle Hooks (7/0–9/0) & Offshore Trolling Lures', 'non offset inline circle hooks 8/0 offshore marlin trolling lures', 'Encourages corner-of-mouth hooksets on pitched live baits and teaser-switch spreads.'),
            ('Wired Leader Gloves, Gimbal Fighting Belt & Billfish Release Dehooker', 'offshore fishing leader gloves gimbal fighting belt', 'Keeps hands safe while handling heavy leader and speeds up healthy in-water release.'),
        ],
    },
    '/species/shadow-bass/': {
        'modified': '2026-12-25',
        'eyebrow': 'SHADOW BASS STREAM & ROCKY CREEK TACKLE',
        'title': 'Ultralight and light stream tackle for shadow bass',
        'intro': 'Shadow bass hug limestone ledges, undercut banks, and shaded boulder eddies in clear Ozark and Gulf-slope streams—compact crawfish jigs and light spinning outfits excel in tight creek pools.',
        'items': [
            ('6 ft Light-Action Creek Spinning Rod & 1000–2000 Reel', '6ft light action creek spinning fishing rod reel combo', 'Delivers accurate underhand casts beneath overhanging stream banks and root wads.'),
            ('6 lb Fluorocarbon Line', '6 lb 100 percent fluorocarbon fishing line', 'Blends into clear limestone creek water while holding up against rocky bottom ledges.'),
            ('1/16 to 1/8 oz Finesse Crawfish Jigs & Small Curly-Tail Grubs', '1/16 oz finesse crawfish jigs small curly tail grubs', 'Imitates native creek crayfish and darters along shaded boulders and undercut banks.'),
            ('Polarized Amber Creek Glasses & Compact Rubber-Mesh Net', 'polarized amber fishing glasses rubber mesh creek net', 'Helps spot dark mottled shadow bass tucked beside limestone rock and ensures gentle release.'),
        ],
    },
    '/species/tiger-rockfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'TIGER ROCKFISH REEF & BOTTOMFISH TACKLE',
        'title': 'Deep-reef jigging and descending tackle for tiger rockfish',
        'intro': 'Tiger rockfish hold tightly inside deep Pacific rock crevices and caves from Alaska to California—heavy braid, compact vertical jigs, and a descending device protect bottomfish in deep water.',
        'items': [
            ('6 ft 6 in Medium-Heavy Jigging Rod & Line-Counter Conventional Reel', '6ft 6in medium heavy saltwater jigging rod line counter reel', 'Holds tight to rocky ledges and tracks exact depth over deep Pacific pinnacles.'),
            ('40–50 lb Braided Mainline & 40 lb Fluorocarbon Leader', '50 lb braided fishing line 40 lb fluorocarbon leader', 'Cuts strong coastal current with minimal bow and resists sharp basalt reef edges.'),
            ('4 to 8 oz Flutter Jigs & Shrimp-Fly Rockfish Rigs', '6 oz saltwater flutter jigs shrimp fly rockfish rig', 'Drops quickly to deep rocky structure where solitary tiger rockfish ambush crustaceans.'),
            ('Pressure-Activated Rockfish Descending Device', 'rockfish descending device saltwater barotrauma release tool', 'Required in many Pacific jurisdictions to safely return non-target rockfish to capture depth.'),
        ],
    },
    '/species/rock-greenling/': {
        'modified': '2026-12-26',
        'eyebrow': 'ROCK GREENLING KELP & JETTY TACKLE',
        'title': 'Rocky-shore and kelp-bed spinning tackle for rock greenling',
        'intro': 'Rock greenling patrol surge channels, kelp beds, and mussel-covered rocks along the North Pacific coast—abrasion-resistant line and compact weedless swimbaits reduce snags in heavy rock.',
        'items': [
            ('7 ft 6 in Medium-Heavy Shore Spinning Rod & 4000 Reel', '7ft 6in medium heavy inshore spinning rod 4000 reel', 'Gives leverage to pull kelp-bed greenling clear of surge crevices before they wedge in rock.'),
            ('20–30 lb Braided Line & 15–20 lb Fluorocarbon Leader', '20 lb braided line 20 lb fluorocarbon leader', 'Maintains bottom feel around barnacle-encrusted jetties and kelp stalks.'),
            ('1/2 to 1 oz Swimbaits & 1/0–2/0 Baitholder Hooks', 'saltwater paddle tail swimbaits 1/2 oz jigheads baitholder hooks', 'Matches small crabs, shrimp, and baitfish along rocky intertidal ledges.'),
            ('Cleated Rock-Hopping Boots & Long-Nose Saltwater Pliers', 'studded wading boots rocky shoreline saltwater fishing pliers', 'Improves footing on wet coastal algae and speeds up hook removal in surge zones.'),
        ],
    },
    '/species/whitespotted-greenling/': {
        'modified': '2026-12-26',
        'eyebrow': 'WHITESPOTTED GREENLING PIER & KELP TACKLE',
        'title': 'Light saltwater tackle for whitespotted greenling',
        'intro': 'Whitespotted greenling feed over eelgrass beds, rocky piers, and shallow Pacific kelp edges—light-to-medium spinning tackle and small clam or shrimp baits produce steady action from shore or dock.',
        'items': [
            ('7 ft Medium-Light Saltwater Spinning Rod & 2500–3000 Reel', '7ft medium light saltwater spinning rod 3000 reel', 'Detects light bites over eelgrass flats and rocky pier pilings.'),
            ('15 lb Braided Line & 10–12 lb Fluorocarbon Leader', '15 lb braided fishing line 12 lb fluorocarbon leader', 'Casts light rigs cleanly in coastal breeze while resisting barnacle abrasion.'),
            ('Size 2–1/0 Hi-Lo Bottom Rigs & 1/4–1/2 oz Curly-Tail Jigs', 'saltwater hi lo bottom rigs 3/8 oz curly tail jigs', 'Presents small shrimp, clam strips, or soft plastics right along sandy rock transitions.'),
            ('Stainless Bait Knife & Compact Waterproof Tackle Box', 'stainless bait knife waterproof saltwater tackle box', 'Keeps cut bait prep clean and protects terminal tackle from salt spray.'),
        ],
    },
    '/species/pygmy-whitefish/': {
        'modified': '2026-12-26',
        'eyebrow': 'PYGMY WHITEFISH COLDWATER & DEEP-LAKE TACKLE',
        'title': 'Ultralight coldwater tackle for pygmy whitefish',
        'intro': 'Pygmy whitefish inhabit cold glacial lakes and deep oligotrophic basins across Alaska, western Canada, and Lake Superior—ultralight fluorocarbon and tiny micro-jigs match their small subterminal mouths.',
        'items': [
            ('6 ft Ultralight Fast-Action Spinning Rod & 1000 Reel', '6ft ultralight spinning fishing rod 1000 reel', 'Protects light line and soft mouths when targeting small coldwater whitefish.'),
            ('4 lb Fluorocarbon Fishing Line', '4 lb 100 percent fluorocarbon fishing line', 'Sinks quickly in clear glacial lakes and stays nearly invisible over gravel flats.'),
            ('1/32 to 1/16 oz Tungsten Micro-Jigs & Size 12–14 Nymphs', '1/32 oz tungsten micro jigs size 12 beadhead nymphs', 'Imitates midges, scuds, and aquatic insect larvae near deep cold lake basins.'),
            ('Barbless Forceps & Compact Soft-Mesh Release Net', 'barbless fishing hemostat forceps soft mesh trout net', 'Speeds up gentle catch-and-release in cold northern waters where native whitefish populations are sensitive.'),
        ],
    },
    '/species/pompano-dolphinfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'POMPANO DOLPHINFISH OFFSHORE WEEDLINE TACKLE',
        'title': 'Light offshore spinning and trolling tackle for pompano dolphinfish',
        'intro': 'Pompano dolphinfish school around floating sargassum weedlines and current rips in warm Atlantic and Gulf waters—fast-action 3000–5000 spinning outfits and compact trolling feathers keep schools boatside.',
        'items': [
            ('7 ft Medium-Heavy Inshore-Offshore Spinning Rod & 4000–5000 Reel', '7ft medium heavy saltwater spinning rod 5000 reel', 'Handles fast surface runs and acrobatic jumps around offshore weedlines.'),
            ('20–30 lb Braided Mainline & 30 lb Fluorocarbon Leader', '30 lb braided saltwater line 30 lb fluorocarbon leader', 'Provides long casts to cruising weedline schools with enough leader strength for quick boatside control.'),
            ('3 to 4 in Trolling Feathers, Small Bucktail Jigs & 3/0–4/0 Circle Hooks', 'offshore trolling feathers 1 oz bucktail jigs 4/0 circle hooks', 'Covers both blind weedline trolling and pitched live-bait or strip-bait follow-ups.'),
            ('Polarized Blue-Mirror Offshore Sunglasses & Dehooking Tool', 'polarized blue mirror offshore fishing sunglasses dehooker', 'Spots golden flashes along sargassum mats and unhooks lively schoolies safely.'),
        ],
    },
    '/north-america/canada/regions/pacific-canada/': {
        'modified': '2026-12-26',
        'eyebrow': 'PACIFIC CANADA SALMON, STEELHEAD & HALIBUT TACKLE',
        'title': 'Essential coastal and river gear for Pacific Canada',
        'intro': 'British Columbia and Yukon waters span coastal salmon inlets, clear steelhead rivers, and deep halibut reefs—reliable rain layers, barbless terminal tackle, and medium-to-heavy rods cover most trips.',
        'items': [
            ('9 ft Medium-Heavy Salmon-Steelhead Rod & 4000–5000 Reel', '9ft salmon steelhead spinning rod 4000 reel', 'Handles coastal river coho, chinook, and estuary casting across British Columbia.'),
            ('30 lb Braided Line & 15–20 lb Fluorocarbon Leader', '30 lb braided fishing line 15 lb fluorocarbon leader', 'Balances long drift control in clear glacial rivers with abrasion resistance around boulders.'),
            ('Barbless Inline Single Hooks, Spoons & Twitching Jigs', 'barbless single salmon hooks 1/2 oz spoons twitching jigs', 'Meets British Columbia single-barbless rules across regulated salmon and trout waters.'),
            ('Waterproof Coastal Rain Shell & Breathable Chest Waders', 'waterproof fishing rain jacket breathable chest waders', 'Keeps you dry through steady Pacific Northwest mist and cold river crossings.'),
        ],
    },
    '/north-america/united-states/regions/appalachia/': {
        'modified': '2026-12-26',
        'eyebrow': 'APPALACHIA MOUNTAIN TROUT & SMALLMOUTH TACKLE',
        'title': 'Mountain stream and river gear for Appalachia',
        'intro': 'Appalachian fisheries run from cold hemlock brook-trout creeks to broad limestone smallmouth rivers—compact fly or ultralight spinning outfits paired with sturdy wading traction cover high-gradient water.',
        'items': [
            ('7 ft 6 in 3–4 wt Creek Fly Rod or 6 ft 6 in Light Spinning Combo', '7ft 6in 4wt fly rod combo light spinning trout rod', 'Navigates tight rhododendron-lined mountain streams and clear tailwater pools.'),
            ('4–6 lb Fluorocarbon Tippet & Line', '5x fluorocarbon tippet 6 lb fluorocarbon fishing line', 'Presents dry flies, nymphs, and crawfish plastics stealthily in gin-clear mountain water.'),
            ('Dry-Dropper Trout Fly Assortment & 1/8 oz Ned-Rig Jigs', 'appalachian trout fly assortment 1/8 oz ned rig crawfish jigs', 'Covers hatching mountain creeks as well as rocky smallmouth shoals.'),
            ('Rubber-Sole Wading Boots with Studs & Compact Rubber Landing Net', 'wading boots with studs rubber mesh trout landing net', 'Grips slick Appalachian sandstone and protects coldwater trout during release.'),
        ],
    },
    '/north-america/united-states/regions/great-lakes-upper-midwest/': {
        'modified': '2026-12-26',
        'eyebrow': 'GREAT LAKES & UPPER MIDWEST WALLEYE, BASS & ICE TACKLE',
        'title': 'Multi-species lake, river, and ice gear for the Upper Midwest',
        'intro': 'Great Lakes tributaries and glacial northern lakes demand versatile setups for walleye, smallmouth bass, pike, and winter ice—sensitive jigging rods and cold-weather safety gear earn their space.',
        'items': [
            ('7 ft Medium-Light Extra-Fast Walleye Spinning Rod & 2500 Reel', '7ft medium light extra fast walleye spinning rod 2500 reel', 'Transmits subtle walleye and smallmouth taps on rocky reefs and river current seams.'),
            ('10–15 lb Hi-Vis Braid & 8–10 lb Fluorocarbon Leader', '10 lb hi vis braided line 8 lb fluorocarbon leader', 'Makes line-watching easy when jigging windblown walleye breaks and deep drop-offs.'),
            ('1/8 to 3/8 oz Jigheads, Shad Crankbaits & Wire Pike Leaders', 'walleye jigheads shad crankbaits steel pike leaders', 'Adapts quickly between walleye reefs, smallmouth boulders, and toothy northern pike weeds.'),
            ('Retractable Ice Safety Picks & Insulated Waterproof Boat Gloves', 'ice fishing safety picks waterproof cold weather fishing gloves', 'Adds essential safety on early-winter northern lakes and cold Great Lakes spring mornings.'),
        ],
    },
    '/north-america/united-states/regions/great-plains/': {
        'modified': '2026-12-26',
        'eyebrow': 'GREAT PLAINS RESERVOIR WALLEYE & CATFISH TACKLE',
        'title': 'Wind-ready reservoir gear for the Great Plains',
        'intro': 'Big Missouri River impoundments and wind-swept plains reservoirs call for bottom-bouncing walleye rigs, sturdy catfish combos, and drift socks that hold speed in prairie crosswinds.',
        'items': [
            ('7 ft Medium-Heavy Baitcasting or Spinning Rod & 3000–4000 Reel', '7ft medium heavy walleye catfish rod reel combo', 'Handles bottom bouncers, big river channel catfish, and reservoir hybrid stripers.'),
            ('20 lb Braided Line & 12–15 lb Fluorocarbon Leader', '20 lb braided line 15 lb fluorocarbon leader', 'Cuts stiff plains wind and maintains contact with rocky reservoir points.'),
            ('1 to 3 oz Bottom Bouncers, Crawler Harnesses & 5/0 Circle Hooks', 'walleye bottom bouncers crawler harnesses 5/0 circle hooks', 'Covers drifting flooded timber for walleye and anchoring channel edges for catfish.'),
            ('36 to 48 in Boat Drift Sock & Polarized Wind-Wrap Sunglasses', 'fishing boat drift sock polarized wraparound sunglasses', 'Slows wind drift over structure and shields eyes from open-prairie glare.'),
        ],
    },
    '/north-america/united-states/regions/mid-atlantic/': {
        'modified': '2026-12-26',
        'eyebrow': 'MID-ATLANTIC BAY, SURF & TAILWATER TACKLE',
        'title': 'Chesapeake, Delaware Bay, and coastal surf gear for the Mid-Atlantic',
        'intro': 'Mid-Atlantic anglers split time between tidal estuaries for striped bass, coastal surf beaches, and limestone trout streams—corrosion-resistant reels and inline circle hooks match regional rules.',
        'items': [
            ('7 ft 6 in Medium-Heavy Inshore Spinning Rod & Sealed 4000 Reel', '7ft 6in inshore spinning rod sealed saltwater 4000 reel', 'Casts bucktails, topwaters, and paddle-tails along Chesapeake channel edges and rock jetties.'),
            ('20–30 lb Braided Line & 25–30 lb Fluorocarbon Leader', '30 lb braided saltwater line 30 lb fluorocarbon leader', 'Withstands oyster-bar abrasion and bridge-piling structure across Mid-Atlantic bays.'),
            ('Non-Offset Inline Circle Hooks (5/0–8/0) & 1 to 2 oz Bucktail Jigs', 'non offset inline circle hooks 7/0 white bucktail jigs', 'Meets Atlantic striped bass bait-hook rules while covering jigging along tidal rips.'),
            ('Compact 48 in Fish Measuring Board & Stainless Saltwater Pliers', 'fishing measuring board 48 inch stainless saltwater pliers', 'Confirms tight coastal slot limits accurately and handles treble hooks safely.'),
        ],
    },
    '/north-america/united-states/regions/pacific-desert-southwest/': {
        'modified': '2026-12-26',
        'eyebrow': 'PACIFIC & DESERT SOUTHWEST BASS, TROUT & COASTAL TACKLE',
        'title': 'Clear-water reservoir, kelp, and sun-ready gear for the Southwest',
        'intro': 'From deep canyon reservoirs and Sierra trout streams to Southern California kelp edges, intense sun and clear water reward light fluorocarbon, versatile spinning setups, and UPF sun gear.',
        'items': [
            ('7 ft Medium Spinning Rod & 3000 Salt-Freshwater Reel', '7ft medium spinning fishing rod 3000 reel', 'Bridges finesse canyon-lake bass presentations, stocked trout, and light coastal bays.'),
            ('10–15 lb Braided Line & 6–10 lb Fluorocarbon Leader', '15 lb braid 8 lb fluorocarbon fishing leader', 'Stays low-visibility in ultra-clear desert impoundments and alpine tailwaters.'),
            ('Drop-Shot Finesse Worms, 1/4 oz Kastmaster Spoons & Swimbaits', 'drop shot finesse worms 1/4 oz metal spoons paddle tail swimbaits', 'Matches threadfin shad and baitfish from deep canyon cliffs to coastal harbors.'),
            ('UPF 50+ Sun Hoodie, Neck Gaiter & Polarized Copper Lenses', 'upf 50 fishing sun hoodie polarized copper fishing glasses', 'Protects against high desert UV and reveals shallow structure in bright glare.'),
        ],
    },
    '/north-america/united-states/regions/southeast/': {
        'modified': '2026-12-26',
        'eyebrow': 'SOUTHEAST BASS, REDFISH & MARSH TACKLE',
        'title': 'Warmwater lake and coastal marsh tackle for the Southeast',
        'intro': 'Southeast fishing stretches from cypress-lined bass reservoirs to Gulf and Atlantic redfish flats—braided line for heavy cover, weedless soft plastics, and breathable sun protection cover every season.',
        'items': [
            ('7 ft 3 in Medium-Heavy Casting or Inshore Spinning Combo', '7ft 3in medium heavy inshore bass fishing rod reel combo', 'Handles heavy grass-mat bass, dock-skipping, and slot redfish along spartina edges.'),
            ('30 lb Braided Line & 15–20 lb Fluorocarbon Leader', '30 lb braided line 20 lb fluorocarbon leader', 'Slices lily pads and resists oyster shells across tidal marshes and southern reservoirs.'),
            ('3/8 oz Weedless Swim Jigs, Gold Spoons & 3/0 EWG Soft Plastics', '3/8 oz weedless swim jigs gold fishing spoons 3/0 ewg hooks', 'Works cleanly through cypress knees, grass beds, and shallow mudflats.'),
            ('Ventilated UPF 50+ Shirt, Fish Grips & Compact Dry Bag', 'upf 50 fishing shirt fish lip gripper waterproof dry bag', 'Keeps gear dry during sudden southern squalls and makes toothy saltwater landings safer.'),
        ],
    },
    '/species/redstripe-rockfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'REDSTRIPE ROCKFISH REEF & SLOPE TACKLE',
        'title': 'Offshore jigging and descending tackle for redstripe rockfish',
        'intro': 'Redstripe rockfish school over deep Pacific reefs and rocky slopes from Alaska to Baja—compact vertical jigs, sensitive braid, and a descending device cover deepwater bottomfishing.',
        'items': [
            ('6 ft 6 in Medium-Heavy Jigging Rod & Line-Counter Reel', '6ft 6in medium heavy saltwater jigging rod line counter reel', 'Keeps jigs positioned cleanly above suspended schools over deep rocky ledges.'),
            ('40 lb Braided Mainline & 30 lb Fluorocarbon Leader', '40 lb braided fishing line 30 lb fluorocarbon leader', 'Cuts offshore drift current with minimal scope so light rockfish bites register fast.'),
            ('4 to 6 oz Metal Vertical Jigs & Two-Hook Shrimp-Fly Rigs', '4 oz saltwater vertical fishing jigs shrimp fly rockfish rig', 'Drops quickly through midwater current to target schooling reef rockfish.'),
            ('Pressure-Activated Rockfish Descending Device', 'rockfish descending device saltwater barotrauma release tool', 'Returns non-target or undersized deepwater rockfish safely to capture depth.'),
        ],
    },
    '/species/rosethorn-rockfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'ROSETHORN ROCKFISH DEEP REEF TACKLE',
        'title': 'Deep-shelf bottomfishing tackle for rosethorn rockfish',
        'intro': 'Rosethorn rockfish hug deep rocky ledges and boulder edges along the outer Pacific shelf—medium-heavy bottom gear, braided line, and compact bait rigs keep presentations right on the rocks.',
        'items': [
            ('6 ft 6 in Medium-Heavy Saltwater Boat Rod & Conventional Reel', '6ft 6in medium heavy saltwater boat rod conventional reel', 'Gives smooth cranking power for deep coastal drops over rocky Pacific structure.'),
            ('40–50 lb Braided Line & 30 lb Fluorocarbon Leader', '40 lb braided fishing line 30 lb fluorocarbon leader', 'Transmits subtle bottom taps in deep water while resisting sharp rock abrasion.'),
            ('6 to 10 oz Torpedo Sinkers & 2/0–4/0 Circle-Hook Bottom Rigs', '8 oz saltwater torpedo fishing sinkers 3/0 circle hook bottom rig', 'Holds squid or herring strips steady along boulder-strewn shelf breaks.'),
            ('Rockfish Descending Device & Heavy-Duty Saltwater Pliers', 'rockfish descending device saltwater fishing pliers', 'Supports safe barotrauma release and quick unhooking of spiny deepwater rockfish.'),
        ],
    },
    '/species/sharpchin-rockfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'SHARPCHIN ROCKFISH DEEP SLOPE TACKLE',
        'title': 'Deepwater rockfish jigging and bait gear for sharpchin rockfish',
        'intro': 'Sharpchin rockfish gather over deep mud-and-boulder transitions along the North Pacific shelf—sensitive braided mainline, compact jigs, and a release weight help anglers fish deep drops responsibly.',
        'items': [
            ('6 ft 6 in Medium-Heavy Slow-Pitch Jigging Rod & Star-Drag Reel', '6ft 6in slow pitch saltwater jigging rod star drag reel', 'Matches compact metal jigs and small bait rigs across deep continental-shelf reefs.'),
            ('30–40 lb Braided Mainline & 25–30 lb Fluorocarbon Leader', '30 lb braided fishing line 25 lb fluorocarbon leader', 'Reduces line belly in deep coastal currents for crisp jig control.'),
            ('3 to 6 oz Slow-Pitch Jigs & Size 1/0–3/0 Circle Hooks', '4 oz slow pitch saltwater jigs 2/0 circle hooks', 'Matches small euphausiids, shrimp, and baitfish along deep rock transitions.'),
            ('Weighted Rockfish Descending Device & Line Clipper', 'rockfish descending device braided line cutter', 'Helps descend released rockfish promptly after barotrauma in deep water.'),
        ],
    },
    '/species/shortbelly-rockfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'SHORTBELLY ROCKFISH MIDWATER TACKLE',
        'title': 'Light offshore jigging and sabiki gear for shortbelly rockfish',
        'intro': 'Shortbelly rockfish form tight midwater schools along Pacific canyon edges and shelf breaks—light-to-medium saltwater rods, small multi-hook rigs, and braid make locating suspended schools straightforward.',
        'items': [
            ('7 ft Medium Saltwater Spinning or Boat Rod & 4000 Reel', '7ft medium saltwater spinning rod 4000 reel', 'Detects light taps from small schooling midwater rockfish off canyon edges.'),
            ('20–30 lb Braided Line & 15–20 lb Fluorocarbon Leader', '20 lb braided fishing line 15 lb fluorocarbon leader', 'Keeps thin profile in offshore current while providing direct bite sensitivity.'),
            ('Size 4–1/0 Sabiki Rigs & 2 to 4 oz Slim Metal Jigs', 'saltwater sabiki bait rigs 2 oz slim metal jigs', 'Imitates krill and small pelagic forage suspended above shelf ledges.'),
            ('Pressure-Activated Descending Device & Stainless Dehooker', 'rockfish descending device stainless steel fish dehooker', 'Speeds up clean releases and safe deepwater recompression when needed.'),
        ],
    },
    '/species/mexican-rockfish/': {
        'modified': '2026-12-26',
        'eyebrow': 'MEXICAN ROCKFISH DEEP REEF TACKLE',
        'title': 'Deepwater rockfish tackle for Mexican rockfish',
        'intro': 'Mexican rockfish inhabit deep rocky slopes and offshore banks from Southern California to Baja—heavy braided line, deep-drop weights, and circle-hook rigs hold steady over deep structure.',
        'items': [
            ('6 ft 6 in Heavy Saltwater Boat Rod & High-Capacity Conventional Reel', '6ft 6in heavy saltwater boat rod conventional reel', 'Retrieves heavy sinkers and deep-reef catches efficiently from offshore banks.'),
            ('50 lb Braided Mainline & 40 lb Fluorocarbon Leader', '50 lb braided fishing line 40 lb fluorocarbon leader', 'Eliminates stretch on deep drops and stands up to sharp volcanic reef edges.'),
            ('8 to 16 oz Bank Sinkers & 4/0–6/0 Circle-Hook Double Dropper Rigs', '12 oz saltwater bank sinkers 5/0 circle hook dropper rig', 'Keeps cut squid or sardine chunks pinned right along deep canyon walls.'),
            ('Rockfish Descending Device & Cut-Resistant Fillet Gloves', 'rockfish descending device cut resistant fishing gloves', 'Protects hands from dorsal spines and supports safe deepwater catch release.'),
        ],
    },
    '/species/masked-greenling/': {
        'modified': '2026-12-26',
        'eyebrow': 'MASKED GREENLING KELP & SHORE TACKLE',
        'title': 'Coastal rocky-shore spinning tackle for masked greenling',
        'intro': 'Masked greenling hunt small crustaceans and baitfish along North Pacific kelp beds, tidepools, and rocky shorelines—abrasion-resistant braid, compact jigheads, and grippy footwear cover coastal shore casting.',
        'items': [
            ('7 ft 6 in Medium Saltwater Spinning Rod & 3000–4000 Reel', '7ft 6in medium saltwater spinning rod 3000 reel', 'Casts light soft plastics and bait rigs over rocky surge channels and kelp edges.'),
            ('20 lb Braided Line & 15 lb Fluorocarbon Leader', '20 lb braided fishing line 15 lb fluorocarbon leader', 'Resists barnacles and sharp coastal boulders while keeping bottom contact clear.'),
            ('1/4 to 3/4 oz Jigheads, Curly-Tail Grubs & Size 1–2/0 Baitholder Hooks', '1/2 oz saltwater jigheads curly tail grubs baitholder hooks', 'Presents small shrimp, clam strips, or soft plastics around coastal rocks.'),
            ('Studded Wading Boots & Corrosion-Resistant Split-Ring Pliers', 'studded wading boots saltwater fishing pliers', 'Improves footing on wet kelp-draped rocks and handles quick hook removal.'),
        ],
    },
    '/continents/europe/': {
        'modified': '2026-12-26',
        'eyebrow': 'EUROPEAN TRAVEL & MULTISPECIES TACKLE',
        'title': 'Packable fly and spinning gear for European fishing trips',
        'intro': 'European fishing spans alpine chalk-stream trout, Nordic sea-run salmon, and Mediterranean rocky coasts—multi-piece travel rods, barbless terminal tackle, and breathable rain layers travel easily across borders.',
        'items': [
            ('9 ft 4-Piece 5-Weight Travel Fly Rod & Disc-Drag Reel', '9ft 4 piece 5 weight travel fly rod reel combo', 'Fits airline carry-on tubes for alpine trout rivers, chalk streams, and grayling waters.'),
            ('7 ft 4-Piece Medium Travel Spinning Rod & 3000 Reel', '7ft 4 piece medium travel spinning rod 3000 reel', 'Covers European perch, zander, sea trout, and rocky coastal spinning from one compact pack.'),
            ('Barbless Dry Flies, Tungsten Nymphs & 5X–3X Fluorocarbon Tippet', 'barbless dry fly nymph assortment fluorocarbon tippet', 'Meets strict barbless catch-and-release rules common across European river beats.'),
            ('Breathable Waterproof Wading Jacket & Polarized Amber Sunglasses', 'waterproof breathable wading jacket polarized amber fishing glasses', 'Handles shifting mountain and coastal weather while improving river sight-fishing clarity.'),
        ],
    },
    '/continents/europe/regions/alpine-adriatic/': {
        'modified': '2026-12-26',
        'eyebrow': 'ALPINE & ADRIATIC CLEAR-WATER TACKLE',
        'title': 'Clear-river fly tackle for Alpine and Adriatic marble trout waters',
        'intro': 'Glacial-fed Alpine and Adriatic rivers like the Soca demand stealthy long leaders, barbless flies, and sure-footed wading gear for spooky marble trout, brown trout, and grayling.',
        'items': [
            ('9 ft 4-Piece 5-Weight or 6-Weight Fast-Action Fly Rod', '9ft 4 piece 5 weight graphite fly rod', 'Handles both delicate dry-fly presentations and weighted streamers in emerald pools.'),
            ('Weight-Forward Floating Fly Line & 9 ft 4X–6X Fluorocarbon Leaders', 'weight forward floating fly line 5x fluorocarbon tapered leaders', 'Turns over long, low-visibility leaders in gin-clear limestone rivers.'),
            ('Barbless Tungsten Perdigons, CDC Dry Flies & Articulated Streamers', 'barbless tungsten perdigon nymphs cdc dry flies', 'Matches strict single-barbless-hook regulations on Alpine-Adriatic trout beats.'),
            ('Breathable Stockingfoot Waders & Rubber-Sole Wading Boots', 'breathable stockingfoot waders rubber sole wading boots', 'Rubber soles clean and dry fast between river valleys to prevent aquatic invasive transfer.'),
        ],
    },
    '/continents/oceania/regions/australia/': {
        'modified': '2026-12-26',
        'eyebrow': 'AUSTRALIAN INSHORE, ESTUARY & TROPICAL TACKLE',
        'title': 'Versatile saltwater and tropical tackle for Australian fisheries',
        'intro': 'Australian waters range from tropical barramundi floodplains and coral reefs to southern estuary flathead and bream—corrosion-sealed reels, heavy leaders, and UPF sun protection anchor every kit.',
        'items': [
            ('7 ft Medium-Heavy Travel Spinning Rod & Sealed 4000 Reel', '7ft medium heavy travel saltwater spinning rod 4000 reel', 'Handles mangrove snags, tropical barramundi runs, and coastal headland casting.'),
            ('20–30 lb Braided Mainline & 30–50 lb Fluorocarbon Shock Leader', '30 lb braided fishing line 40 lb fluorocarbon leader', 'Resists raspy barramundi gill plates, oyster racks, and rocky reef structure.'),
            ('Shallow-Diving Minnow Plugs, Soft Vibes & 4/0–6/0 Jigheads', 'shallow diving saltwater jerkbait minnow soft vibration fishing lures', 'Covers tropical tidal creeks, mangrove drains, and southern estuarine drop-offs.'),
            ('UPF 50+ Sun Hoodie, Wide-Brim Hat & Polarized Copper Glasses', 'upf 50 fishing sun hoodie wide brim sun hat polarized copper sunglasses', 'Provides strong UV protection and cuts bright glare over shallow flats.'),
        ],
    },
    '/countries/australia/': {
        'modified': '2026-12-26',
        'eyebrow': 'AUSTRALIA TRIP PACKING & TACKLE LIST',
        'title': 'Travel tackle essentials for Australian freshwater and saltwater trips',
        'intro': 'From Tasmania highland trout lakes to Northern Territory barramundi creeks and offshore reefs, packable travel rods, abrasion-resistant leaders, and sun gear prepare you for Australian conditions.',
        'items': [
            ('7 ft 4-Piece Medium-Heavy Saltwater Travel Rod & 4000–5000 Reel', '7ft 4 piece saltwater travel spinning rod 4000 reel', 'Packs neatly for domestic Australian flights while handling coastal and tropical gamefish.'),
            ('20–40 lb Braided Line & Assorted 15–50 lb Fluorocarbon Leaders', '30 lb braided fishing line fluorocarbon leader assortment', 'Adapts quickly from finicky highland trout to mangrove snags and reef edges.'),
            ('Topwater Walk-the-Dog Plugs, Paddle-Tail Swimbaits & Metal Slugs', 'saltwater topwater plugs paddle tail swimbaits metal casting jigs', 'Matches mullet, prawns, and baitfish across estuaries, beaches, and tropical billabongs.'),
            ('Waterproof Dry Bag, Dehooking Pliers & UPF 50+ Sun Gloves', 'waterproof fishing dry bag saltwater pliers upf 50 sun gloves', 'Protects electronics on open skiffs and guards hands against strong southern UV.'),
        ],
    },
    '/continents/south-america/regions/patagonia-southern-cone/': {
        'modified': '2026-12-26',
        'eyebrow': 'PATAGONIA WIND & FREESTONE RIVER TACKLE',
        'title': 'Wind-cutting fly tackle for Patagonia rivers and lakes',
        'intro': 'Patagonian trout and sea-run brown rivers are famous for relentless afternoon wind and big water—fast-action 6-weight rods, sink-tip lines, and windproof layering keep you casting all day.',
        'items': [
            ('9 ft 4-Piece 6-Weight Fast-Action Fly Rod & Sealed Disc-Drag Reel', '9ft 4 piece 6 weight fast action fly rod sealed drag reel', 'Punches tight loops through stiff Patagonian gusts and turns large freestone trout.'),
            ('Heavy-Head Floating Fly Line & 150–200 gr Sink-Tip Line', 'weight forward floating fly line 200 grain sink tip fly line', 'Covers both dry-dropper foam banks and deep pool streamer swings.'),
            ('Foam Attractors, Woolly Buggers & 2X–4X Fluorocarbon Tippet', 'foam terrestrial flies woolly bugger streamers 3x fluorocarbon tippet', 'Matches large wind-blown terrestrials and deep-holding Patagonian baitfish.'),
            ('Breathable Chest Waders, Merino Midlayer & Windproof Shell', 'breathable chest waders merino wool midlayer windproof wading jacket', 'Blocks icy Andean runoff and sudden gusts along open river valleys.'),
        ],
    },
    '/north-america/united-states/alaska/situk-river-river-salmon/': {
        'modified': '2026-12-28',
        'eyebrow': 'YAKUTAT & SITUK RIVER SALMON TACKLE',
        'title': 'Salmon and steelhead tackle for the Situk River',
        'intro': 'Situk River runs of silver salmon, steelhead, and sockeye weave through mossy timber and clear gravel bars—bring an 8-weight fly outfit or medium-heavy drift rod, barbless terminal gear, and breathable rain layers.',
        'items': [
            ('9 ft 8-Weight Fly Rod & Sealed Disc-Drag Reel Combo', '9ft 8 weight fly rod sealed drag reel salmon steelhead', 'Turns bright coho and sea-run steelhead away from Situk logjams cleanly.'),
            ('8 ft 6 in Medium-Heavy Drift Spinning Rod & 3000–4000 Reel', '8ft 6in medium heavy salmon steelhead spinning rod 3000 reel', 'Handles spinners, jigs under floats, and drifting beads in steady current.'),
            ('Single-Hook Salmon Spinners, Marabou Jigs & 12–15 lb Fluorocarbon Leader', 'single hook salmon spinners marabou jigs 12 lb fluorocarbon leader', 'Matches coastal Alaska selective-gear rules and clear glacial-fed runs.'),
            ('Breathable Chest Waders, Rubber-Sole Boots & Rain Shell', 'breathable chest waders rubber sole wading boots waterproof rain jacket', 'Rubber soles meet Alaska felt-sole bans and stay dry through coastal rain.'),
        ],
    },
    '/north-america/united-states/florida/islamorada-flats-saltwater-flats/': {
        'modified': '2026-12-28',
        'eyebrow': 'ISLAMORADA BACKCOUNTRY & FLATS TACKLE',
        'title': 'Shallow-flats gear for Islamorada bonefish and permit',
        'intro': 'Sight-fishing clear Florida Keys turtle-grass and marl flats rewards crisp casting accuracy, high-contrast polarized lenses, and light corrosion-sealed tackle.',
        'items': [
            ('9 ft 8-Weight to 10-Weight Saltwater Fly Rod & Sealed Reel', '9ft 8 weight saltwater flats fly rod sealed drag reel', 'Delivers crab and shrimp flies cleanly across Keys trade winds.'),
            ('7 ft Medium-Light Inshore Spinning Rod & 2500–3000 Saltwater Reel', '7ft medium light inshore saltwater spinning rod 3000 reel', 'Pitches light jigheads and shrimp gently to tailing bonefish and permit.'),
            ('10–15 lb Braided Line, 12–20 lb Fluorocarbon Leader & Flats Crab Flies', '15 lb braided fishing line 15 lb fluorocarbon leader permit crab flies', 'Stays low-visibility over bright sand and turtle grass while resisting coral scuffs.'),
            ('Polarized Amber/Copper Flats Sunglasses & UPF 50+ Sun Hoodie', 'polarized copper flats fishing sunglasses upf 50 sun hoodie', 'Spots subtle bonefish shadows and nervous water across bright noon glare.'),
        ],
    },
    '/north-america/united-states/florida/lake-okeechobee-lake-and-reservoir-bass/': {
        'modified': '2026-12-28',
        'eyebrow': 'LAKE OKEECHOBEE HEAVY-COVER BASS TACKLE',
        'title': 'Heavy-grass flipping and topwater tackle for Lake Okeechobee',
        'intro': 'Okeechobee bass hold inside dense hydrilla, Kissimmee grass, and cattail edges—heavy-power rods, braided mainline, and snagless terminal tackle keep big Florida-strain largemouth out of thick mats.',
        'items': [
            ('7 ft 3 in to 7 ft 6 in Heavy-Power Baitcasting Rod & 7.3:1 Reel', '7ft 6in heavy power bass flipping baitcasting rod reel', 'Provides leverage to winch heavy bass out of thick grass mats and reeds.'),
            ('50–65 lb Braided Mainline & 1/2 to 1.5 oz Tungsten Flipping Weights', '65 lb braided fishing line tungsten flipping weights pegged', 'Slices cleanly through canopy mats without stretching on close-quarters hooksets.'),
            ('Hollow-Body Topwater Frogs, Weedless Swim Jigs & 4/0–5/0 EWG Hooks', 'hollow body topwater bass frogs weedless swim jigs 5/0 ewg hooks', 'Works over matted vegetation and open grass pockets at dawn and midday.'),
            ('Polarized Amber Sunglasses, Sun Gloves & Long-Nose Pliers', 'polarized amber bass sunglasses upf sun gloves fishing pliers', 'Reveals subtle grass lanes and protects hands during long sunny runs.'),
        ],
    },
    '/north-america/united-states/georgia/lake-lanier-lake-and-reservoir-bass/': {
        'modified': '2026-12-28',
        'eyebrow': 'LAKE LANIER CLEAR-WATER BASS & STRIPER TACKLE',
        'title': 'Clear-reservoir tackle for Lake Lanier spotted bass and stripers',
        'intro': 'Deep, clear timber points and brushpiles on Lake Lanier reward finesse fluorocarbon spinning setups for spotted bass alongside medium-heavy gear for open-water stripers.',
        'items': [
            ('7 ft Medium-Light Finesse Spinning Rod & 2500 Spinning Reel', '7ft medium light finesse spinning rod 2500 reel bass', 'Casts drop shots, shaky heads, and underspins cleanly over deep brushpiles.'),
            ('7 ft Medium-Heavy Casting Rod & High-Speed Baitcasting Reel', '7ft medium heavy baitcasting rod reel combo bass striper', 'Works topwater walking plugs, swimbaits, and bucktails over herring points.'),
            ('8–12 lb 100% Fluorocarbon Line, Shaky Heads & Topwater Walking Plugs', '10 lb fluorocarbon fishing line shaky head jigs topwater walking bait', 'Matches blueback herring forage in Lanier’s clear highland water.'),
            ('Portable Depth Finder / Sonar & Rubber-Mesh Landing Net', 'portable fish finder depth sonar rubber mesh bass landing net', 'Locates submerged timber edges and lands hard-fighting stripers cleanly.'),
        ],
    },
    '/north-america/united-states/south-carolina/charleston-marshes-inshore-estuary-fishing/': {
        'modified': '2026-12-28',
        'eyebrow': 'CHARLESTON LOWCOUNTRY MARSH TACKLE',
        'title': 'Inshore redfish and sea trout tackle for Charleston marshes',
        'intro': 'Lowcountry spartina grass, oyster rakes, and flood-tide mud flats call for medium-action inshore combos, abrasion-resistant leaders, and weedless soft plastics.',
        'items': [
            ('7 ft Medium-Fast Inshore Spinning Rod & Sealed 3000 Reel', '7ft medium fast inshore saltwater spinning rod 3000 reel', 'Balances accurate dock and grass-edge casts with backbone for slot and bull redfish.'),
            ('15–20 lb Braided Line & 20–30 lb Fluorocarbon Leader', '15 lb braided fishing line 25 lb fluorocarbon leader saltwater', 'Resists razor-sharp oyster shells lining Charleston creek bends.'),
            ('Popping Corks, 1/4 oz Jigheads, Paddle-Tail Swimbaits & Gold Spoons', 'saltwater popping corks quarter ounce jigheads gold weedless spoon', 'Covers stained creek channels and shallow flood-tide grass flats.'),
            ('Polarized Copper Mirror Sunglasses & Waterproof 20L Dry Bag', 'polarized copper mirror fishing sunglasses waterproof 20l dry bag', 'Spots cruising redfish backs in tannic water and shields gear from spray.'),
        ],
    },
    '/north-america/united-states/texas/lake-fork-lake-and-reservoir-bass/': {
        'modified': '2026-12-28',
        'eyebrow': 'LAKE FORK STANDING-TIMBER BASS TACKLE',
        'title': 'Trophy largemouth tackle for Lake Fork timber and grass',
        'intro': 'Lake Fork’s famous 16-to-24-inch slot limit produces heavy trophy bass around submerged stumps, standing timber, and creek channels—bring heavy fluorocarbon, strong hooks, and a rigid bump board.',
        'items': [
            ('7 ft 2 in Medium-Heavy to Heavy Baitcasting Rod & 7:1 Reel', '7ft 2in heavy baitcasting rod reel bass timber', 'Pulls trophy largemouth cleanly away from submerged stumps and boat docks.'),
            ('15–20 lb 100% Fluorocarbon Line & 3/8 to 3/4 oz Football / Swim Jigs', '17 lb fluorocarbon fishing line bass football jigs skirted', 'Resists timber abrasion while keeping bottom feel on deep creek ledges.'),
            ('Deep-Diving Crankbaits, Carolina Rig Weights & Big 10-Inch Ribbon-Tail Worms', 'deep diving bass crankbaits tungsten carolina rig weights 10 inch plastic worms', 'Covers spring spawning coves and summer offshore humps.'),
            ('Rigid 36-Inch Aluminum Bump Board Ruler & Rubber-Mesh Net', '36 inch aluminum fishing bump board ruler rubber mesh bass net', 'Verifies exact 16-to-24-inch slot lengths quickly for safe release.'),
        ],
    },
    '/north-america/united-states/texas/port-aransas-aransas-bay-inshore-estuary-fishing/': {
        'modified': '2026-12-28',
        'eyebrow': 'PORT ARANSAS & REDFISH BAY KAYAK TACKLE',
        'title': 'Coastal kayak and wade tackle for Port Aransas and Redfish Bay',
        'intro': 'Shallow seagrass flats, wind-swept bayous, and spoil islands around Port Aransas reward lightweight inshore tackle, wade boots, and compact USCG kayak safety gear.',
        'items': [
            ('7 ft Medium Inshore Spinning or Baitcasting Combo (Sealed Saltwater)', '7ft medium saltwater inshore spinning rod 3000 reel combo', 'Casts topwaters and soft plastics smoothly into steady Texas coastal breezes.'),
            ('15–20 lb Braided Line, 20 lb Fluorocarbon Leader & 1/8–1/4 oz Jigheads', '20 lb braided line 20 lb fluorocarbon leader saltwater jigheads', 'Stays snag-free over shallow turtle grass while resisting oyster scuffs.'),
            ('USCG High-Back Kayak PFD, Stake-Out Pole & Waterproof Tackle Crate', 'uscg kayak fishing pfd life jacket shallow water anchor stake out pole', 'Holds position quietly on grass edges and meets Texas Parks and Wildlife safety rules.'),
            ('Protective Saltwater Wade Boots & Polarized Green/Copper Sunglasses', 'saltwater stingray guard wading boots polarized fishing sunglasses', 'Guards feet while wading sandy-mud flats and sharpens sight-fishing contrast.'),
        ],
    },
    '/trips/keys-offshore/': {
        'modified': '2026-12-28',
        'eyebrow': 'FLORIDA KEYS OFFSHORE & REEF CHARTER GEAR',
        'title': 'Personal gear to pack for a Florida Keys offshore charter',
        'intro': 'Keys charter boats supply heavy trolling and reef tackle, so focus your bag on polarized offshore optics, sun protection, non-marking deck footwear, and dry storage.',
        'items': [
            ('Polarized Blue-Mirror Offshore Sunglasses & Retainer Strap', 'polarized blue mirror offshore fishing sunglasses retainer strap', 'Cuts harsh open-water glare when spotting weed lines, mahi, and diving birds.'),
            ('UPF 50+ Long-Sleeve Sun Hoodie, Buff & Non-Slip Deck Shoes', 'upf 50 offshore fishing sun hoodie non marking deck shoes', 'Protects against full-day tropical sun and keeps footing steady on wet fiberglass.'),
            ('Waterproof Roll-Top Boat Dry Bag (20L) & Floating Phone Case', 'waterproof roll top boat dry bag 20l floating phone pouch', 'Keeps licenses, spare shirts, and phones dry from Gulf Stream spray.'),
            ('Corrosion-Resistant Aluminum Pliers & Motion Sickness Wristbands', 'saltwater aluminum fishing pliers motion sickness relief bands', 'Handles quick rigging on reef drifts and keeps rolling offshore swells comfortable.'),
        ],
    },
    '/species/shortraker-rockfish/': {
        'modified': '2026-12-28',
        'eyebrow': 'DEEP-WATER PACIFIC ROCKFISH TACKLE',
        'title': 'Deep-drop bottomfish and descending gear for shortraker rockfish',
        'intro': 'Shortraker rockfish inhabit deep continental-slope ledges across the North Pacific—heavy braided mainline cuts current scope, and a weighted descending device is essential for releasing non-target rockfish safely.',
        'items': [
            ('6 ft 6 in Heavy Conventional Jigging / Bottomfish Rod & High-Capacity Reel', 'heavy conventional saltwater bottom fishing rod reel combo', 'Handles 16–32 oz deep-drop sinkers and heavy slope-dwelling rockfish cleanly.'),
            ('65–80 lb Thin-Diameter Braided Line & 60–80 lb Monofilament Topshot', '80 lb braided fishing line 60 lb monofilament leader saltwater', 'Minimizes current belly in deep water while resisting rough boulder ledges.'),
            ('Heavy Vertical Metal Jigs (12–24 oz) & Circle-Hook Deep-Drop Rigs', 'heavy vertical metal saltwater jigs inline circle hooks 8/0', 'Reaches deep slope structure fast and secures clean corner-of-mouth hooksets.'),
            ('Weighted Fish Descending Device (SeaQualizer / Shelton Style)', 'fish descending device barotrauma rockfish release tool', 'Recompresses released deep-water rockfish safely to depth per Alaska and West Coast rules.'),
        ],
    },
    '/species/silvergray-rockfish/': {
        'modified': '2026-12-28',
        'eyebrow': 'NORTH PACIFIC REEF & ROCKFISH TACKLE',
        'title': 'Jigging and barotrauma-release gear for silvergray rockfish',
        'intro': 'Silvergray rockfish suspend above rocky pinnacles and outer-shelf reefs from Alaska to California—medium-heavy jigging tackle, braided line, and a fish descending device anchor any bottomfishing trip.',
        'items': [
            ('6 ft 6 in to 7 ft Medium-Heavy Saltwater Jigging Rod & Star-Drag Reel', 'medium heavy saltwater jigging rod star drag conventional reel', 'Detects subtle suspended bites over outer-coast pinnacles and kelp reefs.'),
            ('40–50 lb Braided Mainline & 30–50 lb Fluorocarbon / Mono Leader', '50 lb braided fishing line 40 lb fluorocarbon leader saltwater', 'Transmits crisp jig contact at 150–400 feet while resisting sharp rock edges.'),
            ('6–12 oz Dart Jigs, Swimbaits on Heavy Jigheads & 6/0 Inline Circle Hooks', 'saltwater dart jigs 8 oz heavy jighead swimbaits 6/0 circle hooks', 'Matches herring and sand lance forage above rocky Pacific reefs.'),
            ('Weighted Fish Descending Device & Saltwater Dehooking Pliers', 'fish descending device barotrauma saltwater aluminum pliers', 'Meets West Coast and Alaska mandatory descending-device rules for released rockfish.'),
        ],
    },
    '/species/pacific-chub-mackerel/': {
        'modified': '2026-12-28',
        'eyebrow': 'COASTAL PIER & PELAGIC MACKEREL TACKLE',
        'title': 'Light saltwater tackle for Pacific chub mackerel',
        'intro': 'Fast-moving schools of Pacific chub mackerel patrol piers, jetties, kelp edges, and coastal harbors—light-to-medium spinning rods, sabiki rigs, and compact metal casting jigs produce rapid action.',
        'items': [
            ('7 ft to 8 ft Medium-Light Saltwater Spinning Rod & 3000 Reel', '7ft medium light saltwater spinning rod 3000 reel', 'Casts small spoons and sabiki rigs smoothly from piers, jetties, and party boats.'),
            ('10–15 lb Braided Mainline & 12–15 lb Fluorocarbon Leader', '15 lb braided fishing line 15 lb fluorocarbon leader', 'Boosts casting distance for compact jigs while handling energetic pelagic runs.'),
            ('Sabiki Bait Rigs (Size 6–8), 1/2–1.5 oz Metal Casting Jigs & Torpedo Sinkers', 'sabiki fishing rigs size 6 saltwater metal casting jigs 1 oz', 'Imitates anchovies and small krill in active surface mackerel schools.'),
            ('Stainless Fishing Pliers & Insulated Soft Catch Cooler Bag', 'stainless fishing pliers insulated fish cooler bag', 'Unhooks fast-moving treble or sabiki hooks safely and chills harvestable catch immediately.'),
        ],
    },
    '/species/korean-rockfish/': {
        'modified': '2026-12-28',
        'eyebrow': 'ROCKY REEF & KELP-BED TACKLE',
        'title': 'Light-to-medium reef tackle for Korean rockfish',
        'intro': 'Korean rockfish hug rocky breakwaters, reefs, and artificial structure across the Northwest Pacific—sensitive fast-action rods, abrasion-resistant leaders, and weedless soft-plastic jigheads keep you out of snags.',
        'items': [
            ('7 ft to 7 ft 6 in Medium-Fast Saltwater Spinning Rod & 2500–3000 Reel', '7ft 6in medium fast saltwater spinning rod 2500 reel', 'Feels light reef taps and lifts rockfish cleanly before they duck into crevices.'),
            ('12–20 lb Braided Line & 15–20 lb Fluorocarbon Shock Leader', '15 lb braided fishing line 20 lb fluorocarbon leader', 'Cuts through rocky kelp seams and resists barnacle scuffs along breakwaters.'),
            ('3/8 to 1 oz Ball/Bullet Jigheads, Curly-Tail Grubs & Texas-Rigged Craws', 'saltwater jigheads 1/2 oz curly tail grubs texas rig weights', 'Hops cleanly over boulders and drop-offs where rockfish ambush crustaceans.'),
            ('Studded Rock-Grip Boots, Headlamp & Corrosion-Resistant Pliers', 'studded fishing boots waterproof headlamp red light saltwater pliers', 'Keeps footing secure on slick rocky ledges during peak dawn and dusk bites.'),
        ],
    },
    '/species/skipjack-tuna/': {
        'modified': '2026-12-28',
        'eyebrow': 'OFFSHORE PELAGIC CASTING & TROLLING TACKLE',
        'title': 'Fast-retrieve offshore tackle for skipjack tuna',
        'intro': 'Skipjack tuna cruise warm offshore currents in fast-moving surface schools—high-speed spinning combos, heavy fluorocarbon leaders, and compact trolling feathers or casting jigs match small pelagic baitfish.',
        'items': [
            ('7 ft to 7 ft 6 in Medium-Heavy Offshore Spinning Rod & Sealed 5000–6000 Reel', '7ft medium heavy offshore saltwater spinning rod 6000 reel', 'Delivers long casts to surface boils with smooth drag for screaming tuna runs.'),
            ('30–50 lb Braided Mainline & 30–50 lb Fluorocarbon Leader', '40 lb braided fishing line 40 lb fluorocarbon leader saltwater', 'Casts compact jigs cleanly and withstands abrasive bills and rapid surges.'),
            ('1.5 to 3 oz Metal Casting Jigs, Epoxy Minnows & Offshore Trolling Feathers', '2 oz saltwater metal casting jigs offshore tuna trolling feathers', 'Matches small anchovies, flyingfish, and squid during blitzes and trolling spreads.'),
            ('Split-Ring Offshore Pliers, Polarized Blue-Mirror Glasses & Fish Kill Bag', 'heavy duty split ring fishing pliers offshore insulated fish kill bag', 'Spots diving birds at distance and packs pelagic catch on ice immediately.'),
        ],
    },
    '/species/southern-bluefin-tuna/': {
        'modified': '2026-12-28',
        'eyebrow': 'HEAVY OFFSHORE BLUEFIN TUNA TACKLE',
        'title': 'Heavy pelagic trolling and casting tackle for southern bluefin tuna',
        'intro': 'Southern bluefin tuna demand heavy-duty offshore reels, high-capacity hollow or solid braid, and stout terminal connections built for long, high-drag fights in cold southern swells.',
        'items': [
            ('Heavy Offshore Stand-Up Trolling Rod & 2-Speed Lever-Drag Reel (50W–80W)', 'heavy offshore stand up trolling rod 2 speed lever drag reel', 'Provides sustained high-drag stopping power and low-gear cranking leverage.'),
            ('80–130 lb Braided Backing & 80–150 lb Fluorocarbon Wind-On Leaders', '100 lb braided fishing line 100 lb fluorocarbon wind on leader', 'Pairs maximum spool capacity with stealthy abrasion resistance near the boat.'),
            ('Skirted Trolling Lures, Deep-Diving Bibbed Minnows & Heavy 9/0–11/0 Circle Hooks', 'offshore skirted tuna trolling lures heavy inline circle hooks 10/0', 'Covers both high-speed pelagic spreads and live-bait chunking sessions.'),
            ('Padded Fighting Gimbal Belt, Crimping Pliers & Heavy Insulated Kill Bag', 'offshore fighting gimbal belt heavy fishing crimping pliers tuna kill bag', 'Supports angler stamina on extended fights and chills large tuna rapidly.'),
        ],
    },
    '/species/thresher/': {
        'modified': '2026-12-28',
        'eyebrow': 'HEAVY OFFSHORE THRESHER SHARK TACKLE',
        'title': 'Heavy pelagic trolling and drift tackle for common thresher shark',
        'intro': 'Common thresher sharks stun baitfish with their whip-like upper tail lobe and make blistering offshore runs, calling for stout 50W lever-drag gear, long abrasion-resistant shock leaders, and non-offset inline circle hooks.',
        'items': [
            ('Heavy Offshore Stand-Up Rod & 50W 2-Speed Lever-Drag Reel', 'heavy offshore stand up shark rod 50w 2 speed lever drag reel', 'Delivers steady 20–30 lb strike drag and low-gear leverage on deep dives.'),
            ('80–100 lb Braided Mainline & 250–400 lb Monofilament/Wire Leader Kit', '100 lb braided fishing line 300 lb monofilament leader wire trace', 'Protects against tail-whip abrasion along the long upper caudal fin.'),
            ('Non-Offset Inline Circle Hooks (9/0–12/0) & Heavy Ball-Bearing Swivels', 'non offset inline circle hooks 10/0 12/0 heavy ball bearing fishing swivels', 'Promotes clean corner-of-jaw hooksets and reduces gut-hooking for safe release.'),
            ('Long-Handle Bolt Cutters, Heavy Dehooker & Offshore Fighting Harness', 'heavy duty saltwater fishing dehooker fighting harness belt', 'Supports safe boatside catch-and-release handling without boating large sharks.'),
        ],
    },
    '/species/tope-shark/': {
        'modified': '2026-12-28',
        'eyebrow': 'COASTAL TOPE SHARK TACKLE',
        'title': 'Uptide, drift, and heavy shore tackle for tope shark',
        'intro': 'Tope sharks cruise coastal sandbanks, tide rips, and reef edges chasing mackerel and squid; medium-heavy boat or surf rods paired with supple rub-leader traces and barbless circle hooks handle fast runs cleanly.',
        'items': [
            ('20–30 lb Class Boat Rod or Heavy Surf Rod & High-Capacity Multiplier Reel', '20 30 lb boat fishing rod saltwater conventional reel', 'Balances strong backbone for uptide currents with smooth drag startup.'),
            ('50–65 lb Braided Mainline & 100–150 lb Abrasion-Resistant Rubbing Leader', '50 lb braided fishing line 120 lb mono leader saltwater', 'Resists rough denticle skin contact during rolling fights near the hull.'),
            ('6/0–8/0 Non-Offset Inline Circle Hooks, Wire Trace & Running Ledger Booms', '7/0 inline circle hooks coated wire fishing leader ledger boom', 'Keeps whole mackerel or squid baits pinned naturally in strong tidal flow.'),
            ('Long-Nose Saltwater Dehooking Pliers & Heavy T-Bar Hook Remover', 'long nose saltwater fishing pliers t bar hook remover', 'Speeds boatside unhookings so tope return to the water strong.'),
        ],
    },
    '/species/saithe/': {
        'modified': '2026-12-28',
        'eyebrow': 'NORTH ATLANTIC SAITHE TACKLE',
        'title': 'Wreck, reef, and fjord jigging tackle for saithe (coalfish)',
        'intro': 'Saithe hunt aggressively in midwater over deep wrecks, rocky reefs, and Norwegian or Scottish tidal rips, making fast-retrieved metal speed jigs, shad soft plastics, and 20–30 lb braid setups the go-to toolkit.',
        'items': [
            ('Medium-Heavy Saltwater Spinning/Jigging Rod (7–8 ft) & 5000–6000 Sealed Reel', 'medium heavy saltwater jigging rod 5000 sealed spinning reel', 'Handles repeated high-speed retrieves and hard diving runs above wrecks.'),
            ('30–40 lb 8-Strand Braided Line & 30–50 lb Fluorocarbon Shock Leader', '30 lb 8 strand braided fishing line 40 lb fluorocarbon leader', 'Cuts strong tidal current with minimal bow for direct bite detection.'),
            ('100–250 g Metal Speed Jigs & Paddle-Tail Saltwater Shads (5–7 in)', 'saltwater vertical speed jigs 150g paddle tail swimbait jig heads', 'Imitates schooling herring and sandeels across midwater bait columns.'),
            ('Heavy-Duty Split-Ring Pliers, Assist Hooks & Waterproof Tackle Box', 'saltwater split ring fishing pliers jigging assist hooks waterproof tackle box', 'Simplifies swapping assist rigs and protects jigs from salt spray.'),
        ],
    },
    '/species/whiting/': {
        'modified': '2026-12-28',
        'eyebrow': 'COASTAL WHITING TACKLE',
        'title': 'Estuary, beach, and inshore boat tackle for whiting',
        'intro': 'Whiting patrol sandy seabeds and tide-swept inshore channels in winter and autumn schools; sensitive tip-action beach or boat rods with three-hook flapper rigs and small 1/0–2/0 Aberdeen hooks maximize hookups.',
        'items': [
            ('Sensitive Tip-Action Beachcaster or 12–20 lb Inshore Boat Rod', '12 ft surf fishing rod sensitive tip saltwater spinning reel', 'Registers rapid rattling bites cleanly even in autumn surf and swell.'),
            ('15–20 lb Monofilament or 20 lb Braid with 50 lb Tapered Shock Leader', '20 lb saltwater monofilament line tapered shock leader surf', 'Absorbs heavy casting loads while keeping bait presentation supple.'),
            ('Pre-Tied 3-Hook Flapper Rigs, Size 1/0–2/0 Aberdeen Hooks & Breakaway Weights', 'saltwater flapper fishing rigs size 1/0 aberdeen hooks grip leads', 'Presents mackerel strips, lugworm, or squid baits right along the sand.'),
            ('Bait Elastic Thread, Baiting Needle & Compact Filleting Knife', 'fishing bait elastic thread stainless baiting needle fillet knife', 'Keeps soft winter baits secure on long casts and trims clean fillets.'),
        ],
    },
    '/species/japanese-sea-bass/': {
        'modified': '2026-12-28',
        'eyebrow': 'INSHORE SUZUKI SEABASS TACKLE',
        'title': 'Estuary, jetty, and night-casting lure tackle for Japanese sea bass',
        'intro': 'Japanese sea bass (suzuki) ambush baitfish along tidal river mouths, harbor breakwaters, and lit bridge pilings; a crisp 8.5–9.6 ft medium spinning rod with thin PE braid and slender minnow plugs covers every tide stage.',
        'items': [
            ('8 ft 6 in–9 ft 6 in Medium Inshore Spinning Rod & 3000–4000 Spinning Reel', '9 ft medium inshore saltwater spinning rod 4000 spinning reel', 'Delivers long, accurate casts into estuary current seams and bridge shadows.'),
            ('15–20 lb (PE 1.0–1.5) 8-Strand Braid & 20–25 lb Fluorocarbon Leader', '15 lb 8 strand braided fishing line 20 lb fluorocarbon leader', 'Maximizes casting distance with light minnows while resisting pilings.'),
            ('Slender Floating/Sinking Minnow Plugs (90–125 mm) & Vibration Lipless Baits', 'saltwater jerkbait minnow lures 110mm lipless vibration fishing lure', 'Matches anchovy and mullet forage across surface and mid-depth currents.'),
            ('Compact Aluminum Fish Lip Gripper & Long-Reach Telescopic Landing Net', 'saltwater fish lip gripper telescopic landing net rubber mesh', 'Lands thrashing seabass safely from high harbor walls and rocky jetties.'),
        ],
    },
    '/species/parore/': {
        'modified': '2026-12-28',
        'eyebrow': 'ESTUARY PARORE & LUDERICK FLOAT TACKLE',
        'title': 'Light float-fishing and estuary weed-rig tackle for parore (luderick)',
        'intro': 'Parore and luderick feed delicately on green sea lettuce along harbour rock walls, weed beds, and tidal channels; a long flexible 10–12 ft float rod, balanced stem float, and fine fluorocarbon trace turn subtle downs into clean hookups.',
        'items': [
            ('10–12 ft Light Float / Iso Spinning Rod & Smooth 2500 Spinning or Centerpin Reel', '11 ft light float fishing rod 2500 spinning reel', 'Mends floating line cleanly over current edges and cushions light hooks.'),
            ('6–10 lb Floating Monofilament or Fine Braid & 6–8 lb Fluorocarbon Trace', '8 lb monofilament fishing line 6 lb fluorocarbon leader', 'Keeps the bait drifting naturally past wary fish in clear harbour water.'),
            ('Balanced Stem Bobber Floats, Split-Shot Weights & Size 8–10 Green/Black Hooks', 'slender stem fishing floats split shot sinkers size 8 bait hooks', 'Suspends fine weed baits at exact depth with minimal resistance on the take.'),
            ('Polarized Amber Sunglasses & Long-Handle Rubber-Mesh Landing Net', 'polarized amber fishing sunglasses long handle rubber landing net', 'Helps spot dark vertical bars grazing shallow kelp and lands fish cleanly.'),
        ],
    },
    '/species/american-eel/': {
        'modified': '2026-12-28',
        'eyebrow': 'NIGHT ESTUARY & RIVER EEL TACKLE',
        'title': 'Bottom-fishing ledger tackle and handling tools for American eel',
        'intro': 'American eels forage after dusk around tidal creeks, river rock piles, and muddy estuary bends; abrasion-proof monofilament leaders, simple running sinker rigs, and reliable night-fishing tools prevent tangles and speed releases.',
        'items': [
            ('7 ft Medium-Heavy Spinning Rod & 4000 Spinning Reel with Live-Liner Drag', '7 ft medium heavy spinning rod 4000 baitfeeder spinning reel', 'Lets cautious nocturnal eels run briefly before setting the hook cleanly.'),
            ('20–30 lb Monofilament Mainline & 30–40 lb Abrasion-Resistant Shock Leader', '25 lb monofilament fishing line 40 lb fluorocarbon leader', 'Resists twisting and sharp structure around sunken timber and riprap.'),
            ('Running Egg-Sinker Rigs, Size 1/0–2/0 Circle Hooks & Heavy Swivels', 'egg sinker fishing weights 1/0 inline circle hooks crane swivels', 'Reduces line twist and keeps circle hooks in the corner of the mouth.'),
            ('Red-Light Waterproof Headlamp, Textured Grip Towels & Long Dehooking Pliers', 'red light fishing headlamp microfiber fishing towel long dehooking pliers', 'Keeps hands secure on slick eels for fast, unharmed night releases.'),
        ],
    },
    '/species/samson-fish/': {
        'modified': '2026-12-28',
        'eyebrow': 'DEEP REEF SAMSON FISH JIGGING TACKLE',
        'title': 'Heavy vertical jigging and live-bait tackle for samson fish',
        'intro': 'Samson fish smash knife jigs and live baits over deep offshore reefs and wrecks across southern Australia; high-drag PE 5–8 jigging rods, heavy fluorocarbon leaders, and barotrauma release weights built for deep drops are essential.',
        'items': [
            ('PE 5–8 Overhead or Spinning Jigging Rod & High-Drag 10000–14000 Saltwater Reel', 'heavy saltwater vertical jigging rod 10000 spinning reel', 'Delivers the 25–35 lb drag needed to turn hard-diving reef pelagics.'),
            ('65–80 lb Multicolor Metered Braid & 80–130 lb Fluorocarbon Wind-On Leader', '80 lb multicolor braided fishing line 100 lb fluorocarbon leader', 'Tracks exact reef depth on the drop and absorbs abrasive bottom runs.'),
            ('200–400 g Saltwater Knife Jigs, Heavy Single Assist Hooks & 8/0 Live-Bait Hooks', 'saltwater vertical knife jigs 300g heavy assist hooks 8/0 live bait hooks', 'Reaches deep 40–100 m wreck marks rapidly in offshore drift currents.'),
            ('Padded Fighting Gimbal Belt & Deepwater Barotrauma Release Weight', 'saltwater fishing gimbal belt fish descending device release weight', 'Eases heavy reef lifts and safely recompresses released deepwater fish.'),
        ],
    },
    '/species/silver-seabream/': {
        'modified': '2026-12-28',
        'eyebrow': 'INSHORE SILVER SEABREAM TACKLE',
        'title': 'Soft-plastics, inchiku, and bait-ledger tackle for silver seabream (Australasian snapper)',
        'intro': 'Silver seabream (Pagrus auratus) feed over coastal reefs, mussel farms, and sandy channel drop-offs; a responsive 7 ft medium-light spinning combo paired with 15–20 lb braid, 1/4–1 oz jig heads, and recurve bait hooks covers both lures and bait.',
        'items': [
            ('7 ft Medium-Light Saltwater Spinning Rod & 3000–4000 Sealed Spinning Reel', '7 ft medium light saltwater spinning rod 3000 spinning reel', 'Casts light soft plastics cleanly and telegraphs subtle reef taps.'),
            ('15–20 lb 8-Strand Braided Line & 15–25 lb Fluorocarbon Leader', '15 lb braided fishing line 20 lb fluorocarbon leader saltwater', 'Combines thin current-cutting sensitivity with clean reef abrasion defense.'),
            ('5-Inch Scented Soft Plastic Jerkbaits, 1/2 oz Jig Heads & 4/0–5/0 Circle Hooks', 'saltwater soft plastic jerk shads 1/2 oz jig heads 4/0 circle hooks', 'Covers drifting soft-bait sessions and anchored pilchard/squid ledger rigs.'),
            ('Rubber-Mesh Boat Landing Net & Compact Insulated Catch Cooler Bag', 'rubber mesh boat fishing landing net insulated fish cooler bag', 'Protects scales on undersize releases and keeps legal keepers chilled.'),
        ],
    },
    '/species/white-spotted-char/': {
        'modified': '2026-12-28',
        'eyebrow': 'COLDWATER WHITE-SPOTTED CHAR TACKLE',
        'title': 'Mountain stream and coastal river tackle for white-spotted char (iwana / amemasu)',
        'intro': 'White-spotted char hold in cold North Pacific mountain headwaters and sea-run coastal rivers; crisp ultralight to medium-light trout rods, sinking minnows, inline spinners, and barbless single hooks match fast pocket water cleanly.',
        'items': [
            ('5 ft 6 in–7 ft Ultralight/Medium-Light Trout Spinning Rod & 2000–2500 Reel', 'ultralight trout stream spinning rod 2000 spinning reel', 'Pitches small plugs accurately into tight undercut banks and boulder pools.'),
            ('6–10 lb Braided Mainline & 6–8 lb Clear Fluorocarbon Trout Leader', '8 lb braided fishing line 6 lb fluorocarbon trout leader', 'Delivers crisp twitching control in fast current without spooking clear-water char.'),
            ('50–70 mm Heavy Sinking Trout Minnows, Inline Spinners & Barbless Single Hooks', 'heavy sinking trout minnow lures inline trout spinners barbless single hooks', 'Gets down into deep cold pockets quickly and minimizes release injury.'),
            ('Breathable Chest Waders, Rubber-Mesh Trout Net & Stream Thermometer', 'breathable chest waders rubber mesh trout net stream fishing thermometer', 'Keeps anglers warm in glacial flows and protects coldwater fish slime coats.'),
        ],
    },
    '/species/zebra-seabream/': {
        'modified': '2026-12-28',
        'eyebrow': 'ROCKY REEF ZEBRA SEABREAM TACKLE',
        'title': 'Rocky-shore float and bottom-ledger tackle for zebra seabream',
        'intro': 'Zebra seabream patrol whitewater rocky ledges, kelp beds, and Mediterranean or eastern Atlantic reef walls; medium-action shore rods, fluorocarbon traces, and strong short-shank size 2–1/0 bait hooks stand up to shell-crushing jaws.',
        'items': [
            ('9–11 ft Medium Rocky-Shore Spinning / Float Rod & 4000 Saltwater Reel', '10 ft medium saltwater shore spinning rod 4000 saltwater reel', 'Steers hard-fighting reef bream away from sharp rock ledges and surge.'),
            ('20 lb Braided Line & 15–20 lb High-Abrasion Fluorocarbon Leader', '20 lb braided fishing line 20 lb fluorocarbon leader saltwater', 'Hides terminal tackle in clear surf while resisting mussel-covered rocks.'),
            ('Strong Short-Shank Size 2–1/0 Octopus Hooks, Sliding Floats & Egg Sinkers', 'size 1 octopus saltwater fishing hooks sliding fishing floats egg sinkers', 'Holds mussel, prawn, or crab baits firmly without straightening on crushing bites.'),
            ('Non-Slip Rock-Wading Cleats & Compact Saltwater Pliers', 'fishing wading cleats rock grip stainless saltwater fishing pliers', 'Improves footing on wet coastal ledges and speeds hook removal.'),
        ],
    },
    '/species/pink-dentex/': {
        'modified': '2026-12-28',
        'eyebrow': 'DEEP REEF PINK DENTEX TACKLE',
        'title': 'Slow-pitch jigging and live-bait trolling tackle for pink dentex',
        'intro': 'Pink dentex hunt over deep rocky drop-offs and rubble reefs from 30 to 150 meters; responsive slow-pitch jigging rods, PE 2–3 metered braid, fluorocarbon leaders, and heavy single assist hooks handle their sudden bottom-hugging runs.',
        'items': [
            ('Slow-Pitch Jigging Rod (150–300 g Rating) & Compact Overhead Jigging Reel', 'slow pitch jigging rod saltwater overhead jigging reel', 'Works slow-fall jigs smoothly above deep reefs with high cranking torque.'),
            ('30–50 lb (PE 2.5–3.0) Multicolor Braid & 40–60 lb Fluorocarbon Leader', '40 lb multicolor braided fishing line 50 lb fluorocarbon leader', 'Cuts deep cross-currents cleanly and resists jagged reef contact on the strike.'),
            ('120–220 g Slow-Pitch Metal Jigs, Tai-Rubber Sliders & 4/0–6/0 Live-Bait Hooks', 'slow pitch metal fishing jigs 180g tai rubber jig saltwater hooks 5/0', 'Covers both deep vertical jigging and slow-trolled live squid presentations.'),
            ('Heavy-Duty Split-Ring Pliers & Waterproof Jig Roll Bag', 'saltwater split ring pliers fishing jig roll storage bag', 'Keeps sharp assist rigs organized and corrosion-free on offshore decks.'),
        ],
    },
    '/species/white-grouper/': {
        'modified': '2026-12-29',
        'eyebrow': 'DEEP REEF WHITE GROUPER TACKLE',
        'title': 'Heavy slow-pitch jigging and live-bait bottom tackle for white grouper',
        'intro': 'White grouper (Epinephelus aeneus) patrol rocky eastern Atlantic and Mediterranean ledges from 20 to 200 meters; stout jigging or live-bait trolling outfits paired with 50–65 lb braid and heavy fluorocarbon leaders pull fish away from reef caves on the first headshake.',
        'items': [
            ('Heavy Saltwater Jigging / Live-Bait Boat Rod & Lever-Drag Overhead Reel', 'heavy saltwater slow pitch jigging rod lever drag overhead reel', 'Delivers strong locked-up drag leverage to turn reef-bound grouper quickly.'),
            ('50–65 lb 8-Strand Multicolor Braid & 60–80 lb Fluorocarbon Leader', '65 lb multicolor braided fishing line 80 lb fluorocarbon leader', 'Tracks reef depth cleanly while standing up to jagged rock abrasion.'),
            ('150–250 g Slow-Pitch Metal Jigs, Heavy Assist Hooks & 7/0–9/0 Inline Circle Hooks', '200g slow pitch metal fishing jigs 8/0 inline circle hooks saltwater', 'Covers vertical jigging and live-squid or mackerel bottom presentations.'),
            ('Deepwater Fish Descending Device & Heavy-Duty Saltwater Pliers', 'fish descending device barotrauma release tool heavy saltwater pliers', 'Safely recompresses released reef fish and manages thick-gauge hooks.'),
        ],
    },
    '/species/whitespotted-smooth-hound/': {
        'modified': '2026-12-29',
        'eyebrow': 'COASTAL HOUNDSHARK TACKLE',
        'title': 'Heavy surf and inshore ledger tackle for whitespotted smooth-hound',
        'intro': 'Whitespotted smooth-hound (Mustelus palumbes) cruise sandy southern African bays and kelp-fringed beaches hunting crabs and octopus; a 10–13 ft surf or medium-heavy boat combo with 30–40 lb line and abrasion-resistant fluorocarbon traces fits their long steady runs.',
        'items': [
            ('10–12 ft Medium-Heavy Saltwater Surf Rod & 6000–8000 Sealed Spinning Reel', '11 ft saltwater surf fishing rod 6000 sealed spinning reel', 'Launches crab and squid baits past coastal breakers with steady drag control.'),
            ('30–40 lb Braided Mainline & 50–60 lb Abrasion-Resistant Monofilament/Fluorocarbon Leader', '40 lb braided fishing line 60 lb fluorocarbon leader saltwater', 'Resists rough houndshark skin and sandy shell beds without needing heavy wire.'),
            ('4/0–6/0 Non-Offset Inline Circle Hooks, Pulley Rigs & 4–6 oz Grapnel Sinkers', '5/0 inline circle hooks saltwater surf grapnel sinkers 5 oz', 'Anchors bait cleanly in surf surge and encourages corner-of-mouth hooksets.'),
            ('Long-Reach Saltwater Dehooker & Sand Spike Rod Holder', 'saltwater fishing dehooker aluminum surf fishing sand spike', 'Keeps reels out of wet sand and speeds safe catch-and-release unhooking.'),
        ],
    },
    '/species/yellowlip-emperor/': {
        'modified': '2026-12-29',
        'eyebrow': 'CORAL FLATS YELLOWLIP EMPEROR TACKLE',
        'title': 'Reef-edge casting and bottom-bouncing tackle for yellowlip emperor',
        'intro': 'Yellowlip emperor (Lethrinus xanthochilus) strike hard along shallow Indo-Pacific coral flats, channels, and outer reef drop-offs; a 7 ft 6 in medium-heavy spinning combo with 30–40 lb braid and tough fluorocarbon leader turns fish before they reach coral heads.',
        'items': [
            ('7 ft 6 in Medium-Heavy Saltwater Spinning Rod & 5000–6000 Sealed Reel', '7 ft 6 in medium heavy saltwater spinning rod 5000 spinning reel', 'Provides fast lifting power to steer emperors clear of sharp staghorn coral.'),
            ('30–40 lb 8-Strand Braided Line & 40–50 lb Fluorocarbon Shock Leader', '40 lb braided fishing line 50 lb fluorocarbon leader saltwater', 'Casts stickbaits and soft plastics far while defending against reef abrasion.'),
            ('100–140 mm Floating Stickbaits, 4–5 in Soft Plastics & 5/0–6/0 Octopus Hooks', 'saltwater topwater stickbait lure 5/0 octopus saltwater fishing hooks', 'Covers sight-casting shallow lagoon channels and drifting coral reef ledges.'),
            ('Polarized Reef-Glare Sunglasses & Corrosion-Resistant Split-Ring Pliers', 'polarized saltwater fishing sunglasses stainless split ring pliers', 'Spots cruising emperors over sand patches and tunes heavy terminal tackle.'),
        ],
    },
    '/species/pacific-halibut/': {
        'modified': '2026-12-29',
        'eyebrow': 'PACIFIC HALIBUT BOTTOM TACKLE',
        'title': 'Heavy boat bottom-fishing tackle for Alaska and Pacific Northwest halibut',
        'intro': 'Pacific halibut (Hippoglossus stenolepis) hug deep North Pacific gravel banks and trenches in heavy tidal currents; a 5 ft 6 in–6 ft 6 in heavy boat rod, 2-speed lever-drag reel, 80 lb braid, and 16/0 non-offset circle hooks handle 16–32 oz lead cleanly.',
        'items': [
            ('Heavy Halibut Boat Rod (50–100 lb Class) & 2-Speed Lever-Drag Conventional Reel', 'heavy halibut boat fishing rod 2 speed lever drag conventional reel', 'High cranking torque lifts heavy lead and broad flatfish from 200+ ft depths.'),
            ('80 lb 8-Strand Braided Mainline & 150–200 lb Heavy Monofilament Leader', '80 lb braided fishing line 200 lb monofilament leader saltwater', 'Cuts strong Alaska tidal currents with minimal scope and resists rocky abrasion.'),
            ('16/0 Non-Offset Inline Circle Hooks, Heavy Spreader Bars & 16–32 oz Lead Jigs', '16/0 circle hooks halibut spreader bar heavy lead halibut jigs', 'Keeps herring or octopus baits pinned near the seabed with clean jaw hooksets.'),
            ('Heavy-Duty Halibut Harpoon/Release Hook, Gimbal Belt & Fillet Knife', 'saltwater fishing gimbal belt heavy duty fish fillet knife 9 inch', 'Supports controlled boatside landing, safe release of slot fish, and clean filleting.'),
        ],
    },
    '/species/northern-red-snapper/': {
        'modified': '2026-12-29',
        'eyebrow': 'GULF & ATLANTIC RED SNAPPER TACKLE',
        'title': 'Reef bottom-fishing and barotrauma-release tackle for northern red snapper',
        'intro': 'Northern red snapper (Lutjanus campechanus) stack around offshore wrecks, oil rigs, and natural Gulf reefs; a stout 6 ft 6 in–7 ft conventional or spinning boat outfit with 50–65 lb braid, 60 lb fluorocarbon, and non-offset circle hooks (required in federal Gulf/South Atlantic waters) covers both structure and open-water drops.',
        'items': [
            ('Medium-Heavy Offshore Bottom Rod & Compact Star/Lever-Drag Conventional Reel', 'offshore bottom fishing rod saltwater conventional star drag reel', 'Quickly stops structure-bound red snapper before they dive into rig legs.'),
            ('50–65 lb Braided Line & 50–80 lb Clear Fluorocarbon Leader', '65 lb braided fishing line 60 lb fluorocarbon leader saltwater', 'Delivers instant bite detection at 80–200 ft while hiding line in clear offshore water.'),
            ('6/0–8/0 Non-Offset Inline Circle Hooks, 4–8 oz Egg Sinkers & Vertical Jigs', '7/0 non offset inline circle hooks 6 oz egg sinkers saltwater', 'Meets federal reef-fish circle-hook gear rules for dead-bait and live-bait drops.'),
            ('Weighted Fish Descending Device & Venting Tool (Federal Reef-Fish Requirement)', 'fish descending device barotrauma release tool saltwater fishing', 'Required aboard federal Gulf and South Atlantic reef boats to safely release snapper.'),
        ],
    },
    '/species/summer-flounder/': {
        'modified': '2026-12-29',
        'eyebrow': 'SUMMER FLOUNDER (FLUKE) TACKLE',
        'title': 'Bucktail jigging and drift-rig tackle for summer flounder (fluke)',
        'intro': 'Summer flounder (Paralichthys dentatus) ambush bait along Atlantic back-bay channels, inlets, and nearshore wrecks; a light, crisp 6 ft 6 in–7 ft slow-pitch or fluke jigging rod with 15–20 lb braid and 1–4 oz bucktails keeps your rig bouncing right along the sand.',
        'items': [
            ('6 ft 6 in–7 ft Medium-Light Conventional/Spinning Fluke Rod & Low-Profile Saltwater Reel', 'medium light saltwater jigging rod low profile saltwater baitcasting reel', 'Allows one-handed line thumbing to stay vertical on changing drift depths.'),
            ('15–20 lb Thin 8-Strand Braided Line & 20–30 lb Fluorocarbon Leader', '15 lb braided fishing line 30 lb fluorocarbon leader saltwater', 'Minimizes current drag so lighter bucktails hold bottom cleanly.'),
            ('1–4 oz Spro-Style Bucktail Jigs, Scented Gulp-Style Grubs & 4/0–5/0 Baitholder Hooks', 'saltwater bucktail jigs 2 oz scented soft plastic swimming mullet', 'Classic high-low teaser and bucktail setup for drifting bays and ocean reefs.'),
            ('Rubber-Mesh Boat Landing Net & Rigid Fish Measuring Board', 'rubber mesh boat fishing net 24 inch fish measuring bump board', 'Prevents mouth-hook pullouts at the gunwale and verifies strict slot/minimum lengths.'),
        ],
    },
    '/species/blacktip-shark/': {
        'modified': '2026-12-29',
        'eyebrow': 'COASTAL BLACKTIP SHARK TACKLE',
        'title': 'Beach, pier, and nearshore boat tackle for coastal blacktip shark',
        'intro': 'Blacktip sharks (Carcharhinus limbatus) make blistering spinning runs along warm sandy beaches and nearshore bait pods; heavy 40–65 lb spinning or conventional gear with coated wire bite leaders and non-offset inline circle hooks (required in Florida state shore-based shark fisheries) keep gear intact and support safe release.',
        'items': [
            ('Heavy Saltwater Boat / 10–12 ft Surf Rod & 8000–10000 High-Capacity Sealed Reel', 'heavy saltwater spinning rod 8000 sealed spinning reel', 'Holds 300+ yards of 50–65 lb braid for fast, acrobatic coastal shark runs.'),
            ('50–65 lb Braided Mainline, 150 lb Mono Rub Leader & Single-Strand Wire Leader', '65 lb braided fishing line 150 lb mono leader stainless steel shark wire', 'Absorbs rough skin abrasion and prevents razor-sharp tooth bite-offs.'),
            ('7/0–10/0 Non-Offset Inline Circle Hooks & Heavy Swivels', '8/0 non offset inline circle hooks heavy saltwater fishing swivels', 'Matches state circle-hook shark rules for clean jaw hooksets and fast release.'),
            ('Long-Handle Bolt Cutters & Heavy Saltwater Dehooker (Required in FL Shore Shark Fishery)', 'saltwater fishing bolt cutters long handle shark dehooker', 'Allows quick hook removal or cutting at the water edge without dragging sharks up dry sand.'),
        ],
    },
    '/species/yellowtail-amberjack/': {
        'modified': '2026-12-29',
        'eyebrow': 'YELLOWTAIL AMBERJACK TACKLE',
        'title': 'Surface-iron, live-bait, and heavy jigging tackle for yellowtail amberjack',
        'intro': 'Yellowtail amberjack (Seriola lalandi) patrol offshore kelp paddies, reefs, and rocky islands across California, Baja, New Zealand, and Australia; fast-action 7–8 ft casting or jigging setups with 40–65 lb braid and fluorocarbon leaders keep these reef-runners out of the kelp.',
        'items': [
            ('7 ft 6 in–8 ft Heavy Saltwater Casting / Jigging Rod & High-Speed Conventional/Spinning Reel', '8 ft heavy saltwater casting rod high speed saltwater conventional reel', 'Launches surface irons cleanly and cranks heavy yo-yo jigs at speed.'),
            ('50–65 lb 8-Strand Braided Line & 40–60 lb Clear Fluorocarbon Leader', '50 lb braided fishing line 50 lb fluorocarbon leader saltwater', 'Cuts through kelp fronds while staying subtle enough for picky live-bait bites.'),
            ('Surface-Iron Swim Jigs, 120–200 g Yo-Yo Metal Jigs & 2/0–4/0 Live-Bait Flyliner Hooks', 'saltwater surface iron jig heavy yo yo fishing jig 3/0 live bait hooks', 'Covers boiling surface schools, deep structure yo-yo drops, and flylined sardines.'),
            ('Heavy-Duty Saltwater Pliers & Compact Line Cutter', 'stainless saltwater fishing pliers braided line cutter', 'Speeds re-tying after kelp battles and manages tough treble or assist hooks.'),
        ],
    },
    '/species/black-rockfish/': {
        'modified': '2026-12-29',
        'eyebrow': 'PACIFIC BLACK ROCKFISH TACKLE',
        'title': 'Light reef-jigging and swimbait tackle for Pacific black rockfish',
        'intro': 'Black rockfish (Sebastes melanops) suspend in schools over rocky Pacific Northwest kelp beds and nearshore reefs; a responsive 7 ft medium-heavy inshore rod with 20–30 lb braid, 1–4 oz swimbaits or shrimp flies, and a descending device makes quick work of mid-water bites.',
        'items': [
            ('7 ft Medium-Heavy Inshore Casting/Spinning Rod & 3000–4000 Saltwater Reel', '7 ft medium heavy inshore saltwater rod 4000 saltwater spinning reel', 'Light enough for all-day vertical jigging with backbone to clear bull kelp.'),
            ('20–30 lb Braided Mainline & 20–30 lb Fluorocarbon Leader', '30 lb braided fishing line 25 lb fluorocarbon leader saltwater', 'Telegraphs light mid-water strikes and resists sharp nearshore rock ledges.'),
            ('2–4 oz Curly-Tail Swimbaits, Flutter Jigs & Shrimp-Fly Rockfish Rigs', 'saltwater swimbait jig heads 3 oz flutter metal jigs rockfish shrimp flies', 'Covers suspended baitfish schools from 30 to 120 feet along coastal reefs.'),
            ('Weighted Fish Descending Device (Mandatory on West Coast Groundfish Boats)', 'fish descending device barotrauma release tool rockfish', 'Recompresses non-target yelloweye or quillback rockfish safely back to capture depth.'),
        ],
    },
    '/species/bluefin-tuna/': {
        'modified': '2026-12-29',
        'eyebrow': 'OFFSHORE BLUEFIN TUNA TACKLE',
        'title': 'Heavy offshore popping, jigging, and rail-rod tackle for bluefin tuna',
        'intro': 'Atlantic and Pacific bluefin tuna demand heavy-duty drag systems, fluorocarbon Stealth leaders, and reinforced terminal connections; match your 80–130 lb braid setup and HMS-compliant hooks to whether you are casting topwater stickbaits to foaming schools or dropping knife jigs at night.',
        'items': [
            ('Heavy Tuna Popping / Rail Rod (80–130 lb Class) & 2-Speed Lever-Drag or 14000–20000 Reel', 'heavy tuna rail fishing rod 2 speed lever drag offshore reel', 'Sustains 25–40 lb drag pressure through deep vertical pinwheel fights.'),
            ('80–130 lb Hollow-Core/Solid Braid & 80–150 lb Clear Fluorocarbon Leader', '100 lb braided fishing line 100 lb fluorocarbon leader offshore', 'Low-visibility leader coaxes line-shy tuna while absorbing jaw abrasion.'),
            ('250–400 g Flat-Fall / Knife Jigs, Heavy Poppers & Welded-Ring Inline Circle Hooks', '300g saltwater knife jigs tuna topwater popper welded ring circle hooks', 'Covers daytime surface foamers, flylined live bait, and deep night drops.'),
            ('Offshore Fighting Belt / Harness & Heavy-Duty Crimping Pliers', 'offshore fishing fighting harness belt heavy duty fishing crimping pliers', 'Protects your back on long runs and builds reliable heavy fluorocarbon connections.'),
        ],
    },
    '/species/trout/': {
        'modified': '2026-12-29',
        'eyebrow': 'ALL-WATER TROUT TACKLE',
        'title': 'Stream, river, and coldwater lake tackle for rainbow, brown, brook, and lake trout',
        'intro': 'Whether you are wading clear freestone streams for brook and brown trout or casting lakes for stocked rainbows, a sensitive 5–7 ft ultralight/light spinning outfit or 5-weight fly rod paired with 4–6 lb fluorocarbon and a rubber-mesh net covers nearly every freshwater trout water.',
        'items': [
            ('6 ft 6 in Light-Action Trout Spinning Rod & 1000–2000 Spinning Reel (or 9 ft 5-wt Fly Combo)', '6 ft 6 in light trout spinning rod 2000 spinning reel', 'Casts 1/16–1/4 oz spinners, spoons, and small minnows accurately in currents.'),
            ('4–6 lb Clear Fluorocarbon / Monofilament Line & 4X–5X Tippet Spools', '4 lb fluorocarbon fishing line trout 5x fly fishing tippet', 'Stays nearly invisible in gin-clear tailwaters and mountain streams.'),
            ('Inline Spinners (Size 1–2), Sinking Minnow Plugs & Assorted Dry/Nymph Trout Flies', 'trout inline spinners sinking minnow lures assorted trout flies box', 'Matches active insect hatches and baitfish profiles across all four seasons.'),
            ('Rubber-Mesh Trout Landing Net, Barbless Forceps & Polarized Stream Sunglasses', 'rubber mesh trout landing net fishing forceps polarized sunglasses', 'Protects delicate trout slime coats during wet-hand catch-and-release.'),
        ],
    },
    '/species/sea-trout/': {
        'modified': '2026-12-29',
        'eyebrow': 'SEA TROUT & SPOTTED SEATROUT TACKLE',
        'title': 'Coastal estuary and surf tackle for European sea trout and spotted seatrout',
        'intro': 'European sea trout (anadromous Salmo trutta) and North American spotted seatrout (Cynoscion nebulosus) both patrol shallow tidal grass flats, estuaries, and coastal surf seams; a crisp 7–9 ft medium-light spinning combo with 10–15 lb braid and slender twitchbaits or soft paddletails covers both coastal fisheries.',
        'items': [
            ('7 ft 6 in–9 ft Medium-Light Inshore Spinning Rod & 2500–3000 Sealed Spinning Reel', 'medium light inshore saltwater spinning rod 3000 sealed spinning reel', 'Delivers long casts across shallow flats and cushions soft-mouthed headshakes.'),
            ('10–15 lb 8-Strand Braided Line & 12–20 lb Clear Fluorocarbon Leader', '15 lb braided fishing line 15 lb fluorocarbon leader saltwater', 'Cuts coastal crosswinds while staying subtle in clear tidal shallows.'),
            ('Slender Coastal Spoons, 3–4 in Soft Paddletails & Topwater Walk-the-Dog Plugs', 'inshore saltwater paddletail swimbaits coastal casting spoons topwater plug', 'Imitates sand eels, glass minnows, and shrimp along grass beds and surf troughs.'),
            ('Rubber-Mesh Wading Landing Net & Breathable Coastal Wading Belt', 'rubber mesh wading fishing net saltwater fishing pliers', 'Protects scales on released fish and keeps unhooking tools close while wading.'),
        ],
    },
}

# Unambiguous fishing gear / tackle / safety / fly-tying terms matched against page prose & tables.
# Format: (match_term, display_name, search_query, short_why)
TERMS = [
    ('spinning reel', 'Spinning Reel', 'spinning fishing reel corrosion resistant', 'Smooth drag and reliable line lay for versatile casting.'),
    ('spinning rod', 'Spinning Rod', 'medium fast spinning fishing rod', 'Balanced sensitivity and backbone for lures and live bait.'),
    ('spinning outfit', 'Spinning Rod & Reel Combo', 'spinning rod and reel fishing combo', 'Matched rod and reel setup ready for freshwater or inshore casts.'),
    ('fly rod', 'Fly Rod', '4 piece graphite fly fishing rod', 'Matched rod weight and action for accurate fly presentation.'),
    ('fly reel', 'Fly Reel', 'large arbor fly fishing reel disc drag', 'Smooth drag and fast line retrieval for running fish.'),
    ('fly outfit', 'Fly Rod & Reel Combo', 'fly fishing rod and reel starter combo', 'Balanced rod, reel, and weight-forward line setup.'),
    ('fly line', 'Weight-Forward Fly Line', 'weight forward floating fly fishing line', 'Loads the rod cleanly for controlled casts and mends.'),
    ('baitcasting reel', 'Baitcasting Reel', 'low profile baitcasting fishing reel', 'Precise thumb control for heavier lures and heavy cover.'),
    ('baitcasting rod', 'Baitcasting Rod', 'medium heavy baitcasting fishing rod', 'Strong hook-setting power for jigs, spinnerbaits, and plugs.'),
    ('trolling rod', 'Trolling Rod', 'conventional trolling fishing rod', 'Built to absorb sustained pull from planers, spoons, and diving plugs.'),
    ('surf rod', 'Surf Fishing Rod', '9ft 10ft saltwater surf fishing rod', 'Extra length to launch rigs cleanly past breaking surf.'),
    ('ice rod', 'Ice Fishing Rod & Reel Combo', 'ice fishing rod and reel combo', 'Compact sensitivity for detecting light bites under the ice.'),
    ('fluorocarbon leader', 'Fluorocarbon Fishing Leader', 'fluorocarbon fishing leader line spool', 'Low-visibility, abrasion-resistant leader near rocks and clear water.'),
    ('fluorocarbon', 'Fluorocarbon Fishing Line', '100 percent fluorocarbon fishing line spool', 'Sinks faster than mono and resists abrasion around structure.'),
    ('wire leader', 'Steel Wire Fishing Leader', 'stainless steel wire fishing leaders swivels', 'Protects against cut-offs from toothy predators like pike, barracuda, or sharks.'),
    ('steel leader', 'Steel Wire Fishing Leader', 'stainless steel wire fishing leaders swivels', 'Prevents bite-offs when targeting sharp-toothed fish.'),
    ('braided line', 'Braided Fishing Line', 'braided fishing line 300 yard spool', 'Low stretch for crisp hooksets, long casts, and high knot strength.'),
    ('monofilament line', 'Monofilament Fishing Line', 'monofilament fishing line spool', 'Forgiving stretch for treble-hook lures, topwaters, and backing.'),
    ('monofilament', 'Monofilament Fishing Line', 'monofilament fishing line spool', 'Dependable, forgiving line for topwaters, live bait, and reel backing.'),
    ('tippet', 'Fly Fishing Tippet Spools', 'fluorocarbon fly fishing tippet spools', 'Fine terminal section connecting your tapered leader to the fly.'),
    ('circle hook', 'Inline Circle Hooks', 'inline non offset circle fishing hooks', 'Promotes clean corner-of-mouth hooksets and meets live-bait regulations.'),
    ('barbless hook', 'Barbless Fishing Hooks', 'barbless fishing hooks assortment', 'Required in many selective-gear waters and speeds up safe catch-and-release.'),
    ('treble hook', 'Replacement Treble Hooks', 'inline replacement treble fishing hooks', 'Sharp replacements for hardbaits, spoons, and topwater plugs.'),
    ('ewg hook', 'Wide-Gap EWG Worm Hooks', 'ewg extra wide gap fishing hooks', 'Rigs soft plastics weedless through grass, timber, and rock.'),
    ('nymph hook', 'Nymph Fly Tying Hooks', 'standard nymph fly tying hooks assortment', 'Proportioned for subsurface trout nymphs and emergers.'),
    ('dry fly hook', 'Dry Fly Tying Hooks', 'light wire dry fly tying hooks', 'Fine-wire hooks that help surface flies float high.'),
    ('streamer hook', 'Streamer Fly Tying Hooks', '3xl streamer fly tying hooks', 'Long-shank hooks for Woolly Buggers and baitfish patterns.'),
    ('jig head', 'Fishing Jig Heads', 'round head fishing jig heads assortment', 'Pairs cleanly with soft-plastic grubs, paddletails, and live minnows.'),
    ('jighead', 'Fishing Jig Heads', 'round head fishing jig heads assortment', 'Versatile weighted hooks for counting down soft plastics to any depth.'),
    ('bucktail jig', 'Bucktail Fishing Jigs', 'saltwater bucktail fishing jigs', 'Proven all-water jig for striped bass, fluke, snook, and walleye.'),
    ('spinnerbait', 'Tandem Fishing Spinnerbaits', '3/8 oz tandem blade fishing spinnerbait', 'Deflects cleanly through brush and grass while flashing in stained water.'),
    ('crankbait', 'Diving Fishing Crankbaits', 'medium diving crankbait fishing lure', 'Covers water quickly and triggers reaction strikes off rock and timber.'),
    ('jerkbait', 'Suspending Fishing Jerkbaits', 'suspending jerkbait minnow fishing lure', 'Hovers in the strike zone on pauses for cold or clear-water predators.'),
    ('swimbait', 'Paddle-Tail Swimbaits', 'paddle tail soft plastic swimbaits jigheads', 'Lifelike swimming action across freshwater lakes and coastal flats.'),
    ('inline spinner', 'Inline Fishing Spinners', 'inline spinner fishing lures trout bass', 'Simple cast-and-retrieve blade flash for rivers, creeks, and lakes.'),
    ('topwater popper', 'Topwater Popper Lure', 'cupped topwater popper fishing lure', 'Draws explosive surface strikes around shallow cover at dawn and dusk.'),
    ('topwater', 'Topwater Fishing Lures', 'topwater popper walk the dog fishing lure', 'Creates surface commotion for low-light shallow predators.'),
    ('soft plastic', 'Soft Plastic Baits & Grubs', 'soft plastic grubs worms fishing lure kit', 'Adaptable presentations for jigging, Texas rigs, and drop shots.'),
    ('casting spoon', 'Metal Casting Spoons', 'metal casting spoon fishing lures', 'Long-casting flash for trout, salmon, pike, and schooling coastal fish.'),
    ('trolling spoon', 'Trolling Fishing Spoons', 'trolling fishing spoons salmon walleye', 'Produces steady wobble at trolling speeds across open water.'),
    ('popping cork', 'Inshore Popping Corks', 'saltwater popping cork fishing float', 'Calls redfish and seatrout in shallow coastal bays with a loud pop.'),
    ('slip float', 'Slip Float Bobber Rig Kit', 'fishing slip float bobber stops kit', 'Suspends bait accurately at deeper depths while still casting smoothly.'),
    ('bobber', 'Fishing Bobbers & Floats', 'fishing bobbers floats assortment', 'Simple, visible strike indicator for panfish, trout, and bank fishing.'),
    ('egg sinker', 'Egg Sinker Weights Kit', 'egg sinker fishing weights assortment', 'Slides freely on Carolina and bottom rigs so fish feel less resistance.'),
    ('bullet weight', 'Bullet Weights for Soft Plastics', 'tungsten bullet weights fishing texas rig', 'Conical profile slips smoothly through grass and submerged wood.'),
    ('split shot', 'Removable Split Shot Sinkers', 'removable split shot fishing weights tin', 'Quickly adjusts bait or nymph depth in shifting river currents.'),
    ('barrel swivel', 'Barrel Swivels & Snaps', 'fishing barrel swivels duolock snaps kit', 'Reduces line twist from spoons and inline spinners.'),
    ('landing net', 'Rubber-Mesh Landing Net', 'rubber mesh fishing landing net', 'Protects fish slime coats and avoids treble-hook tangles.'),
    ('long-nose pliers', 'Long-Nose Fishing Pliers', 'long nose aluminum fishing pliers braid cutter', 'Reaches deep hooks safely and trims braided or fluorocarbon line.'),
    ('fishing pliers', 'Long-Nose Fishing Pliers', 'long nose aluminum fishing pliers braid cutter', 'Corrosion-resistant hook removal and line-cutting tool.'),
    ('descending device', 'Fish Descending Device', 'fish descending device barotrauma release', 'Safely returns deep-water reef fish to depth to reverse barotrauma.'),
    ('dehooker', 'Saltwater Fish Dehooker', 'stainless steel fish dehooker release tool', 'Releases toothy or deeply hooked fish quickly without handling them.'),
    ('line nipper', 'Stainless Fishing Line Nippers', 'stainless fishing line nippers braid cutter', 'Trims knot tag ends cleanly to a neat finish.'),
    ('knot-tying tool', 'Fishing Knot-Tying Tool', 'fishing knot tying tool nail knot', 'Makes quick, consistent wraps in cold or wet conditions.'),
    ('polarized sunglasses', 'Polarized Fishing Sunglasses', 'polarized fishing sunglasses uv protection', 'Cuts surface glare so you can spot structure, reefs, and cruising fish.'),
    ('wading boot', 'Traction Wading Boots', 'fishing wading boots non slip sole', 'Supports ankles and grips slick river cobble or coastal flats.'),
    ('waders', 'Breathable Chest Waders', 'breathable stockingfoot chest waders fishing', 'Keeps you dry and mobile in cold rivers, lakes, and surf.'),
    ('smartwool', 'Smartwool Classic Thermal 250 Merino Base Layer', 'Smartwool Classic Thermal Merino 250 Base Layer Crew', '100% merino wool interlock knit that retains warmth under waders and jackets.'),
    ('darn tough', 'Darn Tough Merino Wool Wading & Boot Socks', 'Darn Tough Hiker 1466 merino wool cushion socks', 'Cushioned Vermont-knit merino wool socks built for all-day comfort in wading and winter boots.'),
    ('icebreaker', 'Icebreaker 200 Oasis Merino Wool Base Layer', 'Icebreaker 200 Oasis merino wool base layer crewe', 'Lightweight 100% merino wool crew that regulates body heat across cool river mornings.'),
    ('minus33', 'Minus33 100% Merino Wool Base Layer', 'Minus33 100% merino wool base layer crew', 'Dependable 100% merino wool layers in lightweight, midweight, and expedition weights.'),
    ('meriwool', 'MERIWOOL 250g 100% Merino Wool Base Layer', 'MERIWOOL 250 merino wool base layer long sleeve', 'Value-priced 18.5-micron merino wool thermal top for cold-water and ice fishing.'),
    ('merino wool', 'Smartwool & Merino.tech 100% Merino Wool Base Layers', 'Smartwool Merino.tech 100% merino wool base layer', 'Insulates even when damp and resists odor over multi-day fishing trips.'),
    ('merino', 'Smartwool & Icebreaker Merino Wool Fishing Layers', 'Smartwool merino wool base layer fishing', 'Breathable, non-itchy merino wool layers for waders, boats, and cold mornings.'),
    ('base layer', 'Smartwool, Minus33 & Woolx Merino Base Layers', 'Smartwool Minus33 merino wool base layer', 'Moisture-wicking merino wool thermal layers that outperform cotton under rain shells and waders.'),
    ('wool sock', 'Darn Tough & Smartwool Merino Wool Wading Socks', 'Darn Tough Smartwool merino wool wading socks', 'Cushioned merino wool socks keep feet warm inside stockingfoot waders and winter boots.'),
    ('wading sock', 'Darn Tough & Smartwool Over-the-Calf Merino Socks', 'Smartwool Darn Tough over the calf merino wool socks', 'Full-cushion merino wool socks designed to prevent cold feet inside wading boots.'),
    ('wader repair', 'Wader Repair Adhesive Kit', 'gear aid aquaseal fd wader repair kit', 'Seals pinhole leaks and seam abrasions quickly in the field.'),
    ('dry bag', 'Waterproof Roll-Top Dry Bag', 'waterproof roll top dry bag boating fishing', 'Protects phones, licenses, and dry layers from rain and boat spray.'),
    ('rain jacket', 'Waterproof Fishing Rain Jacket', 'waterproof breathable fishing rain jacket', 'Blocks wind-driven rain and spray while staying breathable.'),
    ('sun hoodie', 'UPF 50+ Fishing Sun Hoodie', 'upf 50 fishing sun hoodie lightweight', 'All-day sun protection on exposed boats, flats, and shorelines.'),
    ('life jacket', 'USCG-Approved Fishing PFD / Life Jacket', 'uscg approved kayak fishing life jacket pfd', 'Comfortable high-back flotation with pockets built for paddling and boating.'),
    ('pfd', 'USCG-Approved Fishing PFD / Life Jacket', 'uscg approved kayak fishing life jacket pfd', 'Required wearable flotation designed for full casting mobility.'),
    ('navigation light', 'Kayak & Small-Boat Navigation Light', 'led kayak navigation light waterproof 360', 'Meets USCG low-visibility lighting rules for dawn, dusk, and night launches.'),
    ('whistle', 'Pealess Marine Safety Whistle', 'pealess marine safety whistle lanyard uscg', 'Reliable USCG-compliant sound-producing device for kayaks and small craft.'),
    ('kayak', 'Kayak Fishing Crate & Rod Holder', 'kayak fishing tackle crate rod holders', 'Organizes rods, trays, and safety essentials neatly behind the seat.'),
    ('ice auger', 'Ice Fishing Auger', 'hand ice fishing auger 6 inch blades', 'Cuts clean holes through lake ice to fish and check ice thickness.'),
    ('ice cleat', 'Traction Ice Cleats for Boots', 'ice cleats traction crampons winter boots', 'Prevents slips on bare lake ice while moving gear.'),
    ('ice skimmer', 'Ice Fishing Scoop / Skimmer', 'ice fishing skimmer scoop metal', 'Clears slush and ice chips from drilled holes quickly.'),
    ('tip-up', 'Insulated Ice Fishing Tip-Ups', 'insulated thermal ice fishing tip up', 'Monitors deadbait or live-bait lines across spread-out depths.'),
    ('headlamp', 'Waterproof Fishing Headlamp', 'waterproof led headlamp red light fishing', 'Keeps hands free for pre-dawn rigging and night unhooking.'),
    ('hand warmer', 'Rechargeable Hand Warmers', 'rechargeable hand warmers cold weather fishing', 'Keeps fingers nimble for tying knots in freezing weather.'),
    ('tackle box', 'Waterproof Fishing Tackle Box', 'waterproof fishing tackle tray organizer box', 'Protects hooks and lures from rust and keeps sizes separated.'),
    ('tackle bag', 'Waterproof Fishing Tackle Bag', 'waterproof fishing tackle backpack bag', 'Carries multiple lure trays, pliers, and leader spools cleanly.'),
    ('rod holder', 'Fishing Rod Holder', 'clamp on boat kayak fishing rod holder', 'Secures rods during trolling, rigging, or drift fishing.'),
    ('rod tube', 'Protective Fishing Rod Tube', 'hard case fishing rod travel tube', 'Guards rods against broken tips during travel and storage.'),
    ('cast net', 'Bait Cast Net', 'saltwater bait cast net 5ft 6ft', 'Gathers fresh local baitfish cleanly where cast nets are permitted.'),
    ('fillet knife', 'Flexible Fishing Fillet Knife', 'flexible stainless fishing fillet knife sheath', 'Cleans harvestable catch neatly with a corrosion-resistant blade.'),
    ('fish finder', 'Portable Fish Finder / Depth Sonar', 'portable fish finder depth sonar', 'Reads bottom depth, structure, and water temperature from boats or kayaks.'),
    ('fishfinder', 'Portable Fish Finder / Depth Sonar', 'portable fish finder depth sonar', 'Maps structure, drop-offs, and suspended fish cleanly.'),
    ('sonar', 'Portable Fish Finder / Depth Sonar', 'portable fish finder depth sonar', 'Helps locate depth breaks, reefs, and bait schools.'),
    ('downrigger', 'Fishing Downrigger & Release Clips', 'fishing downrigger release clips weight', 'Holds trolling lures precisely in deep thermoclines.'),
    ('fly tying', 'Fly Tying Vise & Tool Starter Kit', 'fly tying vise starter tool kit bobbin', 'Everything needed to start tying nymphs, dry flies, and streamers at home.'),
    ('vise', 'Rotary Fly Tying Vise', 'rotary fly tying vise pedestal', 'Holds hooks securely at every angle for neat thread and hackle wraps.'),
    ('bobbin', 'Ceramic Fly Tying Bobbin Holder', 'ceramic fly tying bobbin holder', 'Delivers smooth, fray-free thread tension while tying flies.'),
    ('pheasant tail', 'Ringneck Pheasant Tail Feathers', 'ringneck pheasant tail feathers fly tying', 'Natural fibers for classic trout nymphs and emergers.'),
    ('chenille', 'Fly Tying Chenille Assortment', 'fly tying chenille medium ultra pack', 'Builds durable, textured bodies for Woolly Buggers and worms.'),
    ('marabou', 'Strung Marabou Fly Tying Feathers', 'strung marabou fly tying feathers', 'Adds lifelike breathing action to streamer and jig tails.'),
    ('tungsten bead', 'Slotted Tungsten Fly Tying Beads', 'slotted tungsten fly tying beads assortment', 'Gets nymphs down into fast current seams quickly.'),
    ('bump board', 'Rigid Bump Board Fish Ruler', 'aluminum fishing bump board ruler', 'Accurate flat-surface length check for slot and minimum-size rules.'),
    ('measuring tape', 'Waterproof Fishing Measuring Tape', 'waterproof soft fishing measuring tape', 'Compact tape for checking catch length and girth on the water.'),
    ('fish scale', 'Digital Hanging Fish Scale', 'waterproof digital fishing scale', 'Weighs catches cleanly without guesswork.'),
    ('motion sickness', 'Motion Sickness Relief Wristbands', 'motion sickness relief bands sea travel', 'Drug-free comfort option for rolling offshore swells.'),
]

NEG_RE = re.compile(
    r'do not|don[\'’]t|avoid|mistake|prohibited|banned|illegal|unlawful|skiff-only|without approval|never use|not permitted|not allowed',
    re.I,
)

ELIGIBLE_PATH_RE = re.compile(
    r'^/(species|environments|trip-types|styles|waters|techniques|gear|guides|trips|destinations|north-america|tools|tides|fishing-licenses)/.+'
)

TIDES_CURATED_KIT = {
    'eyebrow': 'COASTAL & TIDE FISHING GEAR',
    'title': 'Essential tackle for fishing moving tides',
    'intro': 'Pair these NOAA tide windows with polarized optics, corrosion-resistant tackle, and waterproof deck storage.',
    'items': [
        {'name': 'Polarized Copper/Green Mirror Saltwater Sunglasses', 'query': 'polarized copper green mirror saltwater fishing sunglasses', 'why': 'Cuts surface glare across shallow tidal flats, grass edges, and jetty rips.'},
        {'name': 'Inshore Saltwater Spinning Rod & Reel Combo (3000–4000)', 'query': 'inshore saltwater spinning rod and reel combo 3000', 'why': 'Sealed-drag setup built for casting jigs, topwaters, and live bait in moving current.'},
        {'name': 'Saltwater Aluminum Fishing Pliers with Braid Cutters', 'query': 'saltwater corrosion resistant aluminum fishing pliers braid cutter', 'why': 'Unhooks toothy coastal species cleanly and trims fluorocarbon leaders in wet hands.'},
        {'name': 'Non-Slip Saltwater Wading Boots', 'query': 'saltwater wading boots non slip flats fishing', 'why': 'Protects feet from oyster bars, barnacles, and slick rock on falling tides.'},
        {'name': 'Waterproof Roll-Top Boat & Shore Dry Bag (20L)', 'query': 'waterproof roll top dry bag 20l fishing boating', 'why': 'Keeps phones, fishing licenses, and spare layers dry against salt spray.'},
    ],
}

LICENSE_CURATED_KIT = {
    'eyebrow': 'TRIP-READY PERMIT & TACKLE ESSENTIALS',
    'title': 'Field gear to pack alongside your fishing license',
    'intro': 'Keep your permit dry, verify slot limits cleanly, and carry core tackle that matches local regulations.',
    'items': [
        {'name': 'Waterproof Fishing License Holder & Lanyard Pouch', 'query': 'waterproof fishing license holder lanyard pouch', 'why': 'Keeps paper permits and stamps dry, readable, and ready for warden checks.'},
        {'name': 'Rigid Aluminum Fish Bump Board Ruler (36 in)', 'query': 'aluminum fishing bump board ruler 36 inch', 'why': 'Verifies exact minimum and slot-limit lengths fast before releasing or keeping fish.'},
        {'name': 'Rapala Digital Fish Scale (50 lb)', 'query': 'Rapala digital fishing scale 50 lb', 'why': 'Weighs catches accurately at the bank, pier, or boat deck.'},
        {'name': 'Polarized UV400 Fishing Sunglasses', 'query': 'polarized amber fishing sunglasses uv400', 'why': 'Spots shallow structure, cruising fish, and submerged hazards in bright glare.'},
        {'name': 'Waterproof Fishing Tackle Backpack with Trays', 'query': 'waterproof fishing tackle backpack with trays', 'why': 'Organizes hooks, weights, pliers, and spare leaders in one grab-and-go pack.'},
    ],
}


class Prose(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag not in ('img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'wbr'):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.stack:
            self.stack = self.stack[:len(self.stack) - 1 - self.stack[::-1].index(tag)]

    def handle_data(self, data):
        if any(t in self.stack for t in ('p', 'li', 'td', 'dd')) and not any(
            t in self.stack for t in ('script', 'style', 'nav', 'aside', 'a', 'footer')
        ):
            self.parts.append(data)


def _slug_token(text, limit=32):
    return re.sub(r'[^a-z0-9]+', '-', str(text or '').lower()).strip('-')[:limit] or 'tackle'


def selected(path, body):
    if 'data-affiliate-items=' in body:
        return None
    if path in CURATED_KITS:
        kit = CURATED_KITS[path]
        return {
            'eyebrow': kit['eyebrow'],
            'title': kit['title'],
            'intro': kit['intro'],
            'modified': kit.get('modified'),
            'items': [
                x if isinstance(x, dict) else {'name': x[0], 'query': x[1], 'why': x[2]}
                for x in kit['items']
            ],
        }
    if path == '/tides/' or path.startswith('/tides/'):
        return TIDES_CURATED_KIT
    if path.startswith('/fishing-licenses/') and path != '/fishing-licenses/':
        return LICENSE_CURATED_KIT
    if 'amazon.com/' in body:
        return None
    if not ELIGIBLE_PATH_RE.match(path):
        return None
    # Skip pure index/directory pages inside /north-america/ when they have no specific gear mentions;
    # the prose check naturally filters them, and we skip root directory paths without a slug.
    parser = Prose()
    parser.feed(body)
    text = ' '.join(parser.parts)
    if not text.strip():
        return None
    items = []
    seen_names = set()
    for term, name, query, why in TERMS:
        if name in seen_names:
            continue
        matches = list(re.finditer(r'(?<!\w)' + re.escape(term) + r's?(?!\w)', text, re.I))
        match = next(
            (m for m in matches if not NEG_RE.search(text[max(0, m.start() - 100):m.end() + 100])),
            None,
        )
        if match:
            seen_names.add(name)
            items.append({
                'name': name,
                'query': query,
                'why': why,
                'evidence': text[max(0, match.start() - 75):match.end() + 100].strip(),
            })
        if len(items) == 5:
            break
    if not items:
        return None
    return {
        'eyebrow': 'RECOMMENDED GEAR',
        'title': 'Gear & tackle mentioned on this page',
        'intro': 'Compare relevant options for the tackle and equipment discussed above. Use suitable gear you already own first.',
        'items': items,
    }


def _render_block(spec, tag, path='/'):
    page_slug = _slug_token(path.strip('/').split('/')[-1] if path.strip('/') else 'home', 28)
    rows = []
    for x in spec['items']:
        prod_slug = _slug_token(x.get('slug') or x['name'], 32)
        ascsubtag = f'castward_{page_slug}_{prod_slug}'[:96]
        href = 'https://www.amazon.com/s?' + urlencode({'k': x['query'], 'tag': tag, 'ascsubtag': ascsubtag})
        rows.append(
            '<li class="shop-item">'
            '<div><h3>' + E(x['name']) + '</h3><p>' + E(x['why']) + '</p></div>'
            '<a class="category-link" href="' + E(href, quote=True) + '" target="_blank" '
            'rel="sponsored nofollow noopener noreferrer" data-outbound="shopping" '
            'data-amz-product="' + E(prod_slug, quote=True) + '" '
            'data-track-src="amz:' + E(prod_slug, quote=True) + '" '
            'aria-label="Shop on Amazon: ' + E(x['name'], quote=True) + '">Check Price on Amazon ↗</a>'
            '</li>'
        )
    inner = (
        '<section class="prose-block shopping-list cw-gear-recs" data-affiliate-items="">'
        '<span class="eyebrow">' + E(spec['eyebrow']) + '</span>'
        '<h2>' + E(spec['title']) + '</h2>'
        '<p class="cw-gear-intro">' + E(spec['intro']) + '</p>'
        '<ul class="shop-items">' + ''.join(rows) + '</ul>'
        '<p class="cw-gear-kit-link"><a href="/guides/fishing-gear-quality-tiers/">Compare fishing gear quality tiers ↗</a></p>'
        '</section>'
    )
    return inner


def _insert_block(body, block):
    # Place cleanly in the main article/guide/tool/tide/license column above FAQs & bottom sources
    # without breaking layout or chat launcher.
    for marker, wrapped in (
        ('<section class="conditions-card tide-weather"', False),
        ('<section><h2>Before you fish in ', False),
        ('<section class="lic-step lic-more"', False),
        ('<section class="gr-section" id="faq">', False),
        ('<section class="guide-sources"', False),
        ('</div><aside class="article-aside">', False),
        ('<section class="gr-next"', False),
        ('<button class="chat-launch"', True),
    ):
        if marker in body:
            payload = '<div class="wrap">' + block + '</div>' if wrapped else block
            return body.replace(marker, payload + marker, 1)
    return body + '<div class="wrap">' + block + '</div>'


EXTRA_EMBED_PATHS = {'/fishing-licenses/non-resident-prices/', '/fishing-licenses/free-fishing-days/'}


def render_share_bar(path, title):
    url = 'https://castward.app' + path
    clean_title = (title or 'Castward Fishing Tool').split('|')[0].strip()
    return (
        '<div class="prose-block cw-share-bar" data-cw-share-bar '
        f'data-share-title="{E(clean_title, quote=True)}" '
        f'data-share-url="{E(url, quote=True)}" '
        'role="region" aria-label="Share or cite this fishing tool">'
        '<div class="cw-share-bar-head">'
        '<span class="eyebrow">SHARE &amp; CITE THIS TOOL</span>'
        '<p class="small">Pass this fishing reference to your crew, post it in an angling thread, or copy a clean citation.</p>'
        '</div>'
        '<div class="cw-share-bar-actions">'
        '<button type="button" class="btn outline cw-share-btn" data-cw-share="link">Share result / Copy link</button>'
        '<button type="button" class="btn outline cw-share-btn" data-cw-share="reddit">Share on Reddit</button>'
        '<button type="button" class="btn outline cw-share-btn" data-cw-share="x">Share on X</button>'
        '<button type="button" class="btn outline cw-share-btn" data-cw-share="cite">Copy citation</button>'
        '</div>'
        '<span class="small cw-share-status" role="status" aria-live="polite"></span>'
        '</div>'
    )


def _render_embed_box(path, title):
    url = 'https://castward.app' + path
    clean_title = (title or 'Castward Fishing Tool').split('|')[0].strip()
    snippet = (
        f'<iframe src="{url}" width="100%" height="720" '
        f'style="border:1px solid #d7dccb;border-radius:12px;" loading="lazy" '
        f'title="{E(clean_title, quote=True)}"></iframe>'
        f'<p style="font-size:12px;margin-top:6px;">Powered by '
        f'<a href="{url}">{E(clean_title)} — Castward</a></p>'
    )
    copy_js = (
        "var b=this,d=b.closest('details'),c=d&&d.querySelector('code'),s=d&&d.querySelector('.cw-embed-status');"
        "if(!c)return;var t=c.textContent||'';"
        "function done(){b.textContent='Copied HTML';if(s)s.textContent='Embed code copied to clipboard.';setTimeout(function(){b.textContent='Copy embed HTML';if(s)s.textContent='';},2400);}"
        "if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t).then(done).catch(function(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');document.body.removeChild(a);done();});}"
        "else{var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');document.body.removeChild(a);done();}"
    )
    return (
        '<details class="prose-block cw-embed-box" style="margin:1.25rem 0;padding:1rem 1.2rem;'
        'background:#f7f7ef;border:1px solid #d7dccb;border-radius:12px;">'
        '<summary style="cursor:pointer;font-weight:700;color:#173a2f;min-height:44px;padding:10px 0;">'
        '&lt;/&gt; Embed this free fishing tool on your site or club page</summary>'
        '<p class="small" style="margin:.6rem 0;">Copy and paste this HTML snippet to add this live tool to your blog, marina site, or fishing forum:</p>'
        '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:.65rem;margin:.5rem 0 .65rem;">'
        '<button type="button" class="btn outline cw-embed-copy" style="min-height:44px;padding:.42rem .85rem;font-size:.86rem;" '
        f'onclick="{E(copy_js, quote=True)}">Copy embed HTML</button>'
        '<span class="small cw-embed-status" role="status" aria-live="polite" style="color:#173a2f;"></span>'
        '</div>'
        '<pre style="overflow-x:auto;background:#fff;border:1px solid #cad3bc;border-radius:8px;padding:.75rem;font-size:.82rem;">'
        '<code>' + E(snippet) + '</code></pre>'
        '</details>'
    )


def install(pages, tag):
    count = 0
    for path, page in pages.items():
        if page.get('redirectTo') or page.get('noindex'):
            continue
        spec = selected(path, page['body'])
        if spec:
            block = _render_block(spec, tag, path)
            page['body'] = _insert_block(page['body'], block)
            page['affiliateItems'] = spec['items']
            if spec.get('modified'):
                page['modified'] = max(page.get('modified', ''), spec['modified'])
            count += 1
        if (
            (
                (path.startswith('/tools/') and path != '/tools/')
                or path in EXTRA_EMBED_PATHS
            )
            and 'cw-embed-box' not in page['body']
        ):
            share_html = '' if 'cw-share-bar' in page['body'] else render_share_bar(path, page.get('title', ''))
            page['body'] = _insert_block(page['body'], share_html + _render_embed_box(path, page.get('title', '')))
    return count
