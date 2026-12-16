// Génère calendrier-2027.pdf à partir de calendrier-2027.html (styles @media print).
// Lancer depuis la racine du dépôt, serveur local actif : python3 -m http.server 8765 & node src/calendrier_pdf.js
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage();
await p.route(/^https?:\/\/(?!localhost)/,r=>r.abort());
await p.goto('http://localhost:8765/calendrier-2027.html',{waitUntil:'load'});
await p.pdf({path:'calendrier-2027.pdf',format:'A4',printBackground:true,margin:{top:'10mm',bottom:'10mm',left:'10mm',right:'10mm'}});
await b.close();})();
