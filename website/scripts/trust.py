"""Castward trust pages and shared consent controls."""
from photography import credits
from legal_content import LEGAL, APP_PRIVACY, legal_body
PAGES = {
}

CORRECTIONS = [
    ('December 7, 2026', 'Utah, Wyoming and Missouri hubs, Costa Rica and Finland licences, silver perch, warmouth and longnose gar', 'Corrected Lake Powell and Flaming Gorge licence rules, the Lake Taneycomo trout permit zone, the Costa Rica shore card and Finland sea-trolling rules, Queensland silver perch limits, and two fish ID details.'),
    ('December 7, 2026', 'Nova Scotia, Northwest Territories, and Colorado licence checklists and links', 'Restored missing dollar digits in four formatted fee amounts ($34.55 / $13.04 on Nova Scotia, $51.73 / $12.93 on Northwest Territories, and $12.76 Habitat Stamp on the Colorado hub link).'),
    ('December 7, 2026', 'Costa Rica, Finland, Iceland, Croatia, and ACT licences, 8 US state hubs, 4 water guides, and 6 species pages', 'Added live-verified fee tables, gear-disinfection and permit rules, and FAQs for Costa Rica (INCOPESCA), Finland (Metsähallitus), Iceland (MAST Act 60/2006 & Directorate of Fisheries), Croatia (May 2026 NN 48/2026 sea fees & freshwater rights-holder permits), and Australian Capital Territory (Fisheries Act 2000 & Googong NSW rule); upgraded South Dakota, Utah, Vermont, Idaho, Wyoming, Tennessee, Missouri, and Arizona fishing hubs; completed all remaining non-protected water guides (backcountry small streams, canals and urban water, glacier-influenced rivers, tropical floodplains); rebuilt warmouth, green sunfish, longnose gar, Gulf flounder, Pacific bonito, and Australian silver perch ID and rules pages.'),
    ('December 6, 2026', 'Amberjack, triggerfish, and bream species pages', 'Replaced charter, travel-operator, and tourism links with Florida FWC, NOAA Fisheries, and FishBase species identification and regulation records.'),
    ('December 6, 2026', 'Canada, Australia, and Sweden licences, 6 US state hubs, and 4 water guides', 'Added live-verified fee tables, access permit summaries, and FAQs for Nova Scotia, Northwest Territories, Northern Territory, and Sweden fishing licences; upgraded New York, Colorado, Wisconsin, Oregon, Maine, and Ohio fishing hubs; added federal 50 CFR 622, FWC, NWS, NPS, USFWS, and CDFW tables for reef-bottom, alpine lakes, spring-fed creeks, and rocky shores and kelp; rebuilt chain pickerel, Atlantic croaker, and black rockfish ID guides.'),
    ('December 6, 2026', 'Sailfish species page', 'Replaced a tourism-board link (visitfloridakeys.com) with NOAA Fisheries Atlantic billfish minimum sizes (63-inch LJFL), 50 CFR 635.21 tournament circle-hook and in-water release rules, and FishBase records for Atlantic and Indo-Pacific sailfish.'),
    ('December 6, 2026', 'Head-term species ID pages and US fishing hubs', 'Added agency-verified identification tables, regulations, and FAQs for trout, catfish, crappie, perch, bluefin tuna, sailfish, peacock bass, cod, and mackerel, plus US and state fishing hubs (Florida, California, Washington, Montana), all remaining trip types (big-game, lake-reservoir, bank-wading), and ponds and big-river environments.'),
    ('December 6, 2026', 'Non-resident fishing license cost table (Colorado row)', 'Added Colorado CPW $9.13 additional-day pricing so the 3-day cell ($52.92) and 7-day cell ($89.44) match the state licence page rather than jumping to the 5-day ($53.80) and annual ($136.77) prices.'),
    ('December 6, 2026', 'Montana and Georgia fishing licences', 'Added the Montana FWP Online Licensing Service 2.9% + $0.30 processing fee note to clarify counter vs online totals, and replaced placeholder Georgia trout wording with published Georgia DNR Trout License fees ($10 resident / $25 non-resident annual; $5 / $10 1-day).'),
    ('December 6, 2026', 'White bass species page', 'Replaced an incorrect NOAA Fisheries marine regulation link on freshwater white bass (Morone chrysops) with Texas Parks and Wildlife, Missouri Department of Conservation and Minnesota DNR freshwater references.'),
    ('December 6, 2026', 'Fishing lingo, research register and Kabinakagami fly-in trip', 'Removed magazine, charter and tourism-blog credits lacking primary agency sources from /fishing-lingo/, filtered non-primary hosts out of /research/ (replacing template wording), and replaced Northern Ontario Travel links with Ontario MNRF Zone 8, walleye and pike references.'),
    ('December 6, 2026', 'Non-resident fishing license cost table (Michigan row)', 'Michigan 3-day and 7-day cells showed the $76 annual licence instead of multi-day daily pricing; the table now calculates $30 (3 days) and $70 (7 days) from Michigan DNR $10 daily licences.'),
    ('December 6, 2026', 'North Carolina fishing licence', 'Missing inland licence prices were populated from the NCWRC fee schedule ($32 resident / $56 non-resident annual; $12 / $29 10-day) alongside NC DMF coastal CRFL fees and the $11 Mountain Heritage Trout 3-day licence.'),
    ('December 6, 2026', 'Tarakihi, black marlin, milkfish and yellowfin tuna', 'Remaining freshwater Fish & Game New Zealand rule links on these marine species were replaced with Fisheries New Zealand (MPI) marine recreational rules.'),
    ('December 6, 2026', 'Seasonal evidence register and fishing glossary', 'Tour-operator, tourism-board, retail and magazine reference links were filtered out of /seasons/ and /glossary/ so only agency, statute, museum and FishBase sources render.'),
    ('December 6, 2026', 'North Dakota fishing licence', 'The page said darkhouse spearfishers must register. The 2026-28 North Dakota Fishing Guide ended that rule.'),
    ('December 6, 2026', 'South Dakota fishing licence', 'The visitor annual price left out the $25 Habitat Stamp. The total is now $105.'),
    ('December 6, 2026', 'Tasmania and Alberta fishing licences', 'Both pages had missing prices. The Tasmania page now gives the inland and sea fees, and the Alberta page gives the fee of each residency group.'),
    ('December 6, 2026', 'Alligator gar', 'The page did not name the Trinity River rule: only alligator gar under 48 inches may be kept there.'),
    ('December 6, 2026', 'Giant trevally, greater amberjack and other sea fish', 'New Zealand rule links went to Fish & Game New Zealand, which licenses freshwater fishing only. They now go to Fisheries New Zealand. An aquarium and a magazine source were removed.'),
    ('December 6, 2026', 'Andros, Cabo and Cairns trips', 'Season windows that came from a travel seller or a magazine were removed. The pages now show the Bahamas, Mexico and Queensland rules.'),
    ('December 6, 2026', 'Lake Winnipeg, Lake Okeechobee and Ontario fly-in trips', 'Tourism and lodge credits were removed. The pages now show the Manitoba, Florida FWC and Ontario size and catch limits.'),
    ('December 6, 2026', 'Islamorada and Lake Fork trips', 'The pages gave no limits. They now show the Florida FWC permit season and the TPWD bass slot.'),
    ('December 6, 2026', 'Pier, surf and kayak guides', 'Credits to a tackle industry site were replaced by Florida FWC, National Weather Service and Coast Guard rules.'),
    ('December 6, 2026', 'First tarpon trip and Outer Banks drum run', 'Two tourism sources were replaced by Florida FWC, and a broken sentence on harvest reports was fixed. The tarpon species page linked the Colorado licence by mistake; the link is gone.'),
    ('December 6, 2026', 'Spain fishing licence', 'The page said any visitor can buy the interregional freshwater licence and that it runs three years. Aragon states that it is for Spanish citizens and residents of Spain and that it is valid one year. The catch report in PescaREC is daily; the page no longer says "within 24 hours".'),
    ('December 6, 2026', 'France fishing licence', 'Fishing without a card can cost a fine of up to 450 euros. The 38 euro fine is for an angler who has a card but does not carry it (Service-Public.fr). The card site has French and German, not English. The migratory fish supplement now shows its price of 20 euros.'),
    ('December 6, 2026', 'New Mexico fishing licence', 'The lowest visitor price showed $12 without the $4 Habitat Management and Access Validation that adults must buy. It now shows the $16 total. The 2026 free fishing dates are added.'),
    ('December 6, 2026', 'Delaware fishing licence', 'The free fishing day rule now uses the law text: up to 2 days within National Fishing Week. The FIN number line now names who does not need one.'),
    ('December 6, 2026', 'Shortfin mako and bluefish', 'The New Zealand rule link went to Fish & Game New Zealand, which licenses freshwater fishing only. It now goes to Fisheries New Zealand.'),
    ('December 6, 2026', 'Golden dorado', 'The page called the name a broad fishing name. It is one species, Salminus brasiliensis. A tour operator source was replaced by FishBase and the U.S. Fish and Wildlife Service.'),
    ('December 6, 2026', 'Striped bass', 'The licence line linked Hawaii; the link is gone. The Chesapeake season row came from a charter page and now uses the Maryland DNR dates. The rules answer now gives the ASMFC slot limits.'),
    ('December 6, 2026', 'Bowfin and brook trout', 'Rule links to NOAA marine pages and a Northern Territory page were removed from these two freshwater fish.'),
    ('December 6, 2026', 'Steelhead Alley, Madison River, Seward, San Diego bluefin and Prince Edward Island bluefin trips', 'Season lines that came from a magazine, a tourism page or a search excerpt were removed. The pages now show the agency rules for each water with the year of the rule.'),
    ('December 6, 2026', 'Boca Grande tarpon and Outer Banks drum run', 'The pages had no rule numbers. They now show the Florida FWC gear rules for Boca Grande Pass and the North Carolina red drum slot, hook and harvest report rules.'),
    ('December 6, 2026', 'Fly tying for beginners and Elk Hair Caddis', 'Tool, material and recipe notes credited to a shop were replaced by the Minnesota DNR and the Fly Fishers International manual. The first pattern is now the Woolly Bugger, as in both sources.'),
    ('December 6, 2026', 'Gallatin River and Texas trips', 'Template lines with no fact were removed. The Gallatin page now separates the Yellowstone National Park rules from the Montana rules.'),
    ('December 6, 2026', 'North Carolina delayed harvest trout', 'The page gave June 5, 2027 as the Friday that ends catch and release. That Friday is June 4, 2027; harvest opens on Saturday, June 5.'),
    ('December 6, 2026', 'South Africa fishing permit', 'The page gave no price for the sea angling permit. It now shows the fees of Government Notice 795: R45 for four weeks or R69 for a year, plus a R7 application fee.'),
    ('December 6, 2026', 'Final 9 US fishing licences (51/51 complete)', 'Added live-verified agency fee tables, trip-decision math, and FAQs for Arizona, Connecticut, US Federal (NOAA HMS and Yellowstone), Hawaii (2024–2026 non-resident marine fees), Iowa, Mississippi (showing MDWFP base, agent, and processing fees), Rhode Island (online vs vendor rates), Utah (3-day minimum, no 1-day pass), and Vermont ($0 online fee).'),
    ('December 6, 2026', 'Fly-tying guides, Research desk, and Videos hub', 'Replaced third-party fly-tying tutorial links on Pheasant Tail Nymph and Zebra Midge with Fly Fishers International, filtered magazine hosts on the source register, and removed magazine citations from the world-record Short description.'),
    ('December 6, 2026', 'Common snook', 'The Florida rules are now shown for the nine FWC regions with the closed dates of each region. The page no longer treats Florida as two coasts.'),
    ('December 6, 2026', 'Walleye', 'Local names and season notes that came from magazines, lodges and tourism pages were removed. The walleye and sauger marks now come from the Minnesota DNR.'),
    ('December 6, 2026', 'Detroit River, Kenai River and New Jersey tautog trips', 'Season lines that came from charter listings, a tourism page and a magazine were replaced by the Michigan DNR, Ontario, Alaska Department of Fish and Game and NJDEP rules.'),
    ('December 6, 2026', 'Merino wool base layers', 'Fabric claims credited to a shop and a maker journal were removed, with the fabric weight table that had no other source. The fabric table now uses OSHA and Woolmark.'),
    ('December 6, 2026', 'Barramundi and northern pike', 'A tour listing and three lodge articles were removed as sources. The licence line on the pike page linked the US state of Georgia by mistake, and the mahi-mahi page linked Oregon; both links are gone.'),
    ('December 6, 2026', 'Nebraska fishing permit', 'A free fishing day rule with no agency source was removed.'),
    ('December 6, 2026', 'Montana first fly fishing trip', 'The page now shows the Montana Fish, Wildlife & Parks visitor prices with the check date.'),
    ('December 5, 2026', 'New Brunswick fishing licence', 'The page said it knew of no saltwater exemption. The province states that tidal waters need no fishing licence. The page now says so.'),
    ('December 6, 2026', 'Massachusetts fishing licence', 'Resident ages 15 to 17 receive the freshwater licence free and the Wildlands Conservation Stamp free under M.G.L. c. 131, section 13A; the table row changed from $5.00 to Free.'),
    ('December 6, 2026', 'North Dakota and South Dakota fishing licences', 'North Dakota hero badge now shows $53 including the required $5 non-resident certificate. On the non-resident price comparison table, South Dakota 3-day now shows $70 including the required $25 Habitat Stamp, plus the May 15 to 17, 2026 free fishing weekend.'),
    ('December 6, 2026', 'Chattahoochee below Buford Dam', 'Inland brown trout on the Georgia tailwater was labelled Sea trout in the species chips and evidence card. The page now maps to Brown trout.'),
    ('December 6, 2026', 'Water guides and Florida Keys destination', 'Remaining retail, tourism and third-party source links on the water habitat guides and Florida Keys destination page were replaced with Florida FWC, NOAA, TPWD, NPS, MDC and Minnesota DNR agency pages.'),
    ('December 5, 2026', 'West Virginia fishing licence', 'The lowest visitor price showed $3 without the required $13 stamp. It now shows the $16 total, and the annual licences show the calendar-year end date.'),
    ('December 5, 2026', 'Brown trout on 42 inland trip pages', 'Trips such as the upper Kennebec and the Manistee below Tippy Dam named the fish "Sea trout". The source for each water records brown trout, and the pages now say brown trout.'),
    ('December 5, 2026', 'Little tunny', 'The opening paragraph linked the Alaska licence. This Atlantic fish does not live in Alaska; the link is gone.'),
    ('December 5, 2026', 'Alaska fishing packing list', 'The air travel row said all sharp hooks and pliers go in checked bags. TSA names only large fish hooks; the row now uses the TSA wording.'),
    ('December 5, 2026', 'Gulf red snapper season', 'A tourism page was the source for the season. The page now uses the federal rule (50 CFR 622) and the five Gulf state agencies.'),
    ('December 5, 2026', 'Waders, layering, first flies, sight fishing and fish house guides', 'Credits to shops, outfitters and charter pages were removed. Each claim now has an agency source or is deleted. The operator rate table on the fish house page is gone.'),
    ('December 5, 2026', 'Bozeman and Big Sky', 'The page named one local operator as its source. It now uses Montana Fish, Wildlife & Parks and the National Park Service.'),
    ('December 5, 2026', 'Fishing weather tool', 'A Small Craft Advisory does not start at one wind speed. The page now shows the threshold for each National Weather Service region.'),
    ('December 5, 2026', 'Copper shark', 'Maximum length changed from 3.25 m to 2.95 m to match the cited fish reference.'),
    ('December 5, 2026', 'Waubay Lake ice fishing', 'Fish list changed to the species South Dakota Game, Fish and Parks manages the lake for. Licence age changed from 16 to 18.'),
    ('December 5, 2026', 'Pumpkinseed', 'A size range with no source was replaced by the FishBase and Ontario lengths.'),
    ('December 5, 2026', 'Malta fishing licence', 'The law title was wrong. It now names Subsidiary Legislation 425.01, Fishery Regulations.'),
    ('December 5, 2026', 'Tanzania fishing licence', 'The conserved-area rule is section 23 of the Fisheries Act, not section 22.'),
    ('December 5, 2026', 'Namibia fishing permit', 'A dead source link was replaced by the current ministry document.'),
]


