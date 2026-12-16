const summary = document.getElementById('sheetSummary');
async function refreshSheetSummary() {
  if (!summary || !location.hash.startsWith('#alise')) return;
  try {
    const response = await fetch('building-queue/live.json', {cache:'no-store'});
    if (!response.ok) return;
    const data = await response.json();
    const handoffs = Object.values(data.orders).filter(entry => entry.state === 'Handed off').length;
    summary.textContent = `${handoffs} / 44 sheets handed off · ${data.active} / 6 active`
      + (data.storage ? ` · ${data.storage.freeGB} GB free reported` : '')
      + (data.held ? ' · Production hold' : '');
  } catch {
    // The dedicated sheet desk retains the order register and source links.
  }
}
addEventListener('hashchange', refreshSheetSummary);
refreshSheetSummary();
setInterval(()=>{ if (!document.hidden) refreshSheetSummary(); },60000);
