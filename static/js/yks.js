// https://www.osym.gov.tr/Sayfa/SinavTakvimi/tr-TR
// Türkiye'de takvim gününün başlangıcı. Oturum saati değildir.
const yks = Object.freeze({
  applications: ['2027-02-04','2027-03-02'], tyt:'2027-06-19',
  ayt:'2027-06-20', ydt:'2027-06-20', results:'2027-07-21'
});
function remainingTYT(now) {
  const start = Date.parse(yks.tyt+'T00:00:00+03:00');
  const delta = start-now;
  if(delta<=0) return {status:delta > -86400000?'Bugün TYT günü.':'TYT tarihi geçti.'};
  const minutes = Math.ceil(delta/60000);
  return {days:Math.floor(minutes/1440),hours:Math.floor(minutes/60)%24,mins:minutes%60};
}
if(typeof document !== 'undefined'){
  const clock=document.getElementById('tyt-clock');
  const note=document.getElementById('tyt-note');
  const date=new Intl.DateTimeFormat('tr-TR',{timeZone:'Europe/Istanbul',day:'numeric',month:'long',year:'numeric'}).format(new Date(yks.tyt+'T00:00:00+03:00'));
  function tick(){
    const t=remainingTYT(Date.now());
    clock.hidden=!!t.status;
    clock.style.display=t.status?'none':'';
    note.textContent=t.status || ('TYT gününe kalan süre · '+date);
    if(!t.status) clock.querySelectorAll('[data-tyt]').forEach(el=>el.textContent=t[el.dataset.tyt]);
  }
  tick();
  setInterval(tick,1000);
  document.addEventListener('visibilitychange',tick);
} else module.exports=remainingTYT;
