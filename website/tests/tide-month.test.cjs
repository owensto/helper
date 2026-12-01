'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {tideMonth, localDate} = require('../public/assets/conditions.js');

test('monthly tide request keeps station, datum and units and excludes the next month boundary', async () => {
  const oldFetch = global.fetch;
  const date = localDate(Date.now(), 'Pacific/Honolulu');
  const end = new Date(Date.parse(date + 'T00:00:00Z') + 30 * 86400000).toISOString().slice(0,10);
  const last = new Date(Date.parse(end + 'T00:00:00Z') - 86400000).toISOString().slice(0,10);
  const urls = [];
  global.fetch = async url => {
    urls.push(new URL(url));
    return Response.json({predictions:[{t:date+' 01:10',v:'-0.2',type:'L'}, {t:last+' 23:59',v:'1.3',type:'H'}, {t:end+' 00:00',v:'1.4',type:'H'}, {t:date+' 03:00',v:null,type:'L'}]});
  };
  try {
    for (const unit of ['ft','m']) {
      const events = await tideMonth({station:{id:'1612340'}, zone:'Pacific/Honolulu', unit});
      assert.deepEqual(events.map(p=>p.v), [-0.2,1.3]);
    }
    for (const url of urls) {
      assert.equal(url.searchParams.get('station'),'1612340');
      assert.equal(url.searchParams.get('range'),'720');
      assert.equal(url.searchParams.get('interval'),'hilo');
      assert.equal(url.searchParams.get('datum'),'MLLW');
      assert.equal(url.searchParams.get('time_zone'),'lst_ldt');
      assert.equal(url.searchParams.get('begin_date'),date.replaceAll('-',''));
    }
    assert.deepEqual(urls.map(u=>u.searchParams.get('units')), ['english','metric']);
  } finally { global.fetch = oldFetch; }
});

test('monthly tides never replace missing NOAA data with modelled predictions', async () => {
  await assert.rejects(tideMonth({model:true}), /NOAA prediction station/);
  const oldFetch = global.fetch;
  try {
    global.fetch = async () => Response.json({error:{message:'No predictions'}});
    await assert.rejects(tideMonth({station:{id:'1612340'},zone:'Pacific/Honolulu',unit:'ft'}), /no data/);
  } finally { global.fetch = oldFetch; }
});
