const KEY='mattelCatalogV2';
let activeScan=null;
const get=async()=>{const x=(await chrome.storage.local.get(KEY))[KEY];return x&&x.orders?x:{version:2,orders:{}}};
async function scan(){
 const tabs=await chrome.tabs.query({url:['https://creations.mattel.com/account/orders/*','https://creations.mattel.com/account/order/*']});
 const diag=[];let extracted=0,added=0,updated=0,failed=0,duplicateTabs=0,duplicateOrders=0;
 const seenUrls=new Map(),seenOrders=new Map();
 for(const tab of tabs){
  const entry={tabId:tab.id,title:tab.title,url:tab.url};
  try{
   const normalizedUrl=new URL(tab.url).origin+new URL(tab.url).pathname.replace(/\/$/,'');
   if(seenUrls.has(normalizedUrl)){entry.status='duplicate-tab';entry.duplicateOfTabId=seenUrls.get(normalizedUrl);duplicateTabs++;diag.push(entry);await chrome.storage.local.set({mattelScanDiagnostics:diag});continue;}
   seenUrls.set(normalizedUrl,tab.id);
   const result=await chrome.scripting.executeScript({target:{tabId:tab.id},files:['extract.js']});
   const order=result?.[0]?.result;
   if(!order||order.error||!/^CHP\d+$/.test(order.orderId||'')){ entry.status='failed';entry.error=order?.error||'Invalid or missing order ID';failed++}
   else {
    entry.orderId=order.orderId;entry.itemCount=order.rows.length;
    if(seenOrders.has(order.orderId)){entry.status='duplicate-order';entry.duplicateOfTabId=seenOrders.get(order.orderId);duplicateOrders++;diag.push(entry);await chrome.storage.local.set({mattelScanDiagnostics:diag});continue;}
    seenOrders.set(order.orderId,tab.id);
    const c=await get();delete c.orders.Details;const old=c.orders[order.orderId];
    if(old){for(let i=0;i<order.rows.length;i++)if(!order.rows[i].imageUrl&&old.rows?.[i]?.imageUrl)order.rows[i].imageUrl=old.rows[i].imageUrl}
    c.orders[order.orderId]=order;
    await chrome.storage.local.set({[KEY]:c}); // Save EACH order, not just at end.
    const readback=await get();if(!readback.orders[order.orderId])throw Error('Storage readback failed');
    entry.status=old?'updated':'added';old?updated++:added++;extracted++;
   }
  }catch(e){entry.status='failed';entry.error=e.message;failed++}
  diag.push(entry);
  await chrome.storage.local.set({mattelScanDiagnostics:diag});
 }
 const catalog=await get();const unique=Object.keys(catalog.orders).filter(id=>/^CHP\d+$/.test(id)).length;
 return {message:`Checked ${tabs.length} tabs. Added ${added}, updated ${updated}, duplicate tabs ${duplicateTabs}, duplicate orders ${duplicateOrders}, failed ${failed}. Saved catalog now contains ${unique} unique orders. ${failed?'Download scan diagnostics to see failed tabs.':''}`};
}
chrome.runtime.onMessage.addListener((msg,sender,sendResponse)=>{
 if(msg.type!=='SCAN')return;
 if(!activeScan)activeScan=scan().finally(()=>activeScan=null);
 activeScan.then(sendResponse,e=>sendResponse({message:'Scan failed: '+e.message}));return true;
});
