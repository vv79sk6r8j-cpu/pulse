/* No network or persistent storage. Template parts are supplied by the page. */
(() => {
  const ns = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main';
  const enc = new TextEncoder();
  const dec = new TextDecoder('utf-8', {fatal:true});
  function replaceXml(bytes, values) {
    const doc = new DOMParser().parseFromString(dec.decode(bytes), 'application/xml');
    if (doc.querySelector('parsererror')) throw Error('Invalid XML');
    for (const p of doc.getElementsByTagNameNS(ns, 'p')) {
      const nodes = [...p.getElementsByTagNameNS(ns, 't')];
      const original = nodes.map(n => n.textContent).join('');
      const matches = [...original.matchAll(/\{\{([a-z][a-z0-9_]*)\}\}/g)].reverse();
      for (const m of matches) {
        if (!Object.hasOwn(values,m[1])) throw Error('Unknown variable');
        let offset = 0, inserted = false;
        for (const node of nodes) {
          const s = node.textContent, end = offset + s.length;
          if (offset >= m.index + m[0].length) break;
          if (offset < m.index + m[0].length && end > m.index) {
            const start = Math.max(0,m.index-offset), stop = Math.min(s.length,m.index+m[0].length-offset);
            const replacement = inserted ? '' : String(values[m[1]] ?? '');
            node.textContent = s.slice(0,start)+replacement+s.slice(stop);
            node.setAttributeNS('http://www.w3.org/XML/1998/namespace','xml:space','preserve');
            inserted = true;
          }
          offset = end;
        }
      }
    }
    // Word requires explicit line-break elements rather than newlines in w:t.
    for (const node of [...doc.getElementsByTagNameNS(ns, 't')]) {
      const lines = node.textContent.split(/\r\n|\r|\n/);
      if (lines.length < 2) continue;
      node.textContent = lines[0];
      let previous = node;
      for (const line of lines.slice(1)) {
        const br = doc.createElementNS(ns, 'w:br');
        const next = node.cloneNode(false);
        next.textContent = line;
        previous.after(br, next);
        previous = next;
      }
    }
    return enc.encode(new XMLSerializer().serializeToString(doc));
  }
  function crc(bytes) {
    let c = 0xffffffff;
    for (const b of bytes) { c ^= b; for(let i=0;i<8;i++) c = (c>>>1) ^ ((c&1)?0xedb88320:0); }
    return (c^0xffffffff)>>>0;
  }
  function header(size, fields) {
    const a = new Uint8Array(size), v = new DataView(a.buffer);
    for(const [offset,width,value] of fields) width===2?v.setUint16(offset,value,true):v.setUint32(offset,value,true);
    return a;
  }
  function zip(parts, values) {
    const local=[], central=[]; let offset=0, centralSize=0;
    for(const [name,b64] of parts) {
      let data=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));
      if(values && /^word\/(document|header\d+|footer\d+)\.xml$/.test(name)) data=replaceXml(data,values);
      const n=enc.encode(name), c=crc(data), len=data.length;
      const l=header(30,[[0,4,0x04034b50],[4,2,20],[6,2,2048],[14,4,c],[18,4,len],[22,4,len],[26,2,n.length]]);
      const d=header(46,[[0,4,0x02014b50],[4,2,20],[6,2,20],[8,2,2048],[16,4,c],[20,4,len],[24,4,len],[28,2,n.length],[42,4,offset]]);
      local.push(l,n,data); central.push(d,n); offset+=l.length+n.length+len; centralSize+=d.length+n.length;
    }
    const end=header(22,[[0,4,0x06054b50],[8,2,parts.length],[10,2,parts.length],[12,4,centralSize],[16,4,offset]]);
    return new Blob([...local,...central,end],{type:'application/vnd.openxmlformats-officedocument.wordprocessingml.document'});
  }
  window.pulseDocxDownload = (parts, values, filename) => {
    const url=URL.createObjectURL(zip(parts,values));
    const a=document.createElement('a'); a.href=url; a.download=filename; a.click();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
  };
})();
