(function () {
  var root = document.querySelector('[data-mercury-tool]');
  if (!root) return;
  var groupEl = root.querySelector('[data-merc-group]');
  var fishEl = root.querySelector('[data-merc-fish]');
  var outEl = root.querySelector('[data-merc-output]');
  var printBtn = root.querySelector('[data-merc-print]');
  var OZ_TO_G = 28.34952;

  var GROUPS = {
    adult: { label: 'Adults (pregnancy / breastfeeding)', oz: 4, bestMin: 2, bestMax: 3, isChild: false },
    child11: { label: 'Child age 11', oz: 4, bestMin: 2, bestMax: 2, isChild: true },
    child8: { label: 'Child ages 8–10', oz: 3, bestMin: 2, bestMax: 2, isChild: true },
    child4: { label: 'Child ages 4–7', oz: 2, bestMin: 2, bestMax: 2, isChild: true },
    child1: { label: 'Child ages 1–3', oz: 1, bestMin: 2, bestMax: 2, isChild: true }
  };

  // Default dropdown to Salmon so initial load shows a classic Best Choice
  for (var i = 0; i < fishEl.options.length; i++) {
    if (fishEl.options[i].value === 'Salmon') {
      fishEl.selectedIndex = i;
      break;
    }
  }

  function render() {
    var g = GROUPS[groupEl.value] || GROUPS.adult;
    var opt = fishEl.options[fishEl.selectedIndex];
    var name = opt.value;
    var tier = opt.getAttribute('data-tier');
    var dga = opt.getAttribute('data-dga') === '1';
    var gOne = Math.round(g.oz * OZ_TO_G);

    var main = '';
    var sub = '';
    if (tier === 'best') {
      var minOz = g.oz * g.bestMin;
      var maxOz = g.oz * g.bestMax;
      var servTxt = g.bestMin === g.bestMax ? (g.bestMin + ' servings/week') : (g.bestMin + ' to ' + g.bestMax + ' servings/week');
      var ozTxt = minOz === maxOz
        ? (minOz + ' oz raw (' + Math.round(minOz * OZ_TO_G) + ' g)')
        : (minOz + ' to ' + maxOz + ' oz raw (' + Math.round(minOz * OZ_TO_G) + ' to ' + Math.round(maxOz * OZ_TO_G) + ' g)');
      main = '<strong>' + name + ' — Best Choice:</strong> ' + servTxt + ' = ' + ozTxt + ' total per week for ' + g.label + '.';
      sub = '1 raw serving = ' + g.oz + ' oz (' + gOne + ' g before cooking).';
      if (dga) {
        sub += ' Also included in the 22 even-lower-mercury fish listed on the FDA page for higher Dietary Guidelines children’s amounts.';
      }
    } else if (tier === 'good') {
      if (g.isChild) {
        main = '<strong>' + name + ' — Good Choice:</strong> FDA/EPA guidance directs children ages 1–11 to eat 2 servings/week from the <strong>Best Choices</strong> list (' + g.oz + ' oz raw per serving).';
        sub = 'If served occasionally, count 1 raw serving as ' + g.oz + ' oz (' + gOne + ' g) and do not exceed weekly mercury guidance; prioritize Best Choices for children.';
      } else {
        main = '<strong>' + name + ' — Good Choice:</strong> 1 serving/week = ' + g.oz + ' oz raw (' + gOne + ' g) for ' + g.label + '.';
        sub = 'FDA/EPA advises 2–3 servings/week from Best Choices OR 1 serving/week from Good Choices (not both combined).';
      }
    } else if (tier === 'avoid') {
      main = '<strong>' + name + ' — Choice to Avoid (Highest Mercury Levels):</strong> 0 servings recommended for ' + g.label + '.';
      sub = 'FDA and EPA place king mackerel, marlin, orange roughy, shark, swordfish, Gulf of Mexico tilefish, and bigeye tuna in Choices to Avoid.';
    } else {
      main = '<strong>Angler-caught fish (no local advisory):</strong> Maximum 1 serving/week = ' + g.oz + ' oz raw (' + gOne + ' g) and no other fish that week for ' + g.label + '.';
      sub = 'Check state or tribal waterbody advisories first. FDA/EPA note that larger carp, catfish, trout, and perch are more likely to carry local advisories.';
    }
    outEl.innerHTML = '<p class="fw-res-main">' + main + '</p><p class="fw-res-sub">' + sub + '</p>';
  }

  groupEl.addEventListener('change', render);
  fishEl.addEventListener('change', render);
  if (printBtn) printBtn.addEventListener('click', function () { window.print(); });
  render();
})();
