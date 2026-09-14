"use strict";

const $ = (id) => document.getElementById(id);
const ids = ["cost", "capacity", "congestion", "prior", "discipline", "seller-noise", "buyer-noise"];
let lastRun = null;

function mulberry32(seed) {
  return function () {
    let t = seed += 0x6D2B79F5;
    t = Math.imul(t ^ t >>> 15, t | 1);
    t ^= t + Math.imul(t ^ t >>> 7, t | 61);
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function normal(rng) {
  const u = Math.max(rng(), 1e-12), v = rng();
  return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
}
function logistic(z) { return 1 / (1 + Math.exp(-Math.max(-40, Math.min(40, z)))); }
function erf(x) {
  const sign = x < 0 ? -1 : 1, a = Math.abs(x), t = 1 / (1 + .3275911 * a);
  const y = 1 - (((((1.061405429*t - 1.453152027)*t + 1.421413741)*t - .284496736)*t + .254829592)*t)*Math.exp(-a*a);
  return sign * y;
}
function lognormalCdf(r) { return r <= 0 ? 0 : .5 * (1 + erf(Math.log(r) / (.2 * Math.SQRT2))); }
function lognormalPdf(r) { return r <= 0 ? 0 : Math.exp(-.5 * Math.pow(Math.log(r)/.2, 2)) / (r * .2 * Math.sqrt(2*Math.PI)); }
function audit(x, A, pi, lambda) { const M = pi + (1-pi)*x; return A / (A + lambda*M); }
function posterior(x, pi) { return pi / (pi + (1-pi)*x); }
function powerDemand(mu, alpha) { return Math.pow(Math.max(0, Math.min(1, mu)), alpha); }

function components(x, c, A, pi, lambda, alpha) {
  x = Math.max(1e-9, Math.min(1, x));
  const M = pi + (1-pi)*x, q = audit(x,A,pi,lambda), s = 1-q, mu = posterior(x,pi);
  const D = powerDemand(mu,alpha), H = s*D, r = H <= 1e-12 ? Infinity : c/H;
  const survival = Math.max(1e-12, 1-lognormalCdf(r));
  const EF = Number.isFinite(r) ? r*lognormalPdf(r)/survival : 0;
  const qx = -A*lambda*(1-pi)/Math.pow(A+lambda*M,2);
  const EC = x*(-qx)/Math.max(1e-12,s);
  const EB = alpha*(1-pi)*x/M;
  const slope = EF*(EC-EB);
  return {EF,EC,EB,Delta: Math.abs(1-slope)<1e-10 ? Infinity : 1/(1-slope)};
}

function simulate(p) {
  const rng = mulberry32(p.seed >>> 0), periods = [], n = p.population;
  let envX = .1;
  for (let period=1; period<=20; period++) {
    const q = audit(envX,p.capacity,p.prior,p.congestion);
    const muExpected = posterior(envX,p.prior), expectedD = powerDemand(muExpected,p.discipline);
    let low=0, attempts=0, surviving=0, goodDisplayed=0, badDisplayed=0;
    for (let i=0;i<n;i++) {
      const high = rng() < p.prior;
      if (high) { if (rng() >= q) goodDisplayed++; continue; }
      low++;
      const value = Math.exp(.2*normal(rng));
      const utility = value*(1-q)*expectedD-p.cost;
      const tries = p.sellerNoise===0 ? utility>=0 : rng()<logistic(utility/p.sellerNoise);
      if (tries) {
        attempts++;
        const survives = rng()>=q;
        if (survives) { surviving++; badDisplayed++; }
      }
    }
    const observedMu = goodDisplayed+badDisplayed ? goodDisplayed/(goodDisplayed+badDisplayed) : p.prior;
    let purchases=0;
    for (let i=0;i<n;i++) {
      const threshold = Math.pow(rng(),1/p.discipline);
      const surplus = observedMu-threshold;
      const buys = p.buyerNoise===0 ? surplus>=0 : rng()<logistic(surplus/p.buyerNoise);
      if (buys) purchases++;
    }
    const x = low ? attempts/low : 0, s = attempts ? surviving/attempts : 0, D = purchases/n;
    periods.push({period,x,s,D,mu:observedMu,environment_x:envX});
    envX=.65*envX+.35*x;
  }
  const mean = key => periods.reduce((sum,row)=>sum+row[key],0)/periods.length;
  const x=mean("x"), forces=components(mean("environment_x"),p.cost,p.capacity,p.prior,p.congestion,p.discipline);
  return {model_version:"m8.5-browser-0.1.0",seed:p.seed,configuration:p,periods,summary:{x,s:mean("s"),D:mean("D"),mu:mean("mu"),...forces}};
}

function params() { return {cost:+$("cost").value,capacity:+$("capacity").value,congestion:+$("congestion").value,prior:+$("prior").value,discipline:+$("discipline").value,sellerNoise:+$("seller-noise").value,buyerNoise:+$("buyer-noise").value,population:+$("population").value,seed:+$("seed").value}; }
function fmt(v) { return Number.isFinite(v) ? v.toFixed(3) : "∞"; }
function drawChart(rows) {
  const c=$("chart"), dpr=window.devicePixelRatio||1, rect=c.getBoundingClientRect(); c.width=rect.width*dpr; c.height=Math.max(240,rect.width*.38)*dpr;
  const ctx=c.getContext("2d"); ctx.scale(dpr,dpr); const w=rect.width,h=c.height/dpr,pad={l:38,r:14,t:18,b:28};
  ctx.clearRect(0,0,w,h); ctx.strokeStyle="#d4cfc3"; ctx.lineWidth=1; ctx.font="10px Inter, sans-serif"; ctx.fillStyle="#66716c";
  for(let i=0;i<=4;i++){const y=pad.t+(h-pad.t-pad.b)*i/4;ctx.beginPath();ctx.moveTo(pad.l,y);ctx.lineTo(w-pad.r,y);ctx.stroke();ctx.fillText((1-i/4).toFixed(2),3,y+3)}
  [["x","#e56b3f"],["D","#176b50"],["mu","#2e5d86"]].forEach(([key,color])=>{ctx.strokeStyle=color;ctx.lineWidth=2.25;ctx.beginPath();rows.forEach((r,i)=>{const x=pad.l+i*(w-pad.l-pad.r)/(rows.length-1),y=pad.t+(1-r[key])*(h-pad.t-pad.b);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});ctx.stroke()});
  ctx.fillStyle="#66716c";ctx.fillText("1",pad.l,h-8);ctx.fillText(String(rows.length),w-pad.r-12,h-8);
}
function render(run) {
  lastRun=run; const s=run.summary; ["x","s","D","mu"].forEach(k=>$(k).textContent=fmt(s[k])); $("EF").textContent=fmt(s.EF);$("EC").textContent=fmt(s.EC);$("EB").textContent=fmt(s.EB);$("Delta").textContent=fmt(s.Delta);
  $("run-caption").textContent=`Seed ${run.seed} · 20 adaptive periods · ${(2*run.configuration.population).toLocaleString()} agents`;
  const balance=s.EC-s.EB, feedback=s.EF*balance; $("interpretation").textContent = balance>0 ? `Verification congestion exceeds buyer discipline by ${balance.toFixed(3)}. Seller response produces ${feedback>=0?"reinforcing":"dampening"} local feedback.` : `Buyer discipline exceeds verification congestion by ${Math.abs(balance).toFixed(3)}, creating a stabilizing force against deceptive entry.`;
  drawChart(run.periods);
}
ids.forEach(id=>$(id).addEventListener("input",()=>$(id+"-value").textContent=(+$(id).value).toFixed(2)));
$("controls").addEventListener("submit",e=>{e.preventDefault();render(simulate(params()))});
$("download").addEventListener("click",()=>{if(!lastRun)return;const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([JSON.stringify(lastRun,null,2)],{type:"application/json"}));a.download=`veritas-seed-${lastRun.seed}.json`;a.click();URL.revokeObjectURL(a.href)});
window.addEventListener("resize",()=>lastRun&&drawChart(lastRun.periods));
render(simulate(params()));
