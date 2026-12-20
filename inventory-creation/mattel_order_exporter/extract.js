(() => {
 const clean=s=>String(s||'').replace(/\s+/g,' ').trim();
 const cash=s=>{const m=clean(s).match(/\$\s*([\d,]+\.\d{2})/);return m?Number(m[1].replace(/,/g,'')):null};
 const h=[...document.querySelectorAll('h1,h2,h3')].find(x=>/^Order\s+CHP\d+$/i.test(clean(x.textContent)));
 if(!h)return {error:'Order heading not found'};
 const orderId=clean(h.textContent).replace(/^Order\s+/i,'').toUpperCase();
 if(!/^CHP\d+$/.test(orderId))return {error:'Invalid order ID: '+orderId};
 const dateMatch=clean(h.parentElement?.textContent).match(/Order placed on\s+([A-Za-z]+\s+\d{1,2},\s+\d{4}\s+at\s+\d{1,2}:\d{2}\s*(?:AM|PM))/i);
 const table=[...document.querySelectorAll('table')].find(t=>['item','price','qty','total'].every(v=>[...t.querySelectorAll('th')].some(x=>clean(x.textContent).toLowerCase()===v)));
 if(!table)return {error:'Order table not found',orderId};
 const rows=[],summary={};
 for(const tr of table.querySelectorAll('tr')){
  const td=[...tr.children].filter(x=>x.tagName==='TD');
  if(td.length===4&&!td.some(x=>x.hasAttribute('colspan'))){
   const a=td[0].querySelector('a[href*="/products/"]');if(!a)continue;
   const qty=Number(clean(td[2].textContent)),price=cash(td[1].textContent),total=cash(td[3].textContent);
   if(!qty||price===null)continue;
   const img=td[0].querySelector('img');
   const raw=img?.getAttribute('src')||img?.getAttribute('data-src')||'';
   let imageUrl=img?.currentSrc||img?.src||'';
   if(!/^https?:\/\//i.test(imageUrl))imageUrl='';
   if(!imageUrl&&raw.startsWith('//'))imageUrl='https:'+raw;
   // Saved HTML can have relative image paths; live order tabs generally provide CDN URLs.
   rows.push({item:clean(a.textContent),qty,unitPrice:price,lineTotal:total,productUrl:a.href,imageUrl,sku:tr.getAttribute('oder-sku')||''});
  } else if(td.length>=2){
   const label=clean(td[0].textContent).toLowerCase(),value=cash(td.at(-1).textContent);
   if(value===null)continue;
   if(label==='subtotal')summary.subtotal=value;
   else if(label==='order total')summary.orderTotal=value;
   else if(label.startsWith('shipping'))summary.shipping=value;
   else if(label.startsWith('tax'))summary.tax=(summary.tax||0)+value;
   else if(label.includes('discount'))summary.discount=(summary.discount||0)+value;
  }
 }
 return {orderId,purchaseDate:dateMatch?.[1]||'',orderUrl:location.href,rows,summary,error:rows.length?'':'No purchased item rows found'};
})()
