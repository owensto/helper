"""Nearby licence pages for a jurisdiction page.

Anglers on a road trip cross state and provincial lines, and Google found several
licence pages only through the hub (au-victoria, au-western-australia: one inbound link).
NEIGHBOURS lists land neighbours (plus PEI's bridge and ferry links) within a country
first, then across the US-Canada border. Every pair is listed in both directions.
"""

_US = {
    'alabama': 'florida georgia mississippi tennessee',
    'arizona': 'california nevada utah new-mexico',
    'arkansas': 'louisiana mississippi missouri oklahoma tennessee texas',
    'california': 'arizona nevada oregon',
    'colorado': 'kansas nebraska new-mexico oklahoma utah wyoming',
    'connecticut': 'massachusetts new-york rhode-island',
    'delaware': 'maryland new-jersey pennsylvania',
    'florida': 'alabama georgia',
    'georgia': 'alabama florida north-carolina south-carolina tennessee',
    'idaho': 'montana nevada oregon utah washington wyoming',
    'illinois': 'indiana iowa kentucky missouri wisconsin',
    'indiana': 'illinois kentucky michigan ohio',
    'iowa': 'illinois minnesota missouri nebraska south-dakota wisconsin',
    'kansas': 'colorado missouri nebraska oklahoma',
    'kentucky': 'illinois indiana missouri ohio tennessee virginia west-virginia',
    'louisiana': 'arkansas mississippi texas',
    'maine': 'new-hampshire',
    'maryland': 'delaware pennsylvania virginia west-virginia',
    'massachusetts': 'connecticut new-hampshire new-york rhode-island vermont',
    'michigan': 'indiana ohio wisconsin',
    'minnesota': 'iowa north-dakota south-dakota wisconsin',
    'mississippi': 'alabama arkansas louisiana tennessee',
    'missouri': 'arkansas illinois iowa kansas kentucky nebraska oklahoma tennessee',
    'montana': 'idaho north-dakota south-dakota wyoming',
    'nebraska': 'colorado iowa kansas missouri south-dakota wyoming',
    'nevada': 'arizona california idaho oregon utah',
    'new-hampshire': 'maine massachusetts vermont',
    'new-jersey': 'delaware new-york pennsylvania',
    'new-mexico': 'arizona colorado oklahoma texas',
    'new-york': 'connecticut massachusetts new-jersey pennsylvania vermont',
    'north-carolina': 'georgia south-carolina tennessee virginia',
    'north-dakota': 'minnesota montana south-dakota',
    'ohio': 'indiana kentucky michigan pennsylvania west-virginia',
    'oklahoma': 'arkansas colorado kansas missouri new-mexico texas',
    'oregon': 'california idaho nevada washington',
    'pennsylvania': 'delaware maryland new-jersey new-york ohio west-virginia',
    'rhode-island': 'connecticut massachusetts',
    'south-carolina': 'georgia north-carolina',
    'south-dakota': 'iowa minnesota montana nebraska north-dakota wyoming',
    'tennessee': 'alabama arkansas georgia kentucky mississippi missouri north-carolina virginia',
    'texas': 'arkansas louisiana new-mexico oklahoma',
    'utah': 'arizona colorado idaho nevada wyoming',
    'vermont': 'massachusetts new-hampshire new-york',
    'virginia': 'kentucky maryland north-carolina tennessee west-virginia',
    'washington': 'idaho oregon',
    'west-virginia': 'kentucky maryland ohio pennsylvania virginia',
    'wisconsin': 'illinois iowa michigan minnesota',
    'wyoming': 'colorado idaho montana nebraska south-dakota utah',
}
_CA = {
    'british-columbia': 'alberta yukon northwest-territories',
    'alberta': 'british-columbia saskatchewan northwest-territories',
    'saskatchewan': 'alberta manitoba northwest-territories',
    'manitoba': 'saskatchewan ontario nunavut',
    'ontario': 'manitoba quebec',
    'quebec': 'ontario new-brunswick newfoundland-and-labrador',
    'new-brunswick': 'quebec nova-scotia prince-edward-island',
    'nova-scotia': 'new-brunswick prince-edward-island',
    'prince-edward-island': 'new-brunswick nova-scotia',
    'newfoundland-and-labrador': 'quebec',
    'yukon': 'british-columbia northwest-territories',
    'northwest-territories': 'yukon nunavut british-columbia alberta saskatchewan',
    'nunavut': 'northwest-territories manitoba',
}
_AU = {
    'western-australia': 'northern-territory south-australia',
    'northern-territory': 'western-australia south-australia queensland',
    'south-australia': 'victoria new-south-wales western-australia northern-territory queensland',
    'queensland': 'new-south-wales northern-territory south-australia',
    'new-south-wales': 'victoria queensland australian-capital-territory south-australia',
    'victoria': 'new-south-wales south-australia tasmania',
    'tasmania': 'victoria',
    'australian-capital-territory': 'new-south-wales',
}
_BORDER = [  # US state, Canadian province or territory
    ('alaska', 'yukon'), ('alaska', 'british-columbia'), ('washington', 'british-columbia'),
    ('idaho', 'british-columbia'), ('montana', 'british-columbia'), ('montana', 'alberta'),
    ('montana', 'saskatchewan'), ('north-dakota', 'saskatchewan'), ('north-dakota', 'manitoba'),
    ('minnesota', 'manitoba'), ('minnesota', 'ontario'), ('michigan', 'ontario'), ('new-york', 'ontario'),
    ('new-york', 'quebec'), ('vermont', 'quebec'), ('new-hampshire', 'quebec'), ('maine', 'quebec'),
    ('maine', 'new-brunswick'),
]


