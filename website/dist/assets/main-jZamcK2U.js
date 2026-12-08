(function(){const s=document.createElement("link").relList;if(s&&s.supports&&s.supports("modulepreload"))return;for(const o of document.querySelectorAll('link[rel="modulepreload"]'))i(o);new MutationObserver(o=>{for(const a of o)if(a.type==="childList")for(const c of a.addedNodes)c.tagName==="LINK"&&c.rel==="modulepreload"&&i(c)}).observe(document,{childList:!0,subtree:!0});function e(o){const a={};return o.integrity&&(a.integrity=o.integrity),o.referrerPolicy&&(a.referrerPolicy=o.referrerPolicy),o.crossOrigin==="use-credentials"?a.credentials="include":o.crossOrigin==="anonymous"?a.credentials="omit":a.credentials="same-origin",a}function i(o){if(o.ep)return;o.ep=!0;const a=e(o);fetch(o.href,a)}})();async function P(){const t=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!t.ok)throw new Error(`HTTP ${t.status}`);const s=await t.json();if(s.schema!==1||!Array.isArray(s.claims))throw new Error("unexpected data shape");return s}function D(t,s){try{const e=localStorage.getItem(t);if(!e)return s;const i=JSON.parse(e);return typeof i=="object"&&i!==null?{...s,...i}:s}catch{return s}}function F(t,s){try{localStorage.setItem(t,JSON.stringify(s))}catch{}}const C=window.matchMedia("(prefers-reduced-motion: reduce)");class I{constructor(s,e,i,o){this.steps=s,this.intervalMs=e,this.onStep=i,this.onState=o,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(C.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(s){this.step=Math.max(0,Math.min(s,this.steps-1)),this.onStep(this.step)}stop(s){window.clearInterval(this.timer),this.timer=void 0,this.onState(s)}}function J(t,s,e,i){const o={schema:1,package_version:e.package_version,data_sha256:e.data_sha256,claim_ids:i,exported_at:new Date().toISOString(),...s},a=new Blob([JSON.stringify(o,null,1)],{type:"application/json"}),c=document.createElement("a");c.href=URL.createObjectURL(a),c.download=t,c.click(),URL.revokeObjectURL(c.href)}const B="conllpp-recall-desk",N={conll2003:"CoNLL-2003 test",conllpp:"CoNLL++"},f=document.querySelector("#status"),j=document.querySelector("#error"),w=document.querySelector("#app");function b(t){return t.replace(/[&<>"]/g,s=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[s])}const h=t=>t.toLocaleString("en-US");function x(t,s){return s===0?"no mentions":`${(100*t/s).toFixed(1)}%`}function u(t,s){const[e,i]=s.split(":");if(e==="set"&&(i==="conll2003"||i==="conllpp"))return{label:`Whole ${N[i]} cohort`,counts:t.sets[i].counts,set:i,position:null};if((e==="conll2003"||e==="conllpp")&&/^\d+$/.test(i)){const o=Number(i),a=t.per_document[e];if(o>=0&&o<a.length)return{label:`${N[e]} document ${o+1} of ${a.length}`,counts:a[o],set:e,position:o}}return null}function U(t,s){const e=["conllpp","conll2003"].map(o=>{const a=t.per_document[o].map((c,p)=>`<option value="${o}:${p}">${N[o]} document ${p+1}: ${h(c.n_gold)} gold mentions, ${h(c.gold_unseen)} unseen</option>`).join("");return`<optgroup label="${N[o]} documents">${a}</optgroup>`});return(s?'<optgroup label="Whole cohorts"><option value="set:conll2003">Whole CoNLL-2003 test cohort</option><option value="set:conllpp">Whole CoNLL++ cohort</option></optgroup>':"")+e.join("")}function H(t){const s=new Map(t.claims.map(n=>[n.id,n.display_values])),e=(n,d)=>{const l=s.get(n);if(!l||l[d]===void 0)throw new Error(`missing display value ${n}[${d}]`);return l[d]},i=t.per_document.conllpp,a=`conllpp:${i.reduce((n,d,l)=>d.gold_unseen>i[n].gold_unseen?l:n,0)}`,c=u(t,a),p=(n,d,l,r,v)=>{const _=Math.max(0,Math.min(100,(parseFloat(l)-70)/30*100)),y=v?`<span class="tick" style="left:calc(${(parseFloat(v)-70)/30*100}% - 1px)" title="reweighted control"></span>`:"";return`<div class="lrow" data-row><span class="label">${n} <span class="tag ${r==="unseen"?"unseen":""}">${d}</span></span>
      <span class="barcell"><span class="track" aria-hidden="true"><span class="bar ${r}" style="width:${_}%"></span>${y}</span><span class="value">${l}</span></span></div>`};w.innerHTML=`
  <div class="lede">
    <div>
      <p class="dateline">Question</p>
      <h1>When a CoNLL-2003 tagger reads CoNLL++, is the recall drop only about new names?</h1>
      <p>Liu and Ritter (ACL 2023) built CoNLL++, newer Reuters news annotated the CoNLL-2003 way, and retested taggers trained on CoNLL-2003. They report F1 changes of ${e("C11",0)} for mBERT and ${e("C11",1)} for BERT-Large and trace most loss to temporal drift, not to years of reuse of the old test set.</p>
      <p>CoNLL++ also holds more names the tagger never saw in training. We asked how much of one tagger's recall drop is left once that mix is held fixed.</p>
      <p><a class="action" href="#desk" id="open-saved">Open the saved case in the document desk</a></p>
    </div>
    <div class="card" aria-labelledby="result-h">
      <p class="dateline" style="margin-top:0">Our result, dslim/bert-base-NER</p>
      <h2 id="result-h">Recall drop left with the unseen share held fixed</h2>
      <p class="big">${e("C1",0)} <span class="unit">recall points, ${e("C1",1)} interval ${e("C1",2)} to ${e("C1",3)}</span></p>
      <p>Out of a total drop of ${e("C3",0)} points: recall went from ${e("C3",1)} (${e("C3",2)} of ${e("C3",3)} gold entities) to ${e("C3",4)} (${e("C3",5)} of ${e("C3",6)}). The lower bound clears the ${e("C2",0)} point threshold set before the run.</p>
      <p><strong>Control:</strong> CoNLL-2003 recall reweighted to the CoNLL++ unseen share is ${e("C7",0)}, against ${e("C7",1)} measured on CoNLL++.</p>
      <p class="muted"><strong>Saved case:</strong> ${b(c.label)}, ${c.counts.gold_unseen} of ${c.counts.n_gold} gold mentions unseen, unseen recall ${x(c.counts.hit_unseen,c.counts.gold_unseen)}.</p>
    </div>
  </div>

  <section aria-labelledby="paper-h">
    <p class="dateline">The paper</p>
    <h2 id="paper-h">The paper: CoNLL-2003 taggers retested on CoNLL++</h2>
    <p>The authors collected Reuters articles matched to the CoNLL-2003 test set in source, calendar dates and token count, labelled them with the CoNLL-2003 guidelines, and fine-tuned many taggers on CoNLL-2003 train. Each model gets entity F1 on both test sets and a percentage change. Their reported changes for the two BERT rows closest to our checkpoint are ${e("C11",0)} (mBERT) and ${e("C11",1)} (BERT-Large), averaged over ${e("C14",0)} fine-tuning runs on the original test file.</p>
  </section>

  <section aria-labelledby="repro-h">
    <p class="dateline">Our reproduction</p>
    <h2 id="repro-h">Reproduction with one public BERT-base checkpoint and the non-tabular test file</h2>
    <p>We did not train. We ran the public dslim/bert-base-NER checkpoint on the repository's CoNLL-2003 test file with tabular rows removed and on CoNLL++. Entity F1 is ${e("C10",0)} on CoNLL-2003 and ${e("C10",1)} on CoNLL++, a change of ${e("C10",2)} (interval ${e("C10",3)} to ${e("C10",4)}).</p>
    <p>That is a larger drop than the paper's BERT rows. The setup differs in three ways: a single third-party checkpoint, not a Table 5 model; no seed average; a different CoNLL-2003 test file. We read it as a difference in setup, not a failed replication. The direction matches: F1 falls on CoNLL++.</p>
  </section>

  <section aria-labelledby="ext-h">
    <p class="dateline">Our extension</p>
    <h2 id="ext-h">Extension on the same checkpoint: recall by seen and unseen mentions</h2>
    <p>A gold mention is <span class="tag">[SEEN]</span> if the same string with the same type appears in CoNLL-2003 train, otherwise <span class="tag unseen">[UNSEEN]</span>. Unseen mentions are ${e("C6",0)} of gold on CoNLL-2003 (${e("C6",1)} of ${e("C6",2)}) and ${e("C6",3)} on CoNLL++ (${e("C6",4)} of ${e("C6",5)}). The cohort is ${e("C5",0)} of ${e("C5",1)} CoNLL-2003 documents and ${e("C5",2)} of ${e("C5",3)} CoNLL++ documents; the other ${e("C5",4)} and ${e("C5",5)} were a development slice used before the protocol was sealed.</p>
    <figure class="card" style="margin:0">
      <figcaption><h3>Recall on each test set, by mention type (axis 70% to 100%)</h3></figcaption>
      <div class="ledger" id="ledger">
        ${p("CoNLL-2003, seen","[SEEN]",e("C8",0),"seen")}
        ${p("CoNLL++, seen","[SEEN]",e("C8",3),"seen")}
        ${p("CoNLL-2003, unseen","[UNSEEN]",e("C8",7),"unseen")}
        ${p("CoNLL++, unseen","[UNSEEN]",e("C8",10),"unseen")}
        ${p("CoNLL++, all mentions","[ALL]",e("C7",1),"overall",e("C7",0))}
      </div>
      <div class="axis-row" aria-hidden="true"><span></span><span class="axis"><span>70%</span><span>80%</span><span>90%</span><span>100%</span></span><span></span></div>
      <p class="muted" style="margin-top:12px">Seen recall fell ${e("C8",6)} points and unseen recall fell ${e("C8",13)} points. On the last row the blue tick is the control, CoNLL-2003 recall reweighted to the CoNLL++ unseen share (${e("C7",0)}); the gap from the tick to the bar end is the ${e("C1",0)} point drop left over. Bucket drops have no intervals.</p>
      <div class="controls"><button type="button" id="play">Walk through the rows</button><button type="button" id="pause">Pause</button><span id="playstate" class="muted" aria-live="polite">paused</span></div>
    </figure>
    <p>The mix part, the drop explained by more unseen names, is ${e("C4",0)} points, about ${e("C4",1)} of the drop. So for this tagger, recall falls inside both buckets, mostly among unseen names; the new mix alone does not carry it. This does not show that time is the cause.</p>
    <p>Checks: seen minus unseen recall on CoNLL-2003 is ${e("C9",0)} points (interval ${e("C9",1)} to ${e("C9",2)}), computed after the run from its counts. An independent validator passed ${e("C12",0)} of ${e("C12",0)} checks and rejected ${e("C12",1)} of ${e("C12",1)} planted corruptions; a clean rerun compared ${e("C12",2)} fields with ${e("C12",3)} differences.</p>
  </section>

  <section aria-labelledby="desk-h" id="desk" tabindex="-1">
    <p class="dateline">Application</p>
    <h2 id="desk-h">Document desk: one test document's seen and unseen counts</h2>
    <p>Pick a real document from either cohort, read its counts, compare it with another document or a whole cohort, and download the comparison as a case record. Counts come from the validated per-document run file; document text is not shown because the test data is not ours to redistribute.</p>
    <div class="desk">
      <div class="card">
        <div class="field"><label for="case-a">Case</label><select id="case-a">${U(t,!1)}</select></div>
        <h3 id="case-a-title"></h3>
        <div id="case-a-body"></div>
      </div>
      <div class="card">
        <div class="field"><label for="case-b">Compare with</label><select id="case-b">${U(t,!0)}</select></div>
        <h3 id="case-b-title"></h3>
        <div id="case-b-body"></div>
      </div>
    </div>
    <p id="compare-line" aria-live="polite"></p>
    <div class="controls"><button type="button" class="primary" id="export">Download case record</button><span class="muted">Checked by tools/check_export.py against the bundled data.</span></div>
  </section>

  <section aria-label="Details">
    <details><summary>Methods and limits</summary><ul>
      <li>Recall is entity-level with conlleval chunk rules in our own scorer, checked against seqeval on a hand-made case.</li>
      <li>Seen means an exact string and type match in CoNLL-2003 train; partial overlap and context are ignored.</li>
      <li>Intervals are document bootstrap intervals over the cohort.</li>
      <li>The first endpoint, the mix share ratio, had a development-slice interval of ${e("C13",0)} to ${e("C13",1)} and was replaced before the seal.</li>
      <li>One checkpoint trained by a third party with an undocumented procedure; no seeds to average.</li>
    </ul></details>
    <details><summary>Not run</summary><p>${b(t.claims.find(n=>n.id==="C14").text)}</p></details>
    <details><summary>Evidence</summary><ul>${t.claims.map(n=>`<li><span class="tag">${n.id}</span> ${b(n.text)}</li>`).join("")}</ul></details>
    <details><summary>Sources and licenses</summary><ul>
      <li>Liu and Ritter, "Do CoNLL-2003 Named Entity Taggers Still Work Well in 2023?", ACL 2023, <a href="https://arxiv.org/abs/2212.09747v2">arXiv 2212.09747v2</a>.</li>
      <li>CoNLL++ data, <a href="https://github.com/ShuhengL/acl2023_conllpp">ShuhengL/acl2023_conllpp</a>: no license file, used for replication as its README invites, not redistributed. Only aggregate and per-document counts appear here.</li>
      <li>Tagger: <a href="https://huggingface.co/dslim/bert-base-NER">dslim/bert-base-NER</a>, MIT license.</li>
      <li>Design review used Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      <li>Data file sha256 <span class="tag hash">${b(t.data_sha256)}</span>, version ${b(t.package_version)}.</li>
    </ul></details>
  </section>`;const m=document.querySelector("#case-a"),g=document.querySelector("#case-b"),L=D(B,{a,b:"set:conll2003"});m.value=u(t,String(L.a))&&!String(L.a).startsWith("set:")?String(L.a):a,g.value=u(t,String(L.b))?String(L.b):"set:conll2003";const k=(n,d)=>{const l=u(t,d);document.querySelector(`#case-${n}-title`).textContent=l.label;const r=l.counts,v=(_,y,M)=>`<li>${_} found ${h(y)} of ${h(M)}, recall ${x(y,M)}</li>`;document.querySelector(`#case-${n}-body`).innerHTML=`<ul class="counts">
      ${v('<span class="tag">[SEEN]</span>',r.hit_seen,r.gold_seen)}
      ${v('<span class="tag unseen">[UNSEEN]</span>',r.hit_unseen,r.gold_unseen)}
      ${v("All mentions:",r.hit_seen+r.hit_unseen,r.n_gold)}
      </ul><p class="muted">Unseen share: ${x(r.gold_unseen,r.n_gold)} of gold.</p>`},$=()=>{k("a",m.value),k("b",g.value);const n=u(t,m.value).counts,d=u(t,g.value).counts,l=n.gold_unseen-n.hit_unseen,r=d.gold_unseen-d.hit_unseen;document.querySelector("#compare-line").textContent=`Unseen mentions missed: ${h(l)} of ${h(n.gold_unseen)} in the case, ${h(r)} of ${h(d.gold_unseen)} in the comparison.`,F(B,{a:m.value,b:g.value})};m.addEventListener("change",$),g.addEventListener("change",$),$(),document.querySelector("#open-saved").addEventListener("click",()=>{m.value=a,$()}),document.querySelector("#export").addEventListener("click",()=>{const n=u(t,m.value),d=u(t,g.value),l=r=>({set:r.set,position:r.position,label:r.label,counts:r.counts});J("conllpp-case-record.json",{case:l(n),compare:l(d)},t,["C3","C6","C8"])});const T=[...document.querySelectorAll("#ledger [data-row]")],R=document.querySelector("#play"),O=document.querySelector("#pause"),A=document.querySelector("#playstate"),S=n=>T.forEach((d,l)=>d.classList.toggle("dim",n!==null&&l!==n)),E=new I(T.length,900,n=>S(n),n=>{A.textContent=n,n==="done"&&S(null)});R.addEventListener("click",()=>{E.reset(),E.play()}),O.addEventListener("click",()=>E.pause());const q=()=>{R.hidden=C.matches,O.hidden=C.matches,A.hidden=C.matches,C.matches&&S(null)};C.addEventListener("change",q),q()}async function W(){f.hidden=!1,f.setAttribute("aria-busy","true"),f.textContent="Loading saved results",j.hidden=!0;try{const t=await P();if(!t.sets||!t.per_document)throw new Error("unexpected data shape");H(t),w.hidden=!1,w.setAttribute("data-ready",""),f.setAttribute("aria-busy","false"),f.textContent="Saved results loaded"}catch{w.hidden=!0,f.setAttribute("aria-busy","false"),f.textContent="",j.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{W()});W();
