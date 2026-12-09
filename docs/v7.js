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
  const links = document.createElement('nav');
  links.className='v7-links';
  links.setAttribute('aria-label','Observed data and research maps');
  for (const [label,href] of [['Portugal change map','index6-globe.html'],['Soil evidence tracks','soil5.html'],['Case study','case-study/index.html'],['Evidence status','evidence.html'],['Nitrogen checks','nitrogen-check.html']]) {
    const link=document.createElement('a'); link.href=href; link.textContent=label; links.append(link);
  }
  const explorer=document.getElementById('explorer');
  explorer.insertBefore(links,explorer.children[1]);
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
