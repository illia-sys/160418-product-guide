// Optional offline asset build. Never read link parameters, cookies or worksheet inputs.
const {chromium} = require("playwright");
const QRCode = require("qrcode-terminal/vendor/QRCode");
const level = require("qrcode-terminal/vendor/QRCode/QRErrorCorrectLevel");
const fs = require("node:fs");
const path = require("node:path");
const content = require("./cards.json");
const out = path.resolve(__dirname, "../docs/cards");
const site = "https://illia-sys.github.io/160418-product-guide/";
const themes = {
  duetnest: [3, "#e2f39e", ["90 × 50%", "160 × 60%"]],
  calendar: [4, "#e2f39e", ["7 / 7", "2 / 2 / 3"]],
  balnceo: [5, "#c6dfec", ["80 + 120", "90 + 110"]],
  voltyshare: [6, "#b9efca", ["20 → 80%", "7 kW"]],
  aveliva: [7, "#ffdbb4", ["10:30", "→ 10:20"]],
  "postcard-bay": [8, "#fdd4cb", ["7 → ?", "8  4  6  5"]],
  mydoktor: [9, "#c8e5e6", ["A  ·  ? / ?", "B  ·  ? / ?"]]
};

const layout = `<!doctype html><html><meta charset="utf-8">
<style>
*{box-sizing:border-box}body{margin:0;background:#f9faf6;color:#192f2e;font:30px/1.34 Arial,sans-serif;display:grid;grid-template-columns:805px 395px;height:630px}
main{display:grid;grid-template-rows:77px 1fr 58px;padding:32px 52px 28px 58px;min-height:0}
header,footer{display:flex;align-items:center;justify-content:space-between}
header{border-bottom:2px solid #192f2e;font-size:32px;font-weight:700;letter-spacing:-1.3px}
b{color:#a14313}.logo{font-weight:800;letter-spacing:-2px}
section{min-height:0;align-self:center}
h1{font:normal 76px/1.03 Georgia,serif;letter-spacing:-3px;margin:0 0 25px;text-wrap:balance}
p{margin:0;text-wrap:pretty;color:#2b4947}
footer{border-top:2px solid #ccd7cf;font:21px/1.2 Menlo,monospace;letter-spacing:.15px;color:#34554e;text-transform:uppercase}
aside{display:flex;align-items:center;justify-content:center;flex-direction:column;text-align:center;gap:17px}
#sample{font:600 46px/1.35 Menlo,monospace;letter-spacing:-2px;white-space:pre;text-align:left;color:#173b33}
hr{margin:9px 0 14px;width:296px;border:0;border-bottom:2px solid #192f2e}
canvas{display:block;background:white}
#scan{font-size:23px;font-weight:600}
</style>
<main><header><span class="logo">16<b>.</b>04<b>.</b>18</span><span id="product"></span></header>
<section><h1></h1><p></p></section>
<footer><span id="sampleName"></span><span id="language"></span></footer></main>
<aside><div id="sample"></div><hr><canvas></canvas><div id="scan"></div></aside></html>`;

async function run(){
  fs.mkdirSync(out, {recursive:true});
  const browser = await chromium.launch();
  try{
    const page = await browser.newPage({offline:true,viewport:{width:1200,height:630}});
    await page.setContent(layout);
    for(const [lang,copy] of Object.entries(content)){
      const data = require("../docs/catalog"+(lang==="en"?"":"-"+lang)+".json");
      for(const product of data.products)for(const w of product.worksheets){
        const file = w.url.slice(site.length);
        if(!w.url.startsWith(site)||!/^[a-z-]+\.html$/.test(file))throw Error("Unexpected URL");
        const [index,color,rows] = themes[w.key];
        const [question,detail] = copy[index];
        const code = new QRCode(-1,level.Q);
        code.addData(w.url);
        code.make();
        const inputs = {lang, question,detail,color,rows,product:product.name.split(":")[0],
                        scan:copy[1],sampleName:copy[2],matrix:code.modules};
        await page.evaluate(d=>{
          document.documentElement.lang=d.lang;
          const node = s=>document.querySelector(s);
          for(const key of ["product","scan","sampleName"])node("#"+key).textContent=d[key];
          node("#language").textContent=d.lang.toUpperCase();
          node("h1").textContent=d.question;
          node("p").textContent=d.detail;
          node("aside").style.background=d.color;
          node("#sample").textContent=d.rows.join("\n");
          const section = node("section"), header = node("header"), footer = node("footer");
          const fits = ()=>section.getBoundingClientRect().height <
            footer.getBoundingClientRect().top-header.getBoundingClientRect().bottom-40;
          for(let size=76;size>=54;size-=2){
            node("h1").style.fontSize=size+"px";
            if(fits())break;
          }
          const c=node("canvas"), square=5;
          c.width=c.height=(d.matrix.length+8)*square;
          const ctx=c.getContext("2d");
          ctx.fillStyle="white";ctx.fillRect(0,0,c.width,c.height);
          ctx.fillStyle="#112724";
          d.matrix.forEach((row,i)=>row.forEach((on,j)=>{
            if(on)ctx.fillRect((j+4)*square,(i+4)*square,square,square);
          }));
          if(!fits()||document.body.scrollWidth>1200||document.body.scrollHeight>630||
            [...document.querySelectorAll("main *,aside *")].some(el=>el.scrollWidth>el.clientWidth+1 && el.clientWidth>0))
            throw Error("Layout overflow for "+d.lang+" "+d.product);
        },inputs);
        await page.screenshot({path:path.join(out,file.replace(/\.html$/, ".png"))});
      }
    }
  } finally { await browser.close(); }
}
run().catch(error=>{console.error(error);process.exitCode=1});