def about_sections():
    import json
    from pathlib import Path
    from urllib.parse import urlsplit
    root = Path(__file__).resolve().parents[1]
    records = json.loads((root/'src/licenses.json').read_text())['jurisdictions']
    hosts = set()
    def walk(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ('url', 'source') and isinstance(value, str) and value.startswith('http'):
                    hosts.add(urlsplit(value).hostname)
                else:
                    walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)
    walk(records)
    stations = len(json.loads((root/'src/tide-stations.json').read_text())['stations'])
    log = '<ul>' + ''.join('<li><strong>' + d + ', ' + page + '.</strong> ' + note + '</li>' for d, page, note in CORRECTIONS) + '</ul>'
    return [
        ('Find your water. Go prepared.', 'Castward is a fishing trip atlas. It has trip pages for named waters, fishing licence pages by state and country, fish pages with local names, tide charts, a moon and tide calendar, packing lists and gear guides. It does not report live conditions and it does not replace the rule book. Use it to plan, then confirm the rules with the agency we link.', ''),
        ('How we check facts', 'Every licence fee, age rule, season date, size limit and bag limit on Castward comes from the page of the agency that sets it: the state or national fisheries department, the law text, or the official licence shop. The source link and the date we checked it sit next to the number. When an agency page does not give a fact, we leave the fact out. We do not write regulations, records, prices, guide names or catch reports that we cannot trace to a source.'
            '</p><ul><li><strong>Licences:</strong> ' + str(len(records)) + ' states, provinces and countries, with links to ' + str(len(hosts)) + ' official and primary websites. Each record shows its last check date, and we re-check the oldest records first.</li>'
            '<li><strong>Tides:</strong> high and low tide predictions for ' + str(stations) + ' stations come from NOAA CO-OPS. We do not type a tide time by hand.</li>'
            '<li><strong>Moon phases:</strong> dates come from NASA. The spring and neap tide notes come from NOAA Ocean Service.</li>'
            '<li><strong>Fish:</strong> names, sizes and ranges come from FishBase and fisheries agencies. Local names keep the region where they are used.</li>'
            '<li><strong>Calendars and tools:</strong> we do not rate a day as good or bad for fishing.</li></ul><p>'
            'The <a href="/research/">source register</a> lists the sources behind the trip pages.', 'how-we-check'),
        ('Corrections', 'Tell us when a fee, date or rule on a page is out of date: email contact@castward.app or use the <a href="/contact/">contact page</a> and name the page. We check the agency page, fix the record, and change the check date. Recent corrections:</p>' + log + '<p>Rules change during a season. The agency page is the authority when it and Castward differ.', 'corrections'),
        ('Who runs Castward', 'Castward is the site operator and publisher. We do not claim local guide credentials, and we do not sell or guarantee a third-party trip. Fish on your own judgment and follow local safety advice.', ''),
        ('How Castward earns money', 'Gear lists link to Amazon. We earn a commission from qualifying purchases through these links, and the price you pay does not change. A link is a search or a product page; it does not change what a trip page says about a water. Read the <a href="/affiliate-disclosure/">affiliate disclosure</a>.', ''),
        ('Pictures and video', 'Our pictures and videos include AI-generated scenes. They show the kind of water a trip has. They are not photos or film of the named place, a real trip or a real catch. See the <a href="/videos/">video collection</a> for film descriptions. Photo and image sources are listed below.', ''),
        ('Plans without an account', 'Create a fishing plan and save it in your browser. There is no central plan account. Export a copy before you clear browser data. Contact us about <a href="/for-guides/">guide listings</a>, partnerships or press requests.', ''),
    ]

