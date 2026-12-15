"""Index recovery crawl paths: complete hub child lists and in-text links to kept zero-impression pages.

Every added editorial paragraph contains strictly one link (max 1 new link per paragraph).
Hub child sections list every kept (indexable, non-redirect) child URL that was missing from its hub.
"""
from collections import defaultdict
from html import escape
import re

RECOVERY_DATE = '2026-12-05'

# (source_path, target_path, anchor_label, sentence_template_with_{link})
# Every target is a kept zero-impression page; every source is home, a hub, or a top-impression page
# (respecting the Dec 4 crawl holds on shoal-bass, gummy-shark, buoy-10-salmon, lake-trout, rainbow-trout).
CRAWL_LINKS = [
    # --- Core hubs, tools, and top-level pages ---
    ('/', '/species/', 'complete species guide index',
     'Browse the {link} for habitat notes, local names, and matching waters before picking tackle.'),
    ('/', '/trip-types/', 'trip-type guides',
     'Compare our {link} when you know the style of fishing you want before choosing a water.'),
    ('/', '/north-america/united-states/', 'United States fishing waters directory',
     'Start with the {link} to scan US lakes, rivers, and coastal fisheries state by state.'),
    ('/', '/tools/tides/', 'live tide planner',
     'Check coastal water movement in the {link} before setting launch times on saltwater flats or inlets.'),
    ('/', '/tools/weather/', 'fishing weather tool',
     'Review wind, pressure, and rain windows in the {link} as your trip date gets closer.'),
    ('/', '/seasons/', 'fishing seasons guide',
     'Match target species to month-by-month weather windows using the {link}.'),
    ('/', '/local-classics/', 'local classic fisheries',
     'Explore well-known regional waters in our {link} roundup.'),
    ('/', '/for-guides/', 'information for fishing guides and outfitters',
     'Charter captains and local outfitters can review {link} to see how Castward lists public waters.'),
    ('/', '/research/', 'Castward fishery source register',
     'The sources behind our species notes and regulation links are listed in the {link}.'),
    ('/', '/guides/fishing-waders-buying-guide/', 'fishing waders buying guide',
     'Cold-water river and surf anglers can compare breathable and neoprene builds in the {link}.'),
    ('/', '/fishing-licenses/free-fishing-days/', 'US free fishing days calendar',
     'Check state dates where no permit is needed in our {link}.'),
    ('/', '/fishing-licenses/non-resident-prices/', 'non-resident fishing licence price guide',
     'Compare out-of-state short-term and annual permit fees in the {link}.'),
    ('/', '/north-america/canada/', 'Canada fishing provinces and regional guides',
     'Explore Canadian lake, river, and coastal fisheries province by province in the {link}.'),
    ('/', '/countries/', 'world fishing countries directory',
     'Browse international country collections and verified destination profiles in the {link}.'),
    ('/', '/environments/', 'fishing water environments library',
     'Match tackle and seasonal tactics across 22 freshwater and marine habitats in the {link}.'),
    ('/', '/privacy/', 'Castward privacy policy',
     'Review local browser storage and data handling details in the {link}.'),
    ('/', '/contact/', 'Castward corrections and reader contact page',
     'Report regulation updates or send editorial questions through the {link}.'),
    ('/', '/accessibility/', 'Castward accessibility statement',
     'Read keyboard navigation, contrast, and screen-reader notes on the {link}.'),
    ('/privacy/', '/privacy/app/', 'Castward mobile app privacy policy',
     'Details for mobile app users live on the separate {link}.'),

    # --- Top-10 impression pages -> relevant kept zero-impression species, licences, waters, guides ---
    ('/species/turbot/', '/species/southern-flounder/', 'southern flounder guide',
     'Anglers comparing flatfish across the Atlantic can check the {link} for estuarine ambush habits.'),
    ('/species/turbot/', '/species/atlantic-salmon/', 'Atlantic salmon guide',
     'Cold-water European and North Atlantic anglers also pair coastal trips with the {link}.'),
    ('/species/turbot/', '/environments/surf-beaches/', 'surf and beach fishing guide',
     'Shoreline anglers targeting flatfish from sandy beaches can review our {link}.'),

    ('/trip-types/fraser-white-sturgeon/', '/species/chinook-salmon/', 'Chinook salmon guide',
     'Pacific Northwest river anglers often pair sturgeon seasons with runs covered in the {link}.'),
    ('/trip-types/fraser-white-sturgeon/', '/species/pink-salmon/', 'pink salmon guide',
     'In odd-numbered years, lower river tributaries also fill with runs described in the {link}.'),
    ('/trip-types/fraser-white-sturgeon/', '/environments/rivers-streams/', 'rivers and streams guide',
     'Reading seams, eddies, and drop-offs across big current is covered in the {link}.'),
    ('/trip-types/fraser-white-sturgeon/', '/environments/spring-fed/', 'spring-fed stream guide',
     'For technical clear-water trout sessions between big-river days, see the {link}.'),

    ('/fishing-licenses/ca-british-columbia/', '/fishing-licenses/us-alaska/', 'Alaska fishing licence rules',
     'Northbound Pacific anglers crossing the border should also verify {link}.'),
    ('/fishing-licenses/ca-british-columbia/', '/fishing-licenses/us-washington/', 'Washington fishing licence rules',
     'Southbound trips across Puget Sound or the Columbia require checking {link}.'),
    ('/fishing-licenses/ca-british-columbia/', '/fishing-licenses/us-oregon/', 'Oregon fishing licence rules',
     'Coastal salmon and steelhead anglers continuing south should review {link}.'),
    ('/fishing-licenses/ca-british-columbia/', '/species/arctic-char/', 'Arctic char guide',
     'Cold northern watersheds across western and northern Canada also hold populations detailed in the {link}.'),
    ('/fishing-licenses/ca-british-columbia/', '/species/arctic-grayling/', 'Arctic grayling guide',
     'Northern interior rivers in British Columbia and Yukon feature dry-fly fishing covered in the {link}.'),
    ('/fishing-licenses/ca-british-columbia/', '/species/burbot/', 'burbot guide',
     'Winter and deep-lake anglers in northern BC lakes also target freshwater cod described in the {link}.'),

    ('/species/mahi-mahi/', '/species/blue-marlin/', 'blue marlin guide',
     'Offshore weedlines and temperature breaks that hold mahi-mahi also draw billfish covered in the {link}.'),
    ('/species/mahi-mahi/', '/species/wahoo/', 'wahoo guide',
     'High-speed trolling along the same offshore ledges often produces strikes covered in the {link}.'),
    ('/species/mahi-mahi/', '/species/atlantic-sailfish/', 'Atlantic sailfish guide',
     'Florida and Gulf Stream crews drifting live bait along color changes also encounter fish from the {link}.'),
    ('/species/mahi-mahi/', '/species/bigeye-tuna/', 'bigeye tuna guide',
     'Canyon edges and deep offshore seamounts hold pelagic schools described in the {link}.'),
    ('/species/mahi-mahi/', '/species/cobia/', 'cobia guide',
     'Floating structure and coastal buoys along warm currents also shelter fish covered in the {link}.'),
    ('/species/mahi-mahi/', '/species/great-barracuda/', 'great barracuda guide',
     'Reef edges and bluewater wrecks near mahi grounds commonly hold predators detailed in the {link}.'),
    ('/species/mahi-mahi/', '/fishing-licenses/us-california/', 'California fishing licence rules',
     'Southern California offshore anglers running for dorado should confirm {link}.'),
    ('/species/mahi-mahi/', '/fishing-licenses/us-florida/', 'Florida fishing licence rules',
     'Atlantic and Keys dolphin trips launching from Florida marinas require checking {link}.'),
    ('/species/mahi-mahi/', '/fishing-licenses/us-texas/', 'Texas fishing licence rules',
     'Gulf trips running out to Texas weedlines and rigs require reviewing {link}.'),
    ('/species/mahi-mahi/', '/fishing-licenses/us-hawaii/', 'Hawaii fishing licence rules',
     'Pacific island anglers targeting mahi-mahi near FADs can check {link}.'),
    ('/species/mahi-mahi/', '/fishing-licenses/us-north-carolina/', 'North Carolina fishing licence rules',
     'Outer Banks Gulf Stream crews launching from Oregon Inlet or Hatteras should verify {link}.'),

    ('/species/gray-rockfish/', '/species/albacore/', 'albacore tuna guide',
     'Offshore Pacific anglers running past nearshore reefs in late summer also consult the {link}.'),
    ('/species/gray-rockfish/', '/environments/rocky-shores-kelp/', 'rocky shores and kelp guide',
     'Nearshore rockfish habitat, kelp beds, and snag-resistant rigging are covered in the {link}.'),

    ('/fishing-licenses/au-western-australia/', '/species/indo-pacific-sailfish/', 'Indo-Pacific sailfish guide',
     'Bluewater anglers heading north from Exmouth or Broome often pair reef days with the {link}.'),
    ('/fishing-licenses/au-western-australia/', '/environments/surf-beaches/', 'surf and beach fishing guide',
     'Reading gutters, rips, and shore breaks along open beaches is detailed in the {link}.'),

    ('/fishing-licenses/gb-england-and-wales/', '/species/atlantic-salmon/', 'Atlantic salmon guide',
     'Migratory river anglers planning salmon rod licences can also review the {link}.'),
    ('/fishing-licenses/gb-england-and-wales/', '/trip-types/bank-wading/', 'bank and wading trip guide',
     'Foot-access river and stillwater planning is covered in the {link}.'),
    ('/fishing-licenses/gb-england-and-wales/', '/guides/fishing-waders-buying-guide/', 'fishing waders buying guide',
     'Choosing breathable waders and safe soles for slick river stones is explained in the {link}.'),
    ('/fishing-licenses/gb-england-and-wales/', '/guides/fly-tying-for-beginners/', 'fly tying for beginners guide',
     'Anglers matching river hatches on trout streams can start with the {link}.'),

    ('/fishing-licenses/ca-ontario/', '/species/walleye/', 'walleye guide',
     'Most northern Ontario shield lakes center on twilight structure fishing detailed in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/species/smallmouth-bass/', 'smallmouth bass guide',
     'Rocky points and boulder flats across Ontario warm-water lakes are covered in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/species/muskellunge/', 'muskellunge guide',
     'Figure-eight boatside tactics and heavy tackle for shield-lake apex fish live in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/species/brook-trout/', 'brook trout guide',
     'Cold tributary streams and remote northern lakes hold native char described in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/species/black-crappie/', 'black crappie guide',
     'Spring brush and weed-edge panfish action across southern Ontario bays is covered in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/environments/great-lakes/', 'Great Lakes fishing guide',
     'Big-water wind awareness and nearshore structure across shared basins are detailed in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/environments/lakes-reservoirs/', 'lakes and reservoirs guide',
     'Thermocline, weedline, and basin-structure tactics for inland lakes live in the {link}.'),
    ('/fishing-licenses/ca-ontario/', '/fishing-licenses/us-michigan/', 'Michigan fishing licence rules',
     'Anglers fishing the US side of Huron, Superior, or Erie should review {link}.'),
    ('/fishing-licenses/ca-ontario/', '/fishing-licenses/us-minnesota/', 'Minnesota fishing licence rules',
     'Border-water anglers crossing near Rainy Lake or Lake of the Woods should check {link}.'),
    ('/fishing-licenses/ca-ontario/', '/fishing-licenses/us-wisconsin/', 'Wisconsin fishing licence rules',
     'Anglers continuing south along Lake Michigan or Superior should check {link}.'),
    ('/fishing-licenses/ca-ontario/', '/fishing-licenses/us-pennsylvania/', 'Pennsylvania fishing licence rules',
     'Lake Erie shoreline and tributary anglers on the US side should confirm {link}.'),
    ('/fishing-licenses/ca-ontario/', '/north-america/canada/manitoba/clear-lake-riding-mountain-area-coldwater-lake-fishing/', 'Clear Lake Manitoba coldwater fishing guide',
     'Anglers heading west into Manitoba shield and parkland waters can compare the {link}.'),

    ('/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/',
     '/north-america/united-states/maine/moosehead-lake-coldwater-lake-fishing/', 'Moosehead Lake fishing guide',
     'Anglers continuing upstream into Maine coldwater lakes can review the {link}.'),
    ('/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/',
     '/north-america/united-states/maine/rangeley-lake-coldwater-lake-fishing/', 'Rangeley Lake fishing guide',
     'Western Maine trout and landlocked salmon planners can also check the {link}.'),

    # --- /species/ hub -> in-text editorial links for ALL remaining zero-impression kept species ---
    ('/species/', '/species/albacore/', 'albacore',
     'Offshore temperate-water anglers chasing longfin tuna can read the {link} guide.'),
    ('/species/', '/species/arctic-char/', 'Arctic char',
     'Cold northern rivers and lakes support migratory and landlocked {link}.'),
    ('/species/', '/species/arctic-grayling/', 'Arctic grayling',
     'Clear sub-Arctic streams offer dry-fly sight fishing for {link}.'),
    ('/species/', '/species/atlantic-sailfish/', 'Atlantic sailfish',
     'Warm Gulf Stream edges and winter cold fronts concentrate {link}.'),
    ('/species/', '/species/atlantic-salmon/', 'Atlantic salmon',
     'North Atlantic river anglers plan runs and catch-and-release seasons with our {link} profile.'),
    ('/species/', '/species/atlantic-spanish-mackerel/', 'Atlantic Spanish mackerel',
     'Nearshore beaches, piers, and bait balls along the East Coast draw fast schools of {link}.'),
    ('/species/', '/species/bigeye-tuna/', 'bigeye tuna',
     'Deep canyon drop-offs and twilight trolling windows produce {link}.'),
    ('/species/', '/species/black-crappie/', 'black crappie',
     'Clear weed beds and submerged timber in spring hold schooling {link}.'),
    ('/species/', '/species/blue-marlin/', 'blue marlin',
     'Deep offshore drop-offs and seamounts anchor bluewater trips for {link}.'),
    ('/species/', '/species/brook-trout/', 'brook trout',
     'Headwater mountain streams and cold northern ponds remain the stronghold for native {link}.'),
    ('/species/', '/species/burbot/', 'burbot',
     'Winter ice anglers and deep coldwater fishers target nocturnal {link}.'),
    ('/species/', '/species/chinook-salmon/', 'Chinook salmon',
     'Major Pacific estuaries and tributary rivers host seasonal runs of {link}.'),
    ('/species/', '/species/cobia/', 'cobia',
     'Coastal buoys, reefs, and spring sight-casting flats attract migrating {link}.'),
    ('/species/', '/species/crevalle-jack/', 'crevalle jack',
     'Inshore channels, inlets, and beach troughs test heavy drag against roaming {link}.'),
    ('/species/', '/species/florida-pompano/', 'Florida pompano',
     'Sandy surf troughs and passes along the Southeast and Gulf coasts hold {link}.'),
    ('/species/', '/species/gag/', 'gag grouper',
     'Nearshore ledges, live-bottom reefs, and Gulf rock piles shelter {link}.'),
    ('/species/', '/species/goldfish/', 'goldfish',
     'Urban ponds and slow-moving backwaters sometimes produce feral {link}.'),
    ('/species/', '/species/great-barracuda/', 'great barracuda',
     'Tropical flats, wrecks, and reef drop-offs host ambush-hunting {link}.'),
    ('/species/', '/species/indo-pacific-sailfish/', 'Indo-Pacific sailfish',
     'Warm Indian and Pacific Ocean bluewater currents hold pelagic {link}.'),
    ('/species/', '/species/muskellunge/', 'muskellunge',
     'Northern weed edges, rocky reefs, and fall turnover windows produce trophy {link}.'),
    ('/species/', '/species/northern-red-snapper/', 'northern red snapper',
     'Offshore Gulf and South Atlantic reefs and wrecks anchor federal-season trips for {link}.'),
    ('/species/', '/species/permit/', 'permit',
     'Shallow coral flats and sandy ocean edges reward patient crab presentations for {link}.'),
    ('/species/', '/species/pink-salmon/', 'pink salmon',
     'Pacific coastal beaches and tidal rivers see heavy odd-year returns of {link}.'),
    ('/species/', '/species/red-grouper/', 'red grouper',
     'Hard-bottom Gulf reefs and limestone ledges hold bottom-foraging {link}.'),
    ('/species/', '/species/roosterfish/', 'roosterfish',
     'Eastern Pacific surf lines and rocky headlands offer sight casting for {link}.'),
    ('/species/', '/species/smallmouth-bass/', 'smallmouth bass',
     'Clear rocky rivers and cool northern lakes deliver acrobatic fights from {link}.'),
    ('/species/', '/species/southern-flounder/', 'southern flounder',
     'Tidal marsh drains and autumn inlet migrations concentrate ambush-feeding {link}.'),
    ('/species/', '/species/striped-bass/', 'striped bass',
     'Coastal surf, estuaries, and inland tailraces all hold seasonal {link}.'),
    ('/species/', '/species/wahoo/', 'wahoo',
     'High-speed trolling along steep offshore contours targets razor-toothed {link}.'),
    ('/species/', '/species/walleye/', 'walleye',
     'Low-light gravel bars, windblown points, and current seams hold schooling {link}.'),
    ('/species/', '/species/yellowtail-snapper/', 'yellowtail snapper',
     'Reef-edge chum slicks in the Florida Keys and Caribbean draw steady bites from {link}.'),

    # --- 2026-12-05: inbound links to the three licence pages that got official fee tables ---
    ('/fishing-licenses/', '/fishing-licenses/ca-british-columbia/', 'British Columbia fishing licence fee table',
     'British Columbia has a provincial freshwater licence and a federal tidal licence; the {link} shows both sets of fees and the salmon stamps.'),
    ('/fishing-licenses/', '/fishing-licenses/ca-ontario/', 'Ontario fishing licence fees by residency',
     'Ontario prices the Outdoors Card, sport licence and conservation licence in three residency groups; see the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-virginia/', 'Virginia fishing license fee table',
     'Virginia sells freshwater, saltwater and combined licenses; the {link} compares resident and non-resident prices.'),
    ('/species/chinook-salmon/', '/fishing-licenses/ca-british-columbia/', 'British Columbia fishing licence and salmon stamp fees',
     'To keep a Chinook in British Columbia you need a salmon stamp on the correct licence; check the {link} before the trip.'),
    ('/species/coho-salmon/', '/fishing-licenses/ca-british-columbia/', 'British Columbia tidal and freshwater licence fees',
     'Coho trips on the British Columbia coast need the federal tidal licence, and river trips need the provincial licence; the {link} lists both.'),
    ('/species/pacific-halibut/', '/fishing-licenses/ca-british-columbia/', 'British Columbia tidal waters licence fees',
     'Halibut anglers who visit British Columbia buy the federal tidal waters licence; see the {link} for the 1-day, 3-day, 5-day and annual prices.'),
    ('/species/walleye/', '/fishing-licenses/ca-ontario/', 'Ontario sport and conservation licence fees',
     'For a walleye trip to Ontario, compare the sport and the conservation licence in the {link}; the conservation licence has lower catch limits.'),
    ('/species/northern-pike/', '/fishing-licenses/ca-ontario/', 'Ontario fishing licence fee table',
     'Pike anglers who travel to Ontario need an Outdoors Card and a licence, or a 1-day sport licence; the {link} shows each price.'),
    ('/species/muskellunge/', '/fishing-licenses/ca-ontario/', 'Ontario fishing licence fees for visitors',
     'Ontario is a main muskellunge destination; visitors can check the {link} before they book.'),
    ('/species/red-drum/', '/fishing-licenses/us-virginia/', 'Virginia saltwater fishing license fees',
     'Red drum anglers in the Virginia part of Chesapeake Bay need saltwater coverage; the {link} lists the 10-day and annual prices.'),
    ('/species/brook-trout/', '/fishing-licenses/us-virginia/', 'Virginia freshwater and stocked trout license fees',
     'Virginia has a separate license for designated stocked trout waters; the {link} shows what it adds to the freshwater license.'),
    # --- 2026-12-05 AM site run: inbound links to strengthened NY, LA, and OH licence pages ---
    ('/fishing-licenses/', '/fishing-licenses/us-new-york/', 'New York fishing license fees and marine registry',
     'New York splits freshwater licenses from its free Recreational Marine Fishing Registry; the {link} compares resident, visitor, senior, and border-water rules.'),
    ('/species/striped-bass/', '/fishing-licenses/us-new-york/', 'New York saltwater marine registry and Hudson River rules',
     'Targeting striped bass in Long Island Sound or the tidal Hudson River requires New York’s free marine registry; see the {link}.'),
    ('/species/bluefish/', '/fishing-licenses/us-new-york/', 'New York marine fishing registry requirements',
     'Surf and boat anglers chasing bluefish in New York marine waters can verify the free registry and charter exemptions in the {link}.'),
    ('/species/brook-trout/', '/fishing-licenses/us-new-york/', 'New York freshwater fishing license fees',
     'Adirondack pond and Catskill stream trout trips require a freshwater permit for anglers 16 and older; check the {link} for 1-day, 7-day, and annual rates.'),
    ('/fishing-licenses/', '/fishing-licenses/us-louisiana/', 'Louisiana Basic, Saltwater, and Charter license fees',
     'Louisiana pairs a Basic Fishing License with a Saltwater add-on south of the saltwater line, plus 3-day charter permits; see the {link}.'),
    ('/species/red-drum/', '/fishing-licenses/us-louisiana/', 'Louisiana redfish saltwater and charter license fees',
     'Marsh anglers chasing red drum in south Louisiana need both Basic and Saltwater licenses unless covered by a 3-day charter pass; compare costs in the {link}.'),
    ('/species/spotted-seatrout/', '/fishing-licenses/us-louisiana/', 'Louisiana saltwater fishing license fees and saltwater line',
     'Coastal speckled trout trips south of Louisiana’s saltwater line follow separate Basic, Saltwater, and 3-day charter rates listed in the {link}.'),
    ('/species/black-drum/', '/fishing-licenses/us-louisiana/', 'Louisiana fishing license and saltwater permit guide',
     'Gulf coast and marsh anglers targeting black drum in Louisiana can check 5-day visitor, charter passenger, and youth exemptions in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-ohio/', 'Ohio fishing license fees and Lake Erie rules',
     'Ohio offers a 1-day upgrade credit toward an annual license and restricts Free Fishing Days to Ohio residents; see the {link}.'),
    ('/species/walleye/', '/fishing-licenses/us-ohio/', 'Ohio Lake Erie fishing license fees',
     'Lake Erie walleye visitors can compare 1-day, 3-day, and annual non-resident permits plus the 1-day upgrade rule in the {link}.'),
    ('/species/yellow-perch/', '/fishing-licenses/us-ohio/', 'Ohio fishing license prices and exemptions',
     'Anglers heading to Lake Erie for yellow perch need an individual license at age 16 and older; check current rates in the {link}.'),
    ('/species/smallmouth-bass/', '/fishing-licenses/us-ohio/', 'Ohio resident and visitor fishing license fees',
     'Reef and river smallmouth anglers in Ohio can review annual, 3-day visitor, and senior 65+ rates in the {link}.'),
    # --- 2026-12-05 PM site run: inbound links to strengthened KS, ME, and MD licence pages ---
    ('/fishing-licenses/', '/fishing-licenses/us-kansas/', 'Kansas fishing license fees, agent charges, and trout permits',
     'Kansas adds $2.50 in mandatory agent and transaction fees to base license prices and requires winter trout permits; compare totals in the {link}.'),
    ('/species/channel-catfish/', '/fishing-licenses/us-kansas/', 'Kansas fishing license and Three-Pole Permit fees',
     'Reservoir and river catfish anglers in Kansas can check base license rates, the Three-Pole Permit, and Missouri River reciprocity in the {link}.'),
    ('/species/black-crappie/', '/fishing-licenses/us-kansas/', 'Kansas resident and visitor fishing license prices',
     'Planning a spring crappie trip on Kansas reservoirs? Compare 1-day, 5-day, and 365-day visitor totals with fees in the {link}.'),
    ('/species/white-bass/', '/fishing-licenses/us-kansas/', 'Kansas fishing license rules and Missouri River boundary waters',
     'Anglers chasing spring white bass runs across Kansas lakes or the Missouri River border can confirm age exemptions and permit costs in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-maine/', 'Maine 2026 inland license fees, lifetime tables, and saltwater registry',
     'Maine splits inland licenses from its $1 DMR saltwater registry and offers a $17 upgrade from a 15-day visitor license to a full season; see the {link}.'),
    ('/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', '/fishing-licenses/us-maine/', 'Maine inland fishing license fees and visitor durations',
     'Before wading or floating Maine rivers, compare 1-day, 3-day, 7-day, 15-day, and season visitor permits in the {link}.'),
    ('/species/brook-trout/', '/fishing-licenses/us-maine/', 'Maine freshwater fishing license fees and border-water rules',
     'Native brook trout trips to Maine ponds and northern rivers require an inland license at age 16 and older; check 2026 prices in the {link}.'),
    ('/species/atlantic-salmon/', '/fishing-licenses/us-maine/', 'Maine fishing license and DMR saltwater registry rules',
     'Anglers fishing Maine inland and coastal waters can confirm non-lifetime freshwater exemptions and the $1 DMR saltwater registry in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-maryland/', 'Maryland 2026 freshwater, Chesapeake Bay, trout, and crabbing fees',
     'Maryland raised non-tidal and trout stamp fees for 2026, separates Chesapeake Bay saltwater permits, and sets Wednesday crabbing rules; see the {link}.'),
    ('/species/striped-bass/', '/fishing-licenses/us-maryland/', 'Maryland Chesapeake Bay and Potomac saltwater license fees',
     'Rockfish anglers on Chesapeake Bay or the tidal Potomac can verify Bay & Coastal fees, charter exemptions, and free Saltwater Angler Registration in the {link}.'),
    ('/species/blue-catfish/', '/fishing-licenses/us-maryland/', 'Maryland tidal and non-tidal fishing license fees',
     'Targeting invasive blue catfish in Chesapeake Bay tributaries or the Potomac follows the tidal vs non-tidal permit split in the {link}.'),
    ('/species/smallmouth-bass/', '/fishing-licenses/us-maryland/', 'Maryland non-tidal fishing license fees and Potomac reciprocity',
     'Upper Potomac river smallmouth anglers can check Maryland 2026 non-tidal reciprocal fees and Virginia or West Virginia bank reciprocity in the {link}.'),
    # --- /fishing-licenses/ hub -> in-text editorial links for ALL 30 zero-impression US states + federal ---
    ('/fishing-licenses/', '/fishing-licenses/us-california/', 'California fishing licence guide',
     'Freshwater and Pacific coast anglers can check CDFW licence fees and ocean add-ons in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-florida/', 'Florida fishing licence guide',
     'Resident and visitor freshwater, saltwater, and reef-fish permits are broken down in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-texas/', 'Texas fishing licence guide',
     'TPWD freshwater, saltwater, and all-water package options are listed in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-alaska/', 'Alaska fishing licence guide',
     'Non-resident day permits and king salmon stamps are covered in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-washington/', 'Washington fishing licence guide',
     'Puget Sound, Columbia River, and freshwater combo permits are summarized in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-michigan/', 'Michigan fishing licence guide',
     'Great Lakes and inland all-species permits are outlined in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-minnesota/', 'Minnesota fishing licence guide',
     'Walleye, trout-stamp, and ice-season licence rules appear in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-colorado/', 'Colorado fishing licence guide',
     'Tailwater and alpine lake permits plus habitat stamp rules are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-north-carolina/', 'North Carolina fishing licence guide',
     'Inland freshwater and Coastal Recreational Fishing Licence options are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-oregon/', 'Oregon fishing licence guide',
     'ODFW angling licences, harvest tags, and Columbia Basin endorsements are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-pennsylvania/', 'Pennsylvania fishing licence guide',
     'Trout permits and Lake Erie combo requirements are listed in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-georgia/', 'Georgia fishing licence guide',
     'Freshwater, trout, and saltwater information permits are covered in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-illinois/', 'Illinois fishing licence guide',
     'Inland lake and Lake Michigan salmon stamp rules appear in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-new-jersey/', 'New Jersey fishing licence guide',
     'Freshwater permits, trout stamps, and saltwater registry rules are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-arizona/', 'Arizona fishing licence guide',
     'Desert reservoir and Rim-country trout permits are listed in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-tennessee/', 'Tennessee fishing licence guide',
     'Tailwater trout and TVA reservoir permits are detailed in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-indiana/', 'Indiana fishing licence guide',
     'Inland lakes and Lake Michigan trout-salmon stamp details are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-missouri/', 'Missouri fishing licence guide',
     'Ozark stream trout permits and reservoir licences are listed in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-wisconsin/', 'Wisconsin fishing licence guide',
     'Inland, Great Lakes, and trout stamp permits are summarized in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-alabama/', 'Alabama fishing licence guide',
     'Freshwater reservoir and Gulf saltwater licence details appear in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-connecticut/', 'Connecticut fishing licence guide',
     'Long Island Sound marine and inland permits are covered in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-utah/', 'Utah fishing licence guide',
     'Blue-ribbon tailwater and reservoir permits are listed in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-iowa/', 'Iowa fishing licence guide',
     'Driftless trout fee and inland angling permits are summarized in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-mississippi/', 'Mississippi fishing licence guide',
     'Freshwater crappie lakes and Gulf coast saltwater permits are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-idaho/', 'Idaho fishing licence guide',
     'Trout stream, steelhead, and salmon permit details appear in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-montana/', 'Montana fishing licence guide',
     'Conservation licences, AIS passes, and river angling permits are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-hawaii/', 'Hawaii fishing licence guide',
     'Freshwater game fishing permits and shoreline marine rules are in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-rhode-island/', 'Rhode Island fishing licence guide',
     'Saltwater licence and freshwater trout stamp rules appear in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-vermont/', 'Vermont fishing licence guide',
     'Lake Champlain and Green Mountain stream permits are covered in the {link}.'),
    ('/fishing-licenses/', '/fishing-licenses/us-federal/', 'US federal offshore permit guide',
     'Highly Migratory Species and federal EEZ vessel permits are outlined in the {link}.'),

    # --- /environments/ hub -> in-text editorial links for all 7 zero-impression kept waters ---
    ('/environments/', '/environments/great-lakes/', 'Great Lakes water guide',
     'Big-basin wind forecasts, pier edges, and tributary mouths are covered in the {link}.'),
    ('/environments/', '/environments/kayak-fishing/', 'kayak fishing water guide',
     'Launch selection, drift control, and compact rigging live in the {link}.'),
    ('/environments/', '/environments/lakes-reservoirs/', 'lakes and reservoirs guide',
     'Seasonal depth shifts, points, and submerged timber tactics are detailed in the {link}.'),
    ('/environments/', '/environments/rivers-streams/', 'rivers and streams guide',
     'Current seams, riffles, and pocket-water wading strategy appear in the {link}.'),
    ('/environments/', '/environments/rocky-shores-kelp/', 'rocky shores and kelp guide',
     'Swell safety, kelp-edge structure, and rockfish rigging live in the {link}.'),
    ('/environments/', '/environments/spring-fed/', 'spring-fed streams guide',
     'Clear-water stealth, drag-free drifts, and steady water temperatures are in the {link}.'),
    ('/environments/', '/environments/surf-beaches/', 'surf and beach fishing guide',
     'Reading troughs, sandbars, and tide stages from the sand is explained in the {link}.'),

    # --- /guides/ hub -> in-text editorial links for all 6 zero-impression kept guides ---
    ('/guides/', '/guides/fishing-waders-buying-guide/', 'fishing waders buying guide',
     'Compare stockingfoot versus bootfoot builds, layering room, and sole grip in our {link}.'),
    ('/guides/', '/guides/fishing-gear-you-already-own/', 'fishing gear you already own checklist',
     'Avoid buying duplicate tackle before your next trip with the {link}.'),
    ('/guides/', '/guides/fly-tying-for-beginners/', 'fly tying for beginners guide',
     'Learn core tools, thread control, and first patterns in the {link}.'),
    ('/guides/', '/guides/fly-tying-kit-buying-guide/', 'fly tying kit buying guide',
     'Compare starter vises, bobbins, and material assortments in the {link}.'),
    ('/guides/', '/guides/first-five-flies-to-tie/', 'first five flies to tie guide',
     'Build confidence on the vise with durable trout patterns in the {link}.'),
    ('/guides/', '/guides/how-to-tie-a-san-juan-worm/', 'how to tie a San Juan Worm guide',
     'Walk through hook choice, chenille sizing, and thread wraps in the {link}.'),

    # --- /trip-types/ hub -> in-text editorial links for zero-impression kept trip types ---
    ('/trip-types/', '/trip-types/bank-wading/', 'bank and wading trips',
     'Shoreline anglers fishing without a boat can start with {link}.'),
    ('/trip-types/', '/trip-types/sight-fishing/', 'sight-fishing trips',
     'Clear-water flats and shallow-river anglers hunting visible fish can read {link}.'),

    # --- /north-america/ & /trips/ hubs -> in-text editorial links for all 8 zero-impression kept NA trips ---
    ('/north-america/united-states/', '/north-america/united-states/california/lake-shasta-lake-and-reservoir-bass/', 'Lake Shasta bass and trout guide',
     'Northern California reservoir anglers can check shoreline access and seasonal depths in the {link}.'),
    ('/north-america/united-states/', '/north-america/united-states/georgia/lake-lanier-lake-and-reservoir-bass/', 'Lake Lanier striper and bass guide',
     'North Georgia anglers planning striped bass or spotted bass days can use the {link}.'),
    ('/north-america/united-states/', '/north-america/united-states/maine/moosehead-lake-coldwater-lake-fishing/', 'Moosehead Lake coldwater fishing guide',
     'Maine lake trout, brook trout, and salmon planning is covered in the {link}.'),
    ('/north-america/united-states/', '/north-america/united-states/maine/rangeley-lake-coldwater-lake-fishing/', 'Rangeley Lake coldwater fishing guide',
     'Western Maine boat launches and seasonal coldwater windows are in the {link}.'),
    ('/north-america/united-states/', '/north-america/united-states/nevada/lake-mead-nevada-base-lake-and-reservoir-bass/', 'Lake Mead striped bass and bass guide',
     'Southwest desert reservoir launch and season notes live in the {link}.'),
    ('/north-america/united-states/', '/north-america/united-states/oklahoma/grand-lake-o-the-cherokees-lake-and-reservoir-bass/', 'Grand Lake O\' the Cherokees bass guide',
     'Northeastern Oklahoma access points and bass structure appear in the {link}.'),
    ('/north-america/united-states/', '/north-america/united-states/utah/weber-river-river-trout-and-grayling/', 'Weber River trout fishing guide',
     'Utah public-access corridor and water-level notes are detailed in the {link}.'),
    ('/north-america/canada/', '/north-america/canada/manitoba/clear-lake-riding-mountain-area-coldwater-lake-fishing/', 'Clear Lake Manitoba coldwater guide',
     'Riding Mountain coldwater lake planning and target species are covered in the {link}.'),
    ('/trips/', '/north-america/united-states/', 'United States fishing trips',
     'Browse US lakes, rivers, and coastal waters state by state through {link}.'),
    ('/tides/', '/tools/tides/', 'interactive tide chart tool',
     'Look up live local high and low tides for any coastal water in the {link}.'),

    # --- Deep recovery 2026-12-05: top 20 impression pages -> all 30 position 8-30 pages ---
    ('/fishing-licenses/ca-british-columbia/', '/fishing-licenses/ca-yukon/', 'Yukon fishing licence fees and salmon card rules',
     'Anglers driving north from British Columbia can check {link} before crossing into northern rivers.'),
    ('/fishing-licenses/ca-british-columbia/', '/tools/fishing-calendar/', '2026–2027 lunar fishing calendar',
     'Check spring and neap tidal dates for coastal Pacific trips in the {link}.'),
    ('/fishing-licenses/ca-british-columbia/', '/species/gray-rockfish/', 'kuromenuke (gray rockfish) guide',
     'North Pacific bottom-fishing anglers comparing Sebastes species can review the {link}.'),

    ('/fishing-licenses/ca-ontario/', '/fishing-licenses/ca-yukon/', 'Yukon non-resident fishing licence guide',
     'Canadian anglers planning a northern territory trip can compare {link} alongside provincial rules.'),
    ('/fishing-licenses/ca-ontario/', '/species/pumpkinseed/', 'pumpkinseed sunfish ID and habitat guide',
     'Shallow weed bays across Ontario lakes also hold panfish covered in our {link}.'),
    ('/fishing-licenses/ca-ontario/', '/north-america/united-states/south-dakota/waubay-lake-ice-fishing/', 'Waubay Lake South Dakota ice fishing guide',
     'Winter anglers comparing northern ice-fishing destinations can check our {link}.'),

    ('/trip-types/buoy-10-salmon/', '/tools/fishing-calendar/', 'lunar fishing calendar for spring and neap tides',
     'Plan Columbia River estuary tide exchanges around new and full moons with the {link}.'),
    ('/trip-types/buoy-10-salmon/', '/fishing-licenses/ca-yukon/', 'Yukon salmon catch card and visitor licence rules',
     'Pacific salmon anglers planning northern Canadian trips can verify {link}.'),
    ('/trip-types/buoy-10-salmon/', '/species/gray-rockfish/', 'gray rockfish (kuromenuke) species guide',
     'North Pacific anglers identifying coastal Sebastes rockfish can check the {link}.'),

    ('/species/shoal-bass/', '/species/pumpkinseed/', 'pumpkinseed sunfish identification guide',
     'Both species belong to the North American sunfish family; compare shallow panfish marks in the {link}.'),
    ('/species/shoal-bass/', '/species/rainbow-bass/', 'rainbow bass (guapote) identification guide',
     'Anglers researching warm-water predatory bass across the Americas can also check the {link}.'),
    ('/species/shoal-bass/', '/north-america/united-states/south-dakota/waubay-lake-ice-fishing/', 'Waubay Lake winter panfish and pike guide',
     'For northern seasonal freshwater fishing planning, see our {link}.'),

    ('/fishing-licenses/nz-fish-and-game/', '/trips/eglinton-river/', 'Eglinton River Fiordland trout fishing guide',
     'Plan a Southland valley trout day along Milford Road with the {link}.'),
    ('/fishing-licenses/nz-fish-and-game/', '/fishing-licenses/at-austria/', 'Austria provincial fishing guest card rules',
     'Travelling trout anglers comparing European alpine river permits can check {link}.'),
    ('/fishing-licenses/nz-fish-and-game/', '/fishing-licenses/ch-switzerland/', 'Switzerland cantonal fishing permit fees',
     'For alpine lake and river day permits in Europe, review {link}.'),

    ('/species/mahi-mahi/', '/species/swordfish/', 'swordfish size limits and ocean stock guide',
     'Offshore canyon crews trolling bluewater edges also target deep billfish covered in the {link}.'),
    ('/species/mahi-mahi/', '/species/atlantic-white-marlin/', 'Atlantic white marlin ID and 66-inch NOAA limit',
     'Atlantic offshore anglers fishing weedlines and canyon drops can verify billfish rules in the {link}.'),
    ('/species/mahi-mahi/', '/fishing-licenses/jm-national/', 'Jamaica fishing licence and IrieFINS registration',
     'Caribbean offshore visitors running out for dorado should confirm {link}.'),

    ('/fishing-licenses/ph/', '/fishing-licenses/th/', 'Thailand sea and park fishing rules',
     'Travelling anglers continuing around Southeast Asia can compare {link}.'),
    ('/fishing-licenses/ph/', '/fishing-licenses/my/', 'Malaysia eRekreasi and boat fishing rules',
     'For neighbouring coastal trips in Borneo and Peninsular Malaysia, check {link}.'),
    ('/fishing-licenses/ph/', '/fishing-licenses/jp/', 'Japan shore rules and river yugyoken tickets',
     'East Asia visitors comparing coastal and river rules can review {link}.'),
    ('/fishing-licenses/ph/', '/fishing-licenses/kr/', 'South Korea fishing venue and boat laws',
     'Before boarding a coastal charter in Northeast Asia, check {link}.'),

    ('/fishing-licenses/au-western-australia/', '/species/copper-shark/', 'copper shark (bronze whaler) ID and WA size rules',
     'Western Australian shark anglers must verify the 700 mm interdorsal limit in the {link}.'),
    ('/fishing-licenses/au-western-australia/', '/species/gummy-shark/', 'gummy shark 45 cm limit and measurement guide',
     'Southern coast anglers comparing Australian houndshark limits can check the {link}.'),
    ('/fishing-licenses/au-western-australia/', '/species/bull-shark/', 'bull shark coastal and river habitat guide',
     'Northern estuary and river anglers can review identification and safety facts in the {link}.'),

    ('/species/barramundi/', '/species/bull-shark/', 'bull shark habitat and identification guide',
     'Tropical river mouths and tidal estuaries that hold barramundi also share waters covered in the {link}.'),
    ('/species/barramundi/', '/fishing-licenses/th/', 'Thailand fishing licence and sanctuary rules',
     'Anglers planning barramundi or coastal trips in Southeast Asia can check {link}.'),
    ('/species/barramundi/', '/fishing-licenses/my/', 'Malaysia fishing licence and boat rules',
     'For estuary and coastal fishing access across Malaysia, review {link}.'),

    ('/fishing-licenses/us-virginia/', '/species/atlantic-white-marlin/', 'Atlantic white marlin 66-inch NOAA limit',
     'Offshore Virginia canyon crews targeting billfish should check the {link}.'),
    ('/fishing-licenses/us-virginia/', '/species/black-drum/', 'black drum identification and slot limit guide',
     'Chesapeake Bay and coastal surf anglers targeting spring drum runs can review the {link}.'),
    ('/fishing-licenses/us-virginia/', '/species/swordfish/', 'swordfish NOAA minimum size and HMS rules',
     'Crews running offshore from Virginia inlets for swordfish can check federal size and permit rules in the {link}.'),

    ('/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', '/trips/eglinton-river/', 'Eglinton River trout fishing guide',
     'River fly anglers comparing clear-water wading fisheries can also explore the {link}.'),
    ('/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', '/species/pumpkinseed/', 'pumpkinseed sunfish ID and habitat guide',
     'Quiet backwaters and vegetated ponds across Maine also hold panfish covered in the {link}.'),
    ('/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', '/fishing-licenses/ca-yukon/', 'Yukon non-resident fishing licence rules',
     'Anglers planning northern Canadian river trips after New England seasons can check {link}.'),

    ('/fishing-licenses/au-victoria/', '/species/gummy-shark/', 'gummy shark Victoria 45 cm limit and bag rules',
     'Confirm the partial-length measurement and two-fish bag limit in our {link}.'),
    ('/fishing-licenses/au-tasmania/', '/species/gummy-shark/', 'gummy shark Tasmania size and bag limits',
     'For a shark trip, check the 75 cm whole-length rule and the two-fish combined bag in our {link}.'),
    ('/fishing-licenses/au-victoria/', '/species/copper-shark/', 'copper shark (bronze whaler) ID and state rules',
     'Coastal anglers distinguishing whaler sharks across southern Australia can check the {link}.'),
    ('/fishing-licenses/au-victoria/', '/tools/fishing-calendar/', 'lunar fishing calendar for spring and neap tides',
     'Check upcoming full and new moon spring tides before planning bay sessions with the {link}.'),

    ('/fishing-licenses/br-national/', '/species/argentine-hake/', 'Argentine hake Southwest Atlantic guide',
     'Offshore anglers exploring South Atlantic shelf species from southern Brazil southwards can read the {link}.'),
    ('/fishing-licenses/br-national/', '/species/bull-shark/', 'bull shark river and coastal habitat guide',
     'Warm Atlantic river mouths and coastal waters in South America hold sharks covered in the {link}.'),
    ('/fishing-licenses/br-national/', '/species/atlantic-white-marlin/', 'Atlantic white marlin ID and range guide',
     'Bluewater anglers heading offshore in the Atlantic can compare billfish marks in the {link}.'),

    ('/fishing-licenses/us-kansas/', '/north-america/united-states/south-dakota/waubay-lake-ice-fishing/', 'Waubay Lake South Dakota ice fishing guide',
     'Plains anglers travelling north for winter crappie, perch, and pike can review the {link}.'),
    ('/fishing-licenses/us-kansas/', '/species/pumpkinseed/', 'pumpkinseed sunfish ID and bluegill comparison',
     'Freshwater pond and lake anglers distinguishing sunfish species can check the {link}.'),
    ('/fishing-licenses/us-kansas/', '/tools/fishing-calendar/', '2026–2027 fishing calendar and sunrise lookup',
     'Check moon phases, then add your reservoir to see its sunrise and sunset times in the {link}.'),

    ('/fishing-licenses/mz/', '/fishing-licenses/tz/', 'Tanzania mainland beach and park fishing rules',
     'East African coastal anglers continuing north can compare {link}.'),
    ('/fishing-licenses/mz/', '/fishing-licenses/mu/', 'Mauritius sport fishing and boat licence rules',
     'Indian Ocean island anglers planning offshore trips can review {link}.'),
    ('/fishing-licenses/mz/', '/fishing-licenses/tn/', 'Tunisia shore and boat fishing licence rules',
     'Anglers comparing other African coastal licence systems can check {link}.'),
    ('/fishing-licenses/mz/', '/fishing-licenses/na/', 'Namibia marine and inland fishing permit rules',
     'For Southern Africa surf and river permit checks, see {link}.'),

    ('/fishing-licenses/za/', '/fishing-licenses/na/', 'Namibia marine fishing permit and bait rules',
     'Southern Africa surf anglers heading up the Atlantic coast should check {link}.'),
    ('/fishing-licenses/za/', '/fishing-licenses/tz/', 'Tanzania fishing licence and charter rules',
     'Indian Ocean coastal travellers continuing up East Africa can review {link}.'),
    ('/fishing-licenses/za/', '/species/copper-shark/', 'copper shark (bronze whaler) identification guide',
     'Surf and boat anglers targeting bronzies along southern coasts can check the {link}.'),

    ('/fishing-licenses/us-west-virginia/', '/species/pumpkinseed/', 'pumpkinseed sunfish identification guide',
     'Clear farm ponds, reservoirs, and slow creeks also hold colourful sunfish covered in the {link}.'),
    ('/fishing-licenses/us-west-virginia/', '/fishing-licenses/at-austria/', 'Austria provincial fishing guest card guide',
     'Anglers comparing state-by-state freshwater licensing with European river systems can see {link}.'),
    ('/fishing-licenses/us-west-virginia/', '/fishing-licenses/ch-switzerland/', 'Switzerland cantonal fishing permit guide',
     'For another regional freshwater permit system in mountain waters, check {link}.'),

    ('/species/giant-trevally/', '/fishing-licenses/ph/', 'Philippines recreational fishing rules',
     'Reef anglers travelling to Southeast Asian archipelagos should confirm {link}.'),
    ('/species/giant-trevally/', '/fishing-licenses/mu/', 'Mauritius sport fishing licence rules',
     'Indian Ocean reef and bluewater visitors can check {link}.'),
    ('/species/giant-trevally/', '/fishing-licenses/th/', 'Thailand sea and marine park fishing rules',
     'Before casting near Andaman or Gulf islands, verify {link}.'),
    ('/species/giant-trevally/', '/fishing-licenses/my/', 'Malaysia eRekreasi registration and boat rules',
     'Coastal anglers fishing Malaysian reefs and islands can review {link}.'),

    ('/species/gummy-shark/', '/species/copper-shark/', 'copper shark (bronze whaler) ID and limits',
     'Southern Australian anglers encountering larger whaler sharks should compare the {link}.'),
    ('/species/gummy-shark/', '/species/bull-shark/', 'bull shark identification and range guide',
     'Compare blunt-toothed houndsharks against heavy coastal predators in the {link}.'),
    ('/species/gummy-shark/', '/tools/fishing-calendar/', 'lunar fishing calendar for coastal spring tides',
     'Plan tidal current strength around new and full moons using the {link}.'),

    ('/tools/fishing-calendar/', '/species/black-drum/', 'black drum slot limits and Spanish names',
     'Coastal anglers timing spring and neap tides for inlet fishing can check the {link}.'),
    ('/tools/fishing-calendar/', '/species/swordfish/', 'swordfish size limits and ocean stock guide',
     'Offshore night-fishing and deep-drop crews tracking lunar cycles can review the {link}.'),
    ('/tools/fishing-calendar/', '/fishing-licenses/bt/', 'Bhutan fishing permit fees and mandatory guide rules',
     'Because Bhutan closes fishing on auspicious Buddhist lunar dates, check {link} before booking.'),
    ('/tools/fishing-calendar/', '/trips/g-bhutan-manas-river-lodge/', 'Manas River Bhutan mahseer fly fishing guide',
     'Plan permitted expedition dates and single-barbless tackle with our {link}.'),
    # --- MAX SEO+GEO 2026-12-05 evening: in-text links to the rebuilt licence, trip and fish pages ---
    ('/fishing-licenses/us-maine/', '/fishing-licenses/us-new-hampshire/', 'New Hampshire fishing license fees',
     'Crossing the state line for a day on the water? Read the {link} before you go.'),
    ('/fishing-licenses/us-vermont/', '/fishing-licenses/us-new-hampshire/', 'New Hampshire fishing license guide',
     'Anglers who fish both banks of the Connecticut River valley can compare the {link}.'),
    ('/fishing-licenses/us-massachusetts/', '/fishing-licenses/us-new-hampshire/', 'New Hampshire resident and non-resident license prices',
     'Heading north for trout or a day on the seacoast? Check the {link}.'),
    ('/species/brook-trout/', '/fishing-licenses/us-new-hampshire/', 'New Hampshire fishing license page',
     'For brook trout water in the White Mountains, start with the {link}.'),
    ('/fishing-licenses/us-north-carolina/', '/fishing-licenses/us-south-carolina/', 'South Carolina freshwater and saltwater license fees',
     'Fishing on both sides of the state line? Compare the {link}.'),
    ('/fishing-licenses/us-georgia/', '/fishing-licenses/us-south-carolina/', 'South Carolina out-of-state fishing license guide',
     'For a trip across the Savannah River, read the {link}.'),
    ('/species/red-drum/', '/fishing-licenses/us-south-carolina/', 'South Carolina saltwater fishing license rules',
     'Planning a redfish trip in the Lowcountry marsh? Check the {link} first.'),
    ('/trip-types/sight-fishing/', '/fishing-licenses/us-south-carolina/', 'South Carolina fishing license costs for visitors',
     'Before a flood-tide redfish trip, read the {link}.'),
    ('/fishing-licenses/us-virginia/', '/fishing-licenses/us-west-virginia/', 'West Virginia fishing license and stamp fees',
     'For mountain streams across the state line, check the {link}.'),
    ('/fishing-licenses/us-maryland/', '/fishing-licenses/us-west-virginia/', 'West Virginia out-of-state fishing license guide',
     'Anglers who fish the upper Potomac from both banks can compare the {link}.'),
    ('/fishing-licenses/us-ohio/', '/fishing-licenses/us-west-virginia/', 'West Virginia fishing license prices',
     'For a trip across the Ohio River, read the {link}.'),
    ('/species/smallmouth-bass/', '/fishing-licenses/us-west-virginia/', 'West Virginia license and trout stamp rules',
     'For a smallmouth float in West Virginia, check the {link} before you launch.'),
    ('/fishing-licenses/ca-ontario/', '/fishing-licenses/ca-manitoba/', 'Manitoba fishing licence fees by residency',
     'Driving west for pike or walleye? Compare the {link}.'),
    ('/species/northern-pike/', '/fishing-licenses/ca-manitoba/', 'Manitoba angling licence guide',
     'For a pike trip in Manitoba, read the {link} before you book.'),
    ('/species/walleye/', '/fishing-licenses/ca-manitoba/', 'Manitoba fishing licence prices and online purchase steps',
     'For walleye water north of the border, check the {link}.'),
    ('/trip-types/ontario-fly-in-fishing/', '/fishing-licenses/ca-manitoba/', 'Manitoba fishing licence page',
     'Comparing a fly-in trip one province west? Start with the {link}.'),
    ('/fishing-licenses/au-south-australia/', '/fishing-licenses/au-western-australia/', 'Western Australia recreational fishing licence fees',
     'Crossing the border to fish from a boat? Check the {link}.'),
    ('/fishing-licenses/au-victoria/', '/fishing-licenses/au-western-australia/', 'Western Australia fishing licence guide',
     'Western Australia has no general licence; it licenses six activities. Read the {link} before a trip west.'),
    ('/fishing-licenses/au-tasmania/', '/fishing-licenses/au-western-australia/', 'Western Australia boat fishing and rock lobster licence rules',
     'For a trip to the west coast, compare the {link}.'),
    ('/fishing-licenses/au-south-australia/', '/fishing-licenses/au-victoria/', 'Victoria recreational fishing licence costs',
     'Fishing east of the border? Read the {link}.'),
    ('/fishing-licenses/au-tasmania/', '/fishing-licenses/au-victoria/', 'Victoria fishing licence fees and exemptions',
     'Crossing Bass Strait with a rod? Check the {link}.'),
    ('/fishing-licenses/au-western-australia/', '/fishing-licenses/au-victoria/', 'Victoria fishing licence guide',
     'Victoria uses one licence for most fresh and salt water. Compare the {link}.'),
    ('/species/brook-trout/', '/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', 'upper Kennebec River trout fishing guide',
     'For a Maine river trip, read the {link} for seasons, rules and access.'),
    ('/species/atlantic-salmon/', '/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', 'upper Kennebec River fishing page',
     'Landlocked salmon are the same species in fresh water. See the {link} for a Maine river that holds them.'),
    ('/fishing-licenses/us-new-hampshire/', '/north-america/united-states/maine/kennebec-river-upper-reach-river-trout-and-grayling/', 'Kennebec River fishing guide',
     'Continuing north-east into Maine? Read the {link}.'),
    ('/fishing-licenses/us-michigan/', '/north-america/united-states/michigan/manistee-river-tippy-dam-reach-steelhead-and-anadromous-trout/', 'Manistee River steelhead guide below Tippy Dam',
     'For a river steelhead trip, read the {link} with its season and limit table.'),
    ('/species/chinook-salmon/', '/north-america/united-states/michigan/manistee-river-tippy-dam-reach-steelhead-and-anadromous-trout/', 'Manistee River fishing guide for the Tippy Dam reach',
     'For a Great Lakes river run, see the {link}.'),
    ('/species/coho-salmon/', '/north-america/united-states/michigan/manistee-river-tippy-dam-reach-steelhead-and-anadromous-trout/', 'Tippy Dam reach of the Manistee River',
     'Lake Michigan fish also run its rivers. Read the guide to the {link}.'),
    ('/fishing-licenses/us-wisconsin/', '/north-america/united-states/michigan/manistee-river-tippy-dam-reach-steelhead-and-anadromous-trout/', 'Manistee River steelhead fishing page',
     'Looking across Lake Michigan for a river trip? Check the {link}.'),
    ('/species/atlantic-bonito/', '/species/little-tunny/', 'little tunny identification guide',
     'These two small tunas are often confused. Compare the marks in the {link}.'),
    ('/species/king-mackerel/', '/species/little-tunny/', 'little tunny (false albacore) guide',
     'The same coastal trips often meet a second fast fish. Read the {link}.'),
    ('/species/skipjack-tuna/', '/species/little-tunny/', 'little tunny ID marks and size',
     'Spots below the pectoral fin point to a different fish. Check the {link}.'),
    ('/species/blackfin-tuna/', '/species/little-tunny/', 'little tunny species page',
     'For the small tuna with wavy back markings, see the {link}.'),
    ('/fishing-licenses/us-minnesota/', '/trip-types/ice-fishing/', 'ice fishing trip guide',
     'Planning a first winter trip? Read the {link} for clothing layers and ice thickness guidance.'),
    ('/species/yellow-perch/', '/trip-types/ice-fishing/', 'ice fishing trips and what to wear',
     'Perch are a common winter target. See the guide to {link}.'),
    ('/north-america/united-states/south-dakota/waubay-lake-ice-fishing/', '/trip-types/ice-fishing/', 'ice fishing trip types',
     'New to hard water? Compare {link} before you choose a lake.'),
    ('/species/spotted-bass/', '/species/largemouth-bass/', 'largemouth bass guide',
     'Check the jaw line and the tongue to tell the two fish apart, then read the {link}.'),
    ('/species/bluegill/', '/species/largemouth-bass/', 'largemouth bass habitat and ID guide',
     'The same weedy shallows hold a bigger predator. Read the {link}.'),
    ('/species/smallmouth-bass/', '/species/largemouth-bass/', 'largemouth bass page',
     'For the bass of warm, weedy water, compare the {link}.'),
]

