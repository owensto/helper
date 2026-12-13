"""Interactive ice fishing trip selector and MN DNR ice-thickness safety planner."""
import json

FORMATS = [
    {
        "id": "guided-day",
        "label": "Guided day trip (mobile)",
        "fit": "Best when you want a guide moving you onto active walleye, perch, or lake trout with sonar coaching and drilled holes.",
        "shelter": "Portable flip-over or heated day house; you return to lodging on shore each evening.",
        "mobility": "High — guides can shift depth contours or follow structure if a morning bite slows.",
        "askOperator": "Confirm whether rods, tackle, electronics, live bait, ice transport, and fish cleaning are included in the day rate.",
        "sourceLabel": "Minnesota DNR — Fishing Regulations",
        "sourceUrl": "https://www.dnr.state.mn.us/fishing/regs.html"
    },
    {
        "id": "sleeper-house",
        "label": "Overnight sleeper fish house rental",
        "fit": "Best for multi-day trips on Lake of the Woods where you want heated bunks, a cooktop, and rattle-reel fishing right inside the cabin.",
        "shelter": "Pre-set hard-sided heated cabin with bunks, stove/heater, holes cut in the floor, and resort road access.",
        "mobility": "Low — the house stays parked on one plowed spot; ask whether the resort checks on you or moves houses between stays.",
        "askOperator": "Confirm bunks, bedding, cookware, vented heater and working CO detector, generator rules, bathroom setup, transport, and weather/ice cancellation policy.",
        "sourceLabel": "Minnesota DNR — Carbon Monoxide Poisoning in Ice Shelters",
        "sourceUrl": "https://www.dnr.state.mn.us/safety/ice/carbon-monoxide-poisoning-ice-shelters.html"
    },
    {
        "id": "diy-portable",
        "label": "DIY portable shelter",
        "fit": "Best for experienced anglers who already own an auger, flasher/sonar, sled, heater, and ice-safety picks and want to explore on their own schedule.",
        "shelter": "Pop-up hub or flip-over sled shelter you haul by foot, snowmobile, or ATV.",
        "mobility": "Highest — you choose when to drill new holes, verify your own ice thickness, and follow local shelter licensing rules.",
        "askOperator": "Check local ice-access road fees, bait-shop ice reports, Minnesota shelter licensing rules, and border-water removal deadlines (March 31 on Lake of the Woods).",
        "sourceLabel": "Minnesota DNR — General Ice Thickness Guidelines",
        "sourceUrl": "https://www.dnr.state.mn.us/safety/ice/thickness.html"
    }
]

LOADS = [
    {"id": "foot", "label": "Walking / on foot", "clearMin": 4, "clearMax": 4, "stationary": "6 inches (standing >2 hours)"},
    {"id": "sled-atv", "label": "Snowmobile or small ATV", "clearMin": 5, "clearMax": 7, "stationary": "10 inches (<1,100 lb machine + rider)"},
    {"id": "utv", "label": "Side-by-side ATV / UTV", "clearMin": 7, "clearMax": 8, "stationary": "13 inches (1,100–2,200 lb loaded)"},
    {"id": "car-suv", "label": "Small car or SUV", "clearMin": 9, "clearMax": 10, "stationary": "16 inches (2,200–4,400 lb loaded)"},
    {"id": "mid-suv", "label": "Medium SUV or small truck", "clearMin": 11, "clearMax": 12, "stationary": "16 inches for loaded weight over 2,200 and under 4,400 lb; 18 inches over 4,400 and under 6,600 lb"},
    {"id": "med-truck", "label": "Medium truck", "clearMin": 13, "clearMax": 13, "stationary": "18 inches (4,400–6,600 lb loaded)"},
    {"id": "hd-truck", "label": "Heavy-duty truck", "clearMin": 16, "clearMax": 17, "stationary": "22 inches (3/4-ton 4x4 up to 11,000 lb GVW)"},
    {"id": "wheelhouse", "label": "Heavy-duty truck with wheelhouse shelter", "clearMin": 20, "clearMax": None, "stationary": "The DNR table gives no stationary minimum for a truck plus wheelhouse; its 22-inch figure applies to a 3/4-ton 4x4 vehicle with maximum GVW 11,000 lb"}
]


def render():
    fmt_opts = ''.join(f'<option value="{f["id"]}">{f["label"]}</option>' for f in FORMATS)
    load_opts = ''.join(
        f'<option value="{l["id"]}"{" selected" if l["id"] == "wheelhouse" else ""}>{l["label"]}</option>'
        for l in LOADS
    )
    payload = json.dumps({"formats": FORMATS, "loads": LOADS}, ensure_ascii=False).replace('<', '\\u003c')
    return '''<div class="sleeper-planner" id="sleeper-planner">
<link rel="stylesheet" href="/assets/sleeper-house.css">
<form id="sh-form"><div class="sh-grid">
<label for="sh-format">Trip style<select id="sh-format" name="format">''' + fmt_opts + '''</select></label>
<label for="sh-load">Travel &amp; vehicle load (MN DNR)<select id="sh-load" name="load">''' + load_opts + '''</select></label>
<label for="sh-ice">Ice surface condition<select id="sh-ice" name="ice"><option value="clear">New, clear solid ice</option><option value="white">White / snow-refrozen ice (double thickness)</option></select></label>
</div>
<div class="sh-actions"><button class="btn" type="submit">Update trip &amp; ice check</button> <button class="btn outline" type="reset">Reset</button></div>
</form>
<div id="sh-result" role="status" aria-live="polite"><p>Pick a trip style, vehicle load, and ice condition to compare guided trips vs. sleeper houses with Minnesota DNR ice guidelines.</p></div>
<p class="small">Ice thickness minimums come directly from Minnesota DNR general guidelines for new, clear ice (double for white ice). The DNR does not measure ice thickness on Minnesota lakes; verify live local ice reports before stepping onto any water.</p>
<noscript><p>JavaScript is off. Use the Guided vs. Sleeper House comparison table and Minnesota DNR ice thickness table directly below.</p></noscript>
<script id="sh-data" type="application/json">''' + payload + '''</script>
<script src="/assets/sleeper-house.js" defer></script>
<script type="application/ld+json">{"@context":"https://schema.org","@type":"WebApplication","name":"Ice Fishing Guide vs. Sleeper House and Ice Thickness Planner","applicationCategory":"UtilitiesApplication","operatingSystem":"Any","isAccessibleForFree":true,"description":"Compare guided ice fishing trips, Lake of the Woods sleeper fish house rentals, and DIY portable shelters alongside Minnesota DNR clear-ice, white-ice, and stationary-load thickness guidelines."}</script></div>'''
