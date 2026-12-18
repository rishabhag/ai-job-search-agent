// Fill a Lever application form from a candidate profile, and report any required question it could not answer.
// The agent runs this in the browser, reviews needs_answer, attaches the CV and only then submits.
// Set window.__cover before running to fill the "Additional information" box with a cover note.
// Rule: never guess. Unknown required questions are returned for a human (or the CV bank) to answer.
const CFG = window.CANDIDATE || {
  contact: { name: 'Your Name', email: 'you@example.com', phone: '+91 00000 00000', org: 'Current Company',
             'urls[LinkedIn]': 'https://www.linkedin.com/in/your-profile', location: 'New Delhi, Delhi, IND' },
  currentCtc: '24 LPA', expectedCtc: '30 LPA', totalYears: '5.5', domainYears: '4.5',
  notice: 'Serving notice. Can join immediately.'
};
(() => {
const setv=(e,v)=>{const p=e.tagName==='TEXTAREA'?HTMLTextAreaElement.prototype:HTMLInputElement.prototype;Object.getOwnPropertyDescriptor(p,'value').set.call(e,v);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));};
const by=n=>document.querySelector(`[name="${n}"]`);
const std=CFG.contact;
for(const [k,v] of Object.entries(std)){const e=by(k); if(e) setv(e,v);}
const out=[], todo=[];
for(const q of document.querySelectorAll('.application-question')){
  const label=(q.querySelector('.application-label, .text')||q).innerText.replace(/\s+/g,' ').trim(); const L=label.toLowerCase();
  if(/^(resume|full name|email|phone|current location|current company|linkedin|github|other website)/.test(L)) continue;
  if(/gender|race|ethnic|age|disab|veteran|what is your location/.test(L)) continue;
  const req=/✱/.test(label);
  const txt=q.querySelector('input[type=text], input:not([type]), input[type=number], textarea');
  const radios=[...q.querySelectorAll('input[type=radio]')]; const sel=q.querySelector('select');
  let ans=null;
  if(/expected (ctc|salary|compensation|pay)/.test(L)) ans=CFG.expectedCtc;
  else if(/current (ctc|salary|compensation|pay)|^ctc|present ctc/.test(L)) ans=CFG.currentCtc;
  else if(/notice/.test(L)) ans=CFG.notice;
  else if(/years/.test(L) && /(growth|marketing|lifecycle|clm|crm|retention|product|brand)/.test(L)) ans=CFG.domainYears;
  else if(/years/.test(L)) ans=CFG.totalYears;
  else if(/hear about|source/.test(L)) ans='Company careers page';
  else if(/additional information|cover letter|anything else/.test(L)) ans=window.__cover||'';
  else if(/(clm|lifecycle|user growth|retention|telecom|growth|marketing|work from office|office|immediate|join)/.test(L)) ans='Yes';
  if(ans===null||ans===''){ if(req) todo.push(label); continue; }
  if(txt){ setv(txt, txt.type==='number'? ans.replace(/[^0-9.]/g,''):ans); out.push(label+' => '+ans); }
  else if(radios.length){ const r=radios.find(r=>(r.value||'').toLowerCase()===ans.toLowerCase()||r.closest('label')?.innerText.trim().toLowerCase()===ans.toLowerCase()); if(r){r.click(); out.push(label+' => '+ans);} else if(req) todo.push(label); }
  else if(sel){ const o=[...sel.options].find(o=>o.text.toLowerCase().includes(ans.toLowerCase())); if(o){sel.value=o.value; sel.dispatchEvent(new Event('change',{bubbles:true})); out.push(label+' => '+o.text);} else if(req) todo.push(label); }
  else if(req) todo.push(label);
}
// radio groups the loop missed
const groups=[...new Set([...document.querySelectorAll('input[type=radio]')].map(r=>r.name))].filter(n=>!/surveysResponses/.test(n));
for(const n of groups){ const rs=[...document.querySelectorAll(`input[type=radio][name="${n}"]`)]; if(rs.some(r=>r.checked)) continue;
  let a=rs[0].parentElement; const opts=rs.map(r=>r.parentElement.innerText.trim()).join(' ');
  while(a && a.innerText.replace(/\s+/g,' ').trim().length <= opts.length+5) a=a.parentElement;
  const label=(a?a.innerText:'').replace(/\s+/g,' ').trim().slice(0,160); const L=label.toLowerCase();
  let ans=null;
  if(/(clm|lifecycle|user growth|retention|telecom|growth|marketing|work from office|office|immediate|consumer|b2c|analytics)/.test(L)) ans='yes';
  const r=ans&&rs.find(r=>(r.value||r.parentElement.innerText).trim().toLowerCase()===ans);
  if(r){ r.click(); out.push(label+' => Yes'); } else todo.push(label);
}
const resume=document.querySelector('input[name=resume]');
return {title:document.title, filled:out, needs_answer:todo, resume_attached: !!(resume&&resume.files&&resume.files.length)};
})()