def _build():
    out = {}
    for prefix, table in (('us-', _US), ('ca-', _CA), ('au-', _AU)):
        for k, v in table.items():
            out.setdefault(prefix + k, []).extend(prefix + x for x in v.split())
    for us, ca in _BORDER:
        out.setdefault('us-' + us, []).append('ca-' + ca)
        out.setdefault('ca-' + ca, []).append('us-' + us)
    uk = ['gb-england-and-wales', 'gb-scotland', 'gb-northern-ireland']
    for r in uk:
        out[r] = [x for x in uk if x != r]
    out['nz-fish-and-game'] = ['nz-taupo']
    out['nz-taupo'] = ['nz-fish-and-game']
    return out


NEIGHBOURS = _build()
LIMIT = 4


def _pick():
    # Pages with more than LIMIT neighbours show the ones that other pages link least,
    # so a state at the end of the alphabet (Wyoming, West Virginia) is not left out.
    seen, pick = {}, {}
    for rid in sorted(NEIGHBOURS, key=lambda k: (len(NEIGHBOURS[k]), k)):
        same = [x for x in NEIGHBOURS[rid] if x[:3] == rid[:3]]
        other = [x for x in NEIGHBOURS[rid] if x[:3] != rid[:3]]
        chosen = sorted(same, key=lambda x: seen.get(x, 0))[:LIMIT]
        chosen += sorted(other, key=lambda x: seen.get(x, 0))[:LIMIT - len(chosen)]
        for x in chosen:
            seen[x] = seen.get(x, 0) + 1
        pick[rid] = chosen
    return pick


PICK = _pick()


# Country pages have no border list. Each one links the next two and the last two countries of its
# region, in rough geographic order, so every country page has links from four others.
REGIONS = {
    'the Caribbean': 'bs-national cu-national jm-national do-national lc-national bb-national gd-national',
    'Mexico and Central America': 'mx-national bz-national gt-national hn-national ni-national cr-national pa-national',
    'South America': 'co-national ec-national pe-national bo-national cl-national ar-national uy-national br-national sr-national gy-national',
    'northern Europe': 'is-iceland ie-ireland no-norway se-sweden fi-finland dk-denmark ee-estonia lv-latvia lt-lithuania',
    'western and central Europe': 'nl-netherlands be-belgium lu-luxembourg fr-france de-germany ch-switzerland at-austria cz-czechia pl-poland sk-slovakia hu-hungary',
    'southern Europe': 'pt-portugal es-spain ad-andorra mc-monaco it-italy mt-malta si-slovenia hr-croatia ba-bosnia-and-herzegovina me-montenegro rs-serbia ro-romania bg-bulgaria gr-greece cy-cyprus tr-turkey',
    'North Africa and the Middle East': 'ma tn eg jo sa qa ae om',
    'West and Central Africa': 'sn gm gw cm ga ao',
    'East and southern Africa': 'ke ug tz zm zw mz bw na za ls mg mu sc',
    'South Asia': 'in np bt lk mv',
    'East and Southeast Asia': 'mn kr jp ph vn th my sg id',
    'the Pacific islands': 'pg sb vu fj ws to nu ck ki mh fm pw',
}
REGION_OF = {}
for _label, _ids in REGIONS.items():
    _ids = _ids.split()
    for _i, _rid in enumerate(_ids):
        REGION_OF[_rid] = _label
        PICK[_rid] = [_ids[(_i + d) % len(_ids)] for d in (1, 2, -1, -2)]
PICK['us-hawaii'] = ['us-federal', 'us-california', 'us-alaska']
PICK['us-federal'] = ['us-hawaii', 'us-florida', 'us-alaska', 'us-california']
PICK['ca-national-parks'] = ['ca-alberta', 'ca-british-columbia']


def nearby(rid, by_id):
    return [by_id[x] for x in PICK.get(rid, []) if x in by_id]


def region_label(rid):
    return REGION_OF.get(rid)
