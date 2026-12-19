// Copyright (c) 2026 Swaroop Gurivilli. All rights reserved.
{
const $=i=>document.getElementById(i);
const F={time:"Open visit times",doctor:"Doctor's name",reason:"Reason for visit",meds:"Medications",dx:"Diagnoses",bill:"Last bill amount",plan:"Insurance plan",labs:"Lab results",home:"Home address"};
// asks: what the assistant requests. may: what its job allows. miss: what it says when Maya withholds a field.
const A={
 sched:{name:"Scheduling assistant",job:"Book a follow-up visit",asks:["time","doctor","reason","meds","dx"],may:["time","doctor"],
  done:"You're booked with Dr. Rivera, January 12 at 9:30 am.",
  miss:{time:"I can't see open times, so the front desk will call you to book.",doctor:"I held January 12 at 9:30 am. The front desk will confirm who you'll see."},
  tip:"Dr. Rivera only treats diabetes, so the name alone gives Maya's condition away. Try not sharing it."},
 bill:{name:"Billing assistant",job:"Explain the last bill",asks:["bill","plan","dx","labs"],may:["bill","plan"],
  done:"Your share of the last visit is $40, after insurance.",
  miss:{bill:"I can't see the bill, so the billing office will call you.",plan:"The bill shows $40. I can't tell whether insurance has paid its part."},
  tip:"Explaining a bill doesn't take lab results, so the gateway refused them."},
 ride:{name:"Ride assistant",job:"Arrange a ride to the visit",asks:["home","time","doctor","meds"],may:["home","time"],
  done:"Your ride picks you up at home at 8:50 am on January 12.",
  miss:{home:"Your ride is set for 8:50 am. The driver will call to ask where to meet you.",time:"The clinic will call the driver to set a pickup time."},
  tip:"A driver needs an address and a time, not a medication list."}
};
const KEY="ai-receipt-v1";
let S,view=0;
const no=(a,f)=>S.rules.some(r=>r.a===a&&r.f===f);
// The gateway: Maya's answers first, then the job's allowed list. Everything else is blocked.
function gateway(a){
 const g=A[a],refused=g.asks.filter(f=>no(a,f));
 const saw=g.asks.filter(f=>g.may.includes(f)&&!refused.includes(f));
 const blocked=g.asks.filter(f=>!g.may.includes(f)&&!refused.includes(f));
 return {a,at:Date.now(),saw,blocked,refused};
}
const fresh=()=>{S={a:"sched",rules:[],log:[]};S.log=[gateway("sched")]};
const own=Object.hasOwn;
const good=d=>d&&own(A,d.a)&&Array.isArray(d.rules)&&Array.isArray(d.log)&&d.log.length&&d.rules.every(r=>own(A,r.a)&&own(F,r.f))&&d.log.every(r=>own(A,r.a)&&Number.isFinite(r.at)&&[r.saw,r.blocked,r.refused].every(l=>Array.isArray(l)&&l.every(f=>own(F,f))));
try{const d=JSON.parse(localStorage.getItem(KEY));good(d)?S=d:fresh()}catch{fresh()}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch{}};
const when=t=>new Date(Number(t)).toLocaleString("en-US",{month:"short",day:"numeric",hour:"numeric",minute:"2-digit"});
const part=(h,l,row)=>l.length?`<h3>${h}</h3><ul>${l.map(row).join("")}</ul>`:"";

function draw(isNew){
 $("pick").innerHTML=Object.entries(A).map(([k,g])=>`<button data-a="${k}" aria-pressed="${k===S.a}">${g.name}<span>${g.job}</span></button>`).join("");
 const ran=S.log.some(r=>r.a===S.a);
 $("run").textContent=ran?"Run it again":"Run the assistant";
 const r=S.log[view],g=A[r.a],latest=view===S.log.findIndex(x=>x.a===r.a);
 const short=g.may.find(f=>r.refused.includes(f));
 $("paper").innerHTML=`<h2>AI receipt</h2><p class="when">${g.name}<br>${g.job}<br>${when(r.at)}</p>`
 +part("It saw",r.saw,f=>{const off=no(r.a,f);return `<li class="${off?"off":""}"><span class="n">${F[f]}</span>${latest?`<button data-f="${f}" data-g="${r.a}" aria-pressed="${off}" aria-label="Don't share: ${F[f]}">${off?"Undo":"Don't share"}</button>`:""}</li>`})
 +part("It asked, we blocked",r.blocked,f=>`<li class="s"><span>${F[f]}</span><span class="x">Blocked</span></li>`)
 +part("You said no, we didn't share",r.refused,f=>`<li class="s"><span>${F[f]}</span><span class="ok">Kept private</span></li>`)
 +`<p class="say">Assistant: “${short?g.miss[short]:g.done}”</p>`;
 const wait=latest&&r.saw.some(f=>no(r.a,f));
 $("tip").innerHTML=!latest?"This is an older receipt. It shows what happened then.":wait?"<b>Saved as a rule.</b> It can't undo what was already seen. Run the assistant again to see it followed.":r.refused.length?"<b>The rule held.</b> The assistant asked again and the gateway said no.":g.tip;
 $("rules").innerHTML=S.rules.map((x,i)=>`<li><span>Don't share <b>${F[x.f].toLowerCase()}</b> with the ${A[x.a].name.toLowerCase()}</span><button data-r="${i}">Remove</button></li>`).join("")||"<li>No rules yet. Tap Don't share on a receipt.</li>";
 const rest=S.log.map((x,i)=>[x,i]).filter(([,i])=>i!==view);
 $("old").innerHTML=rest.map(([x,i])=>`<li><button class="old" data-v="${i}">${A[x.a].name}<span>${when(x.at)}, saw ${x.saw.length}, withheld ${x.blocked.length+x.refused.length}</span></button></li>`).join("")||"<li>Each run adds one here.</li>";
 const p=$("paper");p.classList.remove("new");
 if(isNew){void p.offsetWidth;p.classList.add("new")}
 save();
}
const show=()=>$("out").scrollIntoView({block:"start",behavior:matchMedia("(prefers-reduced-motion:reduce)").matches?"auto":"smooth"});
$("pick").onclick=e=>{const b=e.target.closest("[data-a]");if(!b)return;S.a=b.dataset.a;const i=S.log.findIndex(r=>r.a===S.a);if(i>=0)view=i;draw();document.querySelector(`[data-a="${S.a}"]`).focus()};
$("run").onclick=()=>{S.log.unshift(gateway(S.a));S.log.length=Math.min(S.log.length,12);view=0;draw(true);show()};
$("paper").onclick=e=>{const b=e.target.closest("[data-f]");if(!b)return;const{f,g}=b.dataset;
 if(no(g,f))S.rules=S.rules.filter(r=>!(r.a===g&&r.f===f));else S.rules.push({a:g,f});
 S.a=g;draw();document.querySelector(`[data-f="${f}"]`)?.focus()};
$("rules").onclick=e=>{const b=e.target.closest("[data-r]");if(b){S.rules.splice(+b.dataset.r,1);draw()}};
$("old").onclick=e=>{const b=e.target.closest("[data-v]");if(b){view=+b.dataset.v;S.a=S.log[view].a;draw();show()}};
$("reset").onclick=()=>{fresh();view=0;draw();scrollTo(0,0)};
draw();
}
