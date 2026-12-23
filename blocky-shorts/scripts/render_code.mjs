// METHOD 1: draws the film in code, in a hidden Chrome window. node render_code.mjs <project> [preview]
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import {fileURLToPath} from "node:url"; import puppeteer from "puppeteer-core";
const here=path.dirname(fileURLToPath(import.meta.url)),root=path.join(here,".."),P=path.resolve(process.argv[2]),prev=process.argv[3]=="preview",out=path.join(P,"build",prev?"preview_code":"frames_code");
fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
const chrome=[process.env.CHROME,"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","C:/Program Files/Google/Chrome/Application/chrome.exe","C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",path.join(process.env.LOCALAPPDATA||"","Google/Chrome/Application/chrome.exe"),"/usr/bin/google-chrome","/usr/bin/chromium"].find(p=>p&&fs.existsSync(p));
if(!chrome){console.error("Google Chrome was not found. Install it, or set CHROME to its path.");process.exit(1);}
const T={".html":"text/html",".js":"text/javascript",".json":"application/json",".png":"image/png"};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split("?")[0]);if(q.method=="POST"){const c=[];q.on("data",d=>c.push(d));q.on("end",()=>{fs.writeFileSync(path.join(out,"f_"+u.split("/")[2].padStart(5,"0")+".jpg"),Buffer.concat(c));r.end();});return;}
 const [base,rel]=u.startsWith("/m/")?[path.join(root,"node_modules"),u.slice(3)]:u.startsWith("/p/")?[P,u.slice(3)]:[here,u.slice(1)],f=path.resolve(base,rel);if(!f.startsWith(path.resolve(base))||!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"content-type":T[path.extname(f)]||"application/octet-stream"});fs.createReadStream(f).pipe(r);});
await new Promise(r=>srv.listen(0,"127.0.0.1",r));const t0=Date.now(),open=()=>puppeteer.launch({executablePath:chrome,headless:true,args:["--enable-gpu","--ignore-gpu-blocklist","--disable-background-timer-throttling","--disable-renderer-backgrounding","--disable-backgrounding-occluded-windows",...(process.platform=="darwin"?["--use-angle=metal"]:[])],protocolTimeout:600000});
const N=prev?1:2;let bad=false;
await Promise.all([...Array(N)].map(async(_,k)=>{const b=await open(),p=await b.newPage(); // one browser each: Chrome slows down tabs that are not in front
 p.on("pageerror",e=>{console.error("PAGE ERROR",e.message);bad=true;});p.on("console",m=>m.type()=="error"&&!m.text().includes("404")&&console.error(m.text().slice(0,400)));
 await p.goto(`http://127.0.0.1:${srv.address().port}/web.html?scale=${prev?.35:1}`);await p.waitForFunction("window.ready",{timeout:90000});const frames=await p.evaluate(v=>v?mids:[...Array(total).keys()],prev);
 const a=Math.floor(frames.length*k/N),z=Math.floor(frames.length*(k+1)/N);for(let i=a;i<z;i+=30)await p.evaluate(async L=>{for(const f of L)await draw(f);},frames.slice(i,Math.min(z,i+30)));await b.close();}));
srv.close();console.log(`code: ${fs.readdirSync(out).length} frames in ${((Date.now()-t0)/1000).toFixed(0)} s -> ${out}`);process.exit(bad?1:0);