def install(pages, add, intro, footer):
    sections = about_sections()
    body = intro('CASTWARD / ABOUT', 'About Castward', 'Last updated December 7, 2026') + '<article class="wrap prose trust-content">' + ''.join('<section' + (' id="' + anchor + '"' if anchor else '') + '><h2>' + h + '</h2><p>' + p + '</p></section>' for h, p, anchor in sections) + '</article>'
    body += credits().replace('<section class="section">', '<section class="section" id="photo-credits">', 1)
    add('/about/', 'About Castward: how we check fishing facts | Castward', 'What Castward is, how we check licence fees, seasons and limits against fisheries agency pages, how to send a correction, and how the site earns money.', body, 'trust')
    pages['/about/']['modified'] = '2026-12-07'
    for slug, (title, sections) in LEGAL.items():
        add('/'+slug+'/', title+' | Castward', title+' for the Castward fishing atlas, planner and contact service.', legal_body(slug,title,sections,intro), 'trust')
        pages['/'+slug+'/']['modified']='2026-11-10'
    add('/privacy/app/', APP_PRIVACY[0]+' | Castward', 'Privacy policy for the Castward app for iPhone and Android: what stays on your phone and what leaves it.', legal_body('privacy/app',APP_PRIVACY[0],APP_PRIVACY[1],intro,'November 29, 2026'), 'trust')
    pages['/privacy/app/']['modified']='2026-11-29'
    form='''<div class="wrap trust-content"><p>For trip questions, corrections, guide listings, partnerships or press, email <span class="footer-email">contact@castward.app</span>.</p><p>For privacy requests, use privacy@castward.app. We cannot confirm a booking or provide emergency assistance through this form.</p><form id="contact-form"><div class="form-field"><label for="contact-name">Name</label><input id="contact-name" name="name" autocomplete="name" maxlength="100" required></div><div class="form-field"><label for="contact-email">Email</label><input id="contact-email" name="email" type="email" autocomplete="email" maxlength="254" required></div><div class="form-field"><label for="contact-topic">Topic</label><select id="contact-topic" name="topic"><option value="trip question">Trip question</option><option value="guide or captain listing">Guide or captain listing</option><option value="partnership">Partnership</option><option value="press">Press</option><option value="other">Other</option></select></div><div class="form-field"><label for="contact-message">Message</label><textarea id="contact-message" name="message" rows="7" minlength="10" maxlength="5000" required></textarea></div><div class="contact-honey" aria-hidden="true"><label for="contact-website">Leave this field empty</label><input id="contact-website" name="website" tabindex="-1" autocomplete="off"></div><label class="consent-line"><input name="consent" type="checkbox" required><span>I agree that Castward may use these details to answer my request, as described in the <a href="/privacy/">privacy policy</a>. This does not subscribe me to marketing.</span></label><button type="submit" class="btn">Send message</button><p id="contact-status" role="status" aria-live="polite"></p></form><noscript><p>Please email contact@castward.app. This form requires JavaScript.</p></noscript></div>'''
    add('/contact/','Contact Castward','Contact Castward about fishing trips, guide listings, partnerships, press or site corrections.',intro('CASTWARD / CONTACT','Let’s talk about the water.','Send a question or help us improve the atlas.')+form,'contact')
    links=''.join(f'<a href="/{slug}/">{label}</a>' for slug,label in [('about','About'),('contact','Contact'),('privacy','Privacy'),('terms','Terms'),('cookies','Cookies'),('disclaimer','Fishing safety'),('affiliate-disclosure','Affiliate disclosure'),('accessibility','Accessibility')])
    footer=footer.replace('</footer>','<div class="wrap"><div class="footer-legal-bar"><nav class="footer-legal-links" aria-label="Trust and legal">'+links+'</nav><span class="footer-email">contact@castward.app</span></div><div class="footer-meta-row"><span>© 2026 Castward · Go prepared. Leave the water better.</span><div class="footer-legal-links"><button type="button" class="cookie-settings" data-cookie-settings>Cookie settings</button><a class="privacy-choice" href="/privacy/#do-not-sell">Do Not Sell or Share My Personal Information</a></div></div></div></footer>')
    footer+='''<section id="cookie-banner" aria-label="Cookie consent"><p>Castward uses optional Google Analytics to understand site use. We load analytics only with your consent. Your local fishing plan works either way. <a href="/cookies/">Cookies and storage</a></p><div class="action-row"><button type="button" class="btn" data-consent="accept">Accept</button><button type="button" class="btn outline" data-consent="reject">Reject non-essential</button></div></section>'''
    return footer