GRID_STYLE = (
    '<style>.recovery-hub-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));'
    'gap:.55rem 1.4rem;padding-left:1.25rem;margin:.75rem 0 1.25rem}.recovery-hub-grid a{display:inline-block;padding:.15rem 0}'
    '.recovery-notes p{margin:.55rem 0}</style>'
)


# MAX cycle 2 (2026-12-05): links between the rebuilt pages and the kept pages that name the same water, fish or rule.
import json as _json
from pathlib import Path as _Path
_MAX_ROWS = _json.loads((_Path(__file__).resolve().parents[1] / 'src/max-links.json').read_text())
CRAWL_LINKS += [tuple(row[:4]) for row in _MAX_ROWS]
# A row may hold a 5th field: the date the link was added (the source page takes it as its modified date).
LINK_DATES = {}
for _row in _MAX_ROWS:
    if len(_row) > 4:
        LINK_DATES[_row[0]] = max(LINK_DATES.get(_row[0], ''), _row[4])


def _existing_hrefs(body):
    return set(re.findall(r'href="(/[^"#?]*)"', body))


def _clean_title(page):
    return re.sub(r'\s*[|—]\s*Castward$', '', page['title']).strip()


def _append_section(page, section_html):
    page['body'] += section_html
    if 'recovery-hub-grid' not in page.get('atlasAssets', ''):
        page['atlasAssets'] = page.get('atlasAssets', '') + GRID_STYLE
    page['modified'] = max(page.get('modified', ''), RECOVERY_DATE)


