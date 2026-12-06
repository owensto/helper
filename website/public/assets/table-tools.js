/* Data tables: CSV download and print. No network call; the file is built in the browser from the visible table. */
(function () {
  function text(cell) { return cell.innerText.replace(/\s+/g, ' ').trim(); }
  function csv(table) {
    var lines = [];
    table.querySelectorAll('tr').forEach(function (row) {
      var cells = [];
      row.querySelectorAll('th,td').forEach(function (cell) { cells.push('"' + text(cell).replace(/"/g, '""') + '"'); });
      if (cells.length) lines.push(cells.join(','));
    });
    lines.push('');
    lines.push('"Source: Castward, ' + location.origin + location.pathname + '"');
    return '﻿' + lines.join('\r\n');
  }
  function title(table) {
    var cap = table.querySelector('caption');
    if (cap) return text(cap);
    var node = table;
    while (node && node !== document.body) {
      var prev = node.previousElementSibling;
      while (prev) {
        if (/^H[1-4]$/.test(prev.tagName)) return text(prev);
        var inner = prev.querySelector && prev.querySelector('h2,h3,h4');
        if (inner) return text(inner);
        prev = prev.previousElementSibling;
      }
      node = node.parentElement;
    }
    return document.title;
  }
  function slug(value) { return value.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 70) || 'table'; }
  function setup() {
    var tables = [].filter.call(document.querySelectorAll('main table, article table, .wrap table'), function (t) {
      return !t.dataset.tools && t.querySelectorAll('tr').length >= 4 && !t.classList.contains('tide-facts');
    });
    if (!tables.length) return;
    var style = document.createElement('style');
    style.textContent = '.table-tools{display:flex;flex-wrap:wrap;gap:.5rem .75rem;align-items:center;margin:.5rem 0 1.25rem;font-size:.9rem}' +
      '.table-tools button{font:inherit;padding:.4rem .8rem;min-height:40px;border:1px solid currentColor;border-radius:999px;background:transparent;color:inherit;cursor:pointer}' +
      '.table-tools span{opacity:.8}@media print{.table-tools,.chat-launch,.site-header,.site-footer{display:none!important}}';
    document.head.appendChild(style);
    tables.forEach(function (table) {
      table.dataset.tools = '1';
      var name = title(table);
      var bar = document.createElement('div');
      bar.className = 'table-tools';
      var save = document.createElement('button');
      save.type = 'button';
      save.textContent = 'Download CSV';
      save.setAttribute('aria-label', 'Download this table as a CSV file: ' + name);
      save.addEventListener('click', function () {
        var url = URL.createObjectURL(new Blob([csv(table)], { type: 'text/csv;charset=utf-8' }));
        var link = document.createElement('a');
        link.href = url;
        link.download = 'castward-' + slug(name) + '.csv';
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      });
      var print = document.createElement('button');
      print.type = 'button';
      print.textContent = 'Print';
      print.addEventListener('click', function () { window.print(); });
      var note = document.createElement('span');
      note.textContent = 'Free to use with a link to this page.';
      bar.appendChild(save); bar.appendChild(print); bar.appendChild(note);
      var anchor = table.parentElement && /scroll|table-wrap|guide-table|gr-table/.test(table.parentElement.className || '') ? table.parentElement : table;
      anchor.insertAdjacentElement('afterend', bar);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', setup); else setup();
})();
