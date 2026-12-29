/** @OnlyCurrentDoc */
const BASE = 'https://raw.githubusercontent.com/andrewyasin/kualitas-udara-berau/main/data/terkini/';
const daftar = {kabupaten:1,kecamatan:13,kampung_kelurahan:110,prakiraan:496};
function sinkron() {
  if (BASE.includes('PEMILIK/')) throw Error('Atur BASE terlebih dahulu');
  const lock = LockService.getDocumentLock();
  if (!lock.tryLock(10000)) return;
  try {
    const ss=SpreadsheetApp.getActiveSpreadsheet();
    const sumber=Object.keys(daftar);
    const hasil=UrlFetchApp.fetchAll(sumber.map(n=>BASE+n+'.csv?t='+Date.now()));
    let waktu;
    const paket=hasil.map((r,i)=>{
      const nama=sumber[i], rows=Utilities.parseCsv(r.getContentText('UTF-8'));
      const h=rows[0], k=h.indexOf(i===3?'jam_asal':'waktu_wita');
      if(rows.length!==daftar[nama]+1 || k<0 || !h.includes('ispu')) throw Error('Skema '+nama);
      waktu=waktu||rows[1][k];
      if(!/^\d{4}-\d\d-\d\dT\d\d:00$/.test(waktu)||rows.slice(1).some(x=>x.length!==h.length||x[k]!==waktu))
        throw Error('Jam antarberkas berbeda, coba lagi nanti');
      return rows.map((row,j)=>row.map((v,c)=>{
        if(!j||v==='')return v;
        if(['waktu_wita','jam_asal'].includes(h[c]))return new Date(v+':00+08:00');
        if(/^(ispu|ispu_tertinggi|lat|lng|jam_ke_depan|wilayah_valid|jumlah_kampung_kelurahan|.*_24j)$/.test(h[c]))return Number(v);
        return /^[=+@-]/.test(v)?"'"+v:v;
      }));
    });
    paket.forEach((rows,i)=>{
      const sheet=ss.getSheetByName(sumber[i])||ss.insertSheet(sumber[i]);
      const h=rows[0],akhir=sheet.getLastRow();
      if(sheet.getMaxColumns()<h.length)sheet.insertColumnsAfter(sheet.getMaxColumns(),h.length-sheet.getMaxColumns());
      if(sheet.getMaxRows()<rows.length)sheet.insertRowsAfter(sheet.getMaxRows(),rows.length-sheet.getMaxRows());
      h.forEach((v,j)=>{
        if(v.startsWith('kode')||v==='lokasi_peta')sheet.getRange(2,j+1,rows.length-1).setNumberFormat('@');
        if(['waktu_wita','jam_asal'].includes(v))sheet.getRange(2,j+1,rows.length-1).setNumberFormat('yyyy-mm-dd hh:mm');
      });
      sheet.getRange(1,1,rows.length,h.length).setValues(rows);
      if(akhir>rows.length)sheet.getRange(rows.length+1,1,akhir-rows.length,h.length).clearContent();
      sheet.setFrozenRows(1);
    });
    SpreadsheetApp.flush();
  } finally {lock.releaseLock();}
}
function pasang() {
  sinkron();
  ScriptApp.getProjectTriggers().filter(t=>t.getHandlerFunction()==='sinkron').forEach(t=>ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('sinkron').timeBased().everyHours(1).create();
}