def _is_kept(path, page, holds, origin):
    if page.get('redirectTo') or path in holds:
        return False
    if origin:
        return not page.get('noindex')
    if not page.get('noindex'):
        return True
    assessment = page.get('indexAssessment')
    if assessment:
        return assessment.get('reasons') == ['Production canonical origin is not configured']
    return False


def install(pages, holds=(), origin=''):
    """Ensure every hub lists its kept children and add in-text crawl links (max 1 link per paragraph)."""
    holds = set(holds)
    hub_links_added = 0
    in_text_links_added = 0
    modified_pages = set()

    # 1. Hub child completeness (only indexable, non-redirect children)
    hub_specs = [
        ('/trip-types/', 'All destination and species trip guides',
         lambda p: p.startswith('/trip-types/') and p != '/trip-types/'),
        ('/north-america/united-states/', 'US fishing trip guides by water',
         lambda p: p.startswith('/north-america/united-states/') and p.count('/') >= 5),
        ('/north-america/canada/', 'Canada fishing trip guides by water',
         lambda p: p.startswith('/north-america/canada/') and p.count('/') >= 5),
        ('/continents/', 'Regional fishing guides',
         lambda p: p.startswith('/continents/') and p != '/continents/'),
        ('/north-america/', 'United States and Canada trip hubs',
         lambda p: p in ('/north-america/united-states/', '/north-america/canada/')),
    ]

    for hub, heading, pred in hub_specs:
        if hub not in pages or not _is_kept(hub, pages[hub], holds, origin):
            continue
        existing = _existing_hrefs(pages[hub]['body'])
        missing = sorted(
            p for p, page in pages.items()
            if pred(p) and _is_kept(p, page, holds, origin) and p not in existing
        )
        if not missing:
            continue
        items = ''.join(
            '<li><a href="' + escape(p, quote=True) + '">' + escape(_clean_title(pages[p])) + '</a></li>'
            for p in missing
        )
        block = (
            '<section class="wrap prose-block" data-recovery-hub-children>'
            '<h2>' + escape(heading) + '</h2>'
            '<ul class="recovery-hub-grid">' + items + '</ul>'
            '</section>'
        )
        _append_section(pages[hub], block)
        hub_links_added += len(missing)
        modified_pages.add(hub)

    # 2. In-text contextual crawl links (strictly 1 new link per paragraph)
    by_source = defaultdict(list)
    for src, tgt, label, tmpl in CRAWL_LINKS:
        assert src in pages and _is_kept(src, pages[src], holds, origin), f'Bad source: {src}'
        assert tgt in pages and _is_kept(tgt, pages[tgt], holds, origin), f'Bad target: {tgt}'
        assert '{link}' in tmpl and tmpl.count('{link}') == 1, f'Template must hold 1 link: {tmpl}'
        by_source[src].append((tgt, label, tmpl))

    for src, entries in by_source.items():
        if src == '/':
            continue
        paras = []
        seen_t = set()
        for tgt, label, tmpl in entries:
            if tgt in seen_t:
                continue
            seen_t.add(tgt)
            anchor = '<a href="' + escape(tgt, quote=True) + '">' + escape(label) + '</a>'
            sentence = tmpl.format(link=anchor)
            assert sentence.count('<a href=') == 1, f'Max 1 link per paragraph violated on {src} -> {tgt}'
            paras.append('<p>' + sentence + '</p>')
            in_text_links_added += 1
        if paras:
            heading = 'Related guides and planning links' if src != '/' else 'Direct guides and planning tools'
            block = (
                '<section class="wrap prose-block recovery-notes" data-recovery-crawl-links>'
                '<h2>' + escape(heading) + '</h2>'
                + ''.join(paras)
                + '</section>'
            )
            _append_section(pages[src], block)
            pages[src]['modified'] = max(pages[src].get('modified', ''), LINK_DATES.get(src, ''))
            modified_pages.add(src)

    return hub_links_added, in_text_links_added, len(modified_pages)
