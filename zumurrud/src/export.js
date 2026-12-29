// SVG -> PDF فيكتور + PNG شفاف (الضلع الأطول 3000)
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch();const q=process.argv.slice(2);
await Promise.all([0,1,2,3].map(async()=>{const p=await b.newPage({deviceScaleFactor:3});let f;while(f=q.pop()){const s=fs.readFileSync(f,'utf8'),[,w,h]=s.match(/width="(\d+)" height="(\d+)"/);await p.setViewportSize({width:+w,height:+h});
await p.setContent('<style>@page{margin:0;size:'+w+'px '+h+'px}body{margin:0}svg{display:block}</style>'+s);await p.screenshot({path:f.replace('.svg','.png'),omitBackground:true});await p.pdf({path:f.replace('.svg','.pdf'),width:w+'px',height:h+'px',printBackground:true,pageRanges:'1'})}}));await b.close()})()
