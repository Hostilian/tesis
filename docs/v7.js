/* V7 accessibility and navigation, layered over the unchanged V6 data engine. */
document.addEventListener('DOMContentLoaded', () => {
  const dark = document.getElementById('btn-basemap-dark');
  const sat = document.getElementById('btn-basemap-sat');
  for (const [button, other] of [[dark,sat],[sat,dark]]) {
    button.addEventListener('click', () => {
      button.setAttribute('aria-pressed','true');
      other.setAttribute('aria-pressed','false');
    });
  }
  const heat = document.getElementById('btn-toggle-heatmap');
  const syncHeat = () => heat.setAttribute('aria-pressed',String(heat.textContent.trim()==='ON'));
  syncHeat();
  new MutationObserver(syncHeat).observe(heat,{childList:true,subtree:true,characterData:true});
  const explorer=document.getElementById('explorer');
  const status=document.createElement('p');
  status.className='v7-tile-status'; status.setAttribute('role','status');
  explorer.append(status);
  // A tile outage is not an observation or evidence of change.
  if (typeof satelliteBasemapLayer !== 'undefined' && satelliteBasemapLayer) {
    for (const layer of [satelliteBasemapLayer,darkBasemapLayer]) {
      layer.on('tileerror', () => {status.textContent='Some basemap tiles could not load. Try the other basemap or check your connection.';});
      layer.on('loading', () => {status.textContent='';});
    }
  }
});

// Centre V7 on the public Alentejo observation (bbox in observed_alentejo_rededge_20261123.json).
// The legacy All Areas button still returns to the global demonstration view.
document.addEventListener('DOMContentLoaded', () => {
  if (typeof map !== 'undefined' && map) map.setView([38.595,-8.005],8);
});

// V7 release: make demo-only data and empty states explicit, including downloads.
document.addEventListener('DOMContentLoaded', () => {
  const byId = id => document.getElementById(id);
  const buttons = ['portugal','all','lithium','mining','ntl'].map(k => byId('btn-layer-'+k));
  const selectView = active => buttons.forEach(b => {
    b.setAttribute('aria-pressed', String(b === active));
    b.classList.toggle('bg-neoncyan', b === active);
    b.classList.toggle('text-void', b === active);
    b.classList.toggle('font-bold', b === active);
  });
  buttons.forEach(b => b.addEventListener('click', () => selectView(b)));
  buttons[0].addEventListener('click', () => {
    if (typeof map !== 'undefined' && map) map.setView([38.595,-8.005],8);
  });
  const title = byId('anomaly-title'), compare = byId('v7-compare-range'), report = byId('btn-export-report');
  const bandButtons = [...document.querySelectorAll('[id^="btn-band-"]')];
  const sync = () => {
    const chosen = typeof currentSelectedAnomaly !== 'undefined' && !!currentSelectedAnomaly;
    byId('v7-compare-empty').hidden = chosen;
    byId('slider-container').classList.toggle('v7-empty', !chosen);
    compare.disabled = !chosen;
    report.disabled = !chosen;
    bandButtons.forEach(b => b.disabled = !chosen);
  };
  sync();
  new MutationObserver(sync).observe(title,{childList:true,characterData:true,subtree:true});
  compare.addEventListener('input', () => {
    sliderSplitPercent = Number(compare.value)/100;
    applyClipEffect();
  });
  new MutationObserver(() => {
    if (typeof sliderSplitPercent !== 'undefined') compare.value = String(Math.round(sliderSplitPercent*100));
  }).observe(byId('slider-handle'),{attributes:true,attributeFilter:['style']});
  bandButtons.forEach(b => b.addEventListener('click', () => bandButtons.forEach(x => x.setAttribute('aria-pressed',String(x===b)))));
  bandButtons.forEach((b,i) => b.setAttribute('aria-pressed',String(i===0)));
  report.addEventListener('click', event => {
    event.stopImmediatePropagation();
    if (!currentSelectedAnomaly) return;
    const a = currentSelectedAnomaly;
    const payload = {evidence_class:'synthetic demonstration',warning:'Illustrative data only. Not a real satellite observation, calibrated detection probability, or independently validated result.',source:'data/anomalies.json',example:a};
    const url = URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'}));
    const link=document.createElement('a'); link.href=url; link.download='synthetic-demo-'+a.id+'.json';
    link.click(); setTimeout(()=>URL.revokeObjectURL(url),1000);
  },true);
  const mapNode=byId('map');
  mapNode.setAttribute('role','region'); mapNode.setAttribute('aria-label','Satellite context map with public observation footprint and synthetic examples');
});
