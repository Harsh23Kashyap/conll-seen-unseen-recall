import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type SetName = "conll2003" | "conllpp";
interface Counts { gold_seen: number; gold_unseen: number; hit_seen: number; hit_unseen: number; n_gold: number }
interface Data extends StudyData {
  sets: Record<SetName, { documents: number; counts: Counts }>;
  per_document: Record<SetName, Counts[]>;
}

const PREFS_KEY = "conllpp-recall-desk";
const SET_LABEL: Record<SetName, string> = { conll2003: "CoNLL-2003 test", conllpp: "CoNLL++" };
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function esc(s: string): string {
  return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);
}

const n = (x: number): string => x.toLocaleString("en-US");

function pct(hit: number, gold: number): string {
  return gold === 0 ? "no mentions" : `${((100 * hit) / gold).toFixed(1)}%`;
}

// A case key is "set:<name>" for a whole cohort or "<name>:<position>" for one document in file order.
function resolveCase(data: Data, key: string): { label: string; counts: Counts; set: SetName; position: number | null } | null {
  const [a, b] = key.split(":");
  if (a === "set" && (b === "conll2003" || b === "conllpp")) return { label: `Whole ${SET_LABEL[b]} cohort`, counts: data.sets[b].counts, set: b, position: null };
  if ((a === "conll2003" || a === "conllpp") && /^\d+$/.test(b)) {
    const i = Number(b);
    const rows = data.per_document[a];
    if (i >= 0 && i < rows.length) return { label: `${SET_LABEL[a]} document ${i + 1} of ${rows.length}`, counts: rows[i], set: a, position: i };
  }
  return null;
}

function options(data: Data, withSets: boolean): string {
  const groups = (["conllpp", "conll2003"] as SetName[]).map((s) => {
    const rows = data.per_document[s].map((c, i) => `<option value="${s}:${i}">${SET_LABEL[s]} document ${i + 1}: ${n(c.n_gold)} gold mentions, ${n(c.gold_unseen)} unseen</option>`).join("");
    return `<optgroup label="${SET_LABEL[s]} documents">${rows}</optgroup>`;
  });
  const sets = withSets ? `<optgroup label="Whole cohorts"><option value="set:conll2003">Whole CoNLL-2003 test cohort</option><option value="set:conllpp">Whole CoNLL++ cohort</option></optgroup>` : "";
  return sets + groups.join("");
}

function render(data: Data): void {
  const claim = new Map(data.claims.map((c) => [c.id, c.display_values]));
  const v = (id: string, i: number): string => {
    const vals = claim.get(id);
    if (!vals || vals[i] === undefined) throw new Error(`missing display value ${id}[${i}]`);
    return vals[i];
  };
  const pp = data.per_document.conllpp;
  const saved = pp.reduce((best, c, i) => (c.gold_unseen > pp[best].gold_unseen ? i : best), 0);
  const savedKey = `conllpp:${saved}`;
  const savedCase = resolveCase(data, savedKey)!;

  const bar = (label: string, tag: string, value: string, cls: string, tick?: string): string => {
    const w = Math.max(0, Math.min(100, ((parseFloat(value) - 70) / 30) * 100));
    const t = tick ? `<span class="tick" style="left:calc(${((parseFloat(tick) - 70) / 30) * 100}% - 1px)" title="reweighted control"></span>` : "";
    return `<div class="lrow" data-row><span class="label">${label} <span class="tag ${cls === "unseen" ? "unseen" : ""}">${tag}</span></span>
      <span class="barcell"><span class="track" aria-hidden="true"><span class="bar ${cls}" style="width:${w}%"></span>${t}</span><span class="value">${value}</span></span></div>`;
  };

  app.innerHTML = `
  <div class="lede">
    <div>
      <p class="dateline">Question</p>
      <h1>When a CoNLL-2003 tagger reads CoNLL++, is the recall drop only about new names?</h1>
      <p>Liu and Ritter (ACL 2023) built CoNLL++, newer Reuters news annotated the CoNLL-2003 way, and retested taggers trained on CoNLL-2003. They report F1 changes of ${v("C11", 0)} for mBERT and ${v("C11", 1)} for BERT-Large and trace most loss to temporal drift, not to years of reuse of the old test set.</p>
      <p>CoNLL++ also holds more names the tagger never saw in training. We asked how much of one tagger's recall drop is left once that mix is held fixed.</p>
      <p><a class="action" href="#desk" id="open-saved">Open the saved case in the document desk</a></p>
    </div>
    <div class="card" aria-labelledby="result-h">
      <p class="dateline" style="margin-top:0">Our result, dslim/bert-base-NER</p>
      <h2 id="result-h">Recall drop left with the unseen share held fixed</h2>
      <p class="big">${v("C1", 0)} <span class="unit">recall points, ${v("C1", 1)} interval ${v("C1", 2)} to ${v("C1", 3)}</span></p>
      <p>Out of a total drop of ${v("C3", 0)} points: recall went from ${v("C3", 1)} (${v("C3", 2)} of ${v("C3", 3)} gold entities) to ${v("C3", 4)} (${v("C3", 5)} of ${v("C3", 6)}). The lower bound clears the ${v("C2", 0)} point threshold set before the run.</p>
      <p><strong>Control:</strong> CoNLL-2003 recall reweighted to the CoNLL++ unseen share is ${v("C7", 0)}, against ${v("C7", 1)} measured on CoNLL++.</p>
      <p class="muted"><strong>Saved case:</strong> ${esc(savedCase.label)}, ${savedCase.counts.gold_unseen} of ${savedCase.counts.n_gold} gold mentions unseen, unseen recall ${pct(savedCase.counts.hit_unseen, savedCase.counts.gold_unseen)}.</p>
    </div>
  </div>

  <section aria-labelledby="paper-h">
    <p class="dateline">The paper</p>
    <h2 id="paper-h">The paper: CoNLL-2003 taggers retested on CoNLL++</h2>
    <p>The authors collected Reuters articles matched to the CoNLL-2003 test set in source, calendar dates and token count, labelled them with the CoNLL-2003 guidelines, and fine-tuned many taggers on CoNLL-2003 train. Each model gets entity F1 on both test sets and a percentage change. Their reported changes for the two BERT rows closest to our checkpoint are ${v("C11", 0)} (mBERT) and ${v("C11", 1)} (BERT-Large), averaged over ${v("C14", 0)} fine-tuning runs on the original test file.</p>
  </section>

  <section aria-labelledby="repro-h">
    <p class="dateline">Our reproduction</p>
    <h2 id="repro-h">Reproduction with one public BERT-base checkpoint and the non-tabular test file</h2>
    <p>We did not train. We ran the public dslim/bert-base-NER checkpoint on the repository's CoNLL-2003 test file with tabular rows removed and on CoNLL++. Entity F1 is ${v("C10", 0)} on CoNLL-2003 and ${v("C10", 1)} on CoNLL++, a change of ${v("C10", 2)} (interval ${v("C10", 3)} to ${v("C10", 4)}).</p>
    <p>That is a larger drop than the paper's BERT rows. The setup differs in three ways: a single third-party checkpoint, not a Table 5 model; no seed average; a different CoNLL-2003 test file. We read it as a difference in setup, not a failed replication. The direction matches: F1 falls on CoNLL++.</p>
  </section>

  <section aria-labelledby="ext-h">
    <p class="dateline">Our extension</p>
    <h2 id="ext-h">Extension on the same checkpoint: recall by seen and unseen mentions</h2>
    <p>A gold mention is <span class="tag">[SEEN]</span> if the same string with the same type appears in CoNLL-2003 train, otherwise <span class="tag unseen">[UNSEEN]</span>. Unseen mentions are ${v("C6", 0)} of gold on CoNLL-2003 (${v("C6", 1)} of ${v("C6", 2)}) and ${v("C6", 3)} on CoNLL++ (${v("C6", 4)} of ${v("C6", 5)}). The cohort is ${v("C5", 0)} of ${v("C5", 1)} CoNLL-2003 documents and ${v("C5", 2)} of ${v("C5", 3)} CoNLL++ documents; the other ${v("C5", 4)} and ${v("C5", 5)} were a development slice used before the protocol was sealed.</p>
    <figure class="card" style="margin:0">
      <figcaption><h3>Recall on each test set, by mention type (axis 70% to 100%)</h3></figcaption>
      <div class="ledger" id="ledger">
        ${bar("CoNLL-2003, seen", "[SEEN]", v("C8", 0), "seen")}
        ${bar("CoNLL++, seen", "[SEEN]", v("C8", 3), "seen")}
        ${bar("CoNLL-2003, unseen", "[UNSEEN]", v("C8", 7), "unseen")}
        ${bar("CoNLL++, unseen", "[UNSEEN]", v("C8", 10), "unseen")}
        ${bar("CoNLL++, all mentions", "[ALL]", v("C7", 1), "overall", v("C7", 0))}
      </div>
      <div class="axis-row" aria-hidden="true"><span></span><span class="axis"><span>70%</span><span>80%</span><span>90%</span><span>100%</span></span><span></span></div>
      <p class="muted" style="margin-top:12px">Seen recall fell ${v("C8", 6)} points and unseen recall fell ${v("C8", 13)} points. On the last row the blue tick is the control, CoNLL-2003 recall reweighted to the CoNLL++ unseen share (${v("C7", 0)}); the gap from the tick to the bar end is the ${v("C1", 0)} point drop left over. Bucket drops have no intervals.</p>
      <div class="controls"><button type="button" id="play">Walk through the rows</button><button type="button" id="pause">Pause</button><span id="playstate" class="muted" aria-live="polite">paused</span></div>
    </figure>
    <p>The mix part, the drop explained by more unseen names, is ${v("C4", 0)} points, about ${v("C4", 1)} of the drop. So for this tagger, recall falls inside both buckets, mostly among unseen names; the new mix alone does not carry it. This does not show that time is the cause.</p>
    <p>Checks: seen minus unseen recall on CoNLL-2003 is ${v("C9", 0)} points (interval ${v("C9", 1)} to ${v("C9", 2)}), computed after the run from its counts. An independent validator passed ${v("C12", 0)} of ${v("C12", 0)} checks and rejected ${v("C12", 1)} of ${v("C12", 1)} planted corruptions; a clean rerun compared ${v("C12", 2)} fields with ${v("C12", 3)} differences.</p>
  </section>

  <section aria-labelledby="desk-h" id="desk" tabindex="-1">
    <p class="dateline">Application</p>
    <h2 id="desk-h">Document desk: one test document's seen and unseen counts</h2>
    <p>Pick a real document from either cohort, read its counts, compare it with another document or a whole cohort, and download the comparison as a case record. Counts come from the validated per-document run file; document text is not shown because the test data is not ours to redistribute.</p>
    <div class="desk">
      <div class="card">
        <div class="field"><label for="case-a">Case</label><select id="case-a">${options(data, false)}</select></div>
        <h3 id="case-a-title"></h3>
        <div id="case-a-body"></div>
      </div>
      <div class="card">
        <div class="field"><label for="case-b">Compare with</label><select id="case-b">${options(data, true)}</select></div>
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
      <li>The first endpoint, the mix share ratio, had a development-slice interval of ${v("C13", 0)} to ${v("C13", 1)} and was replaced before the seal.</li>
      <li>One checkpoint trained by a third party with an undocumented procedure; no seeds to average.</li>
    </ul></details>
    <details><summary>Not run</summary><p>${esc(data.claims.find((c) => c.id === "C14")!.text)}</p></details>
    <details><summary>Evidence</summary><ul>${data.claims.map((c) => `<li><span class="tag">${c.id}</span> ${esc(c.text)}</li>`).join("")}</ul></details>
    <details><summary>Sources and licenses</summary><ul>
      <li>Liu and Ritter, "Do CoNLL-2003 Named Entity Taggers Still Work Well in 2023?", ACL 2023, <a href="https://arxiv.org/abs/2212.09747v2">arXiv 2212.09747v2</a>.</li>
      <li>CoNLL++ data, <a href="https://github.com/ShuhengL/acl2023_conllpp">ShuhengL/acl2023_conllpp</a>: no license file, used for replication as its README invites, not redistributed. Only aggregate and per-document counts appear here.</li>
      <li>Tagger: <a href="https://huggingface.co/dslim/bert-base-NER">dslim/bert-base-NER</a>, MIT license.</li>
      <li>Design review used Unslop by Damir Sokolovsky, CC BY 4.0.</li>
      <li>Data file sha256 <span class="tag hash">${esc(data.data_sha256)}</span>, version ${esc(data.package_version)}.</li>
    </ul></details>
  </section>`;

  const selA = document.querySelector<HTMLSelectElement>("#case-a")!;
  const selB = document.querySelector<HTMLSelectElement>("#case-b")!;
  const prefs = readPrefs(PREFS_KEY, { a: savedKey, b: "set:conll2003" });
  selA.value = resolveCase(data, String(prefs.a)) && !String(prefs.a).startsWith("set:") ? String(prefs.a) : savedKey;
  selB.value = resolveCase(data, String(prefs.b)) ? String(prefs.b) : "set:conll2003";

  const fill = (which: "a" | "b", key: string): void => {
    const c = resolveCase(data, key)!;
    document.querySelector(`#case-${which}-title`)!.textContent = c.label;
    const k = c.counts;
    const row = (tag: string, hit: number, gold: number): string => `<li>${tag} found ${n(hit)} of ${n(gold)}, recall ${pct(hit, gold)}</li>`;
    document.querySelector(`#case-${which}-body`)!.innerHTML = `<ul class="counts">
      ${row('<span class="tag">[SEEN]</span>', k.hit_seen, k.gold_seen)}
      ${row('<span class="tag unseen">[UNSEEN]</span>', k.hit_unseen, k.gold_unseen)}
      ${row("All mentions:", k.hit_seen + k.hit_unseen, k.n_gold)}
      </ul><p class="muted">Unseen share: ${pct(k.gold_unseen, k.n_gold)} of gold.</p>`;
  };
  const update = (): void => {
    fill("a", selA.value);
    fill("b", selB.value);
    const a = resolveCase(data, selA.value)!.counts;
    const b = resolveCase(data, selB.value)!.counts;
    const missA = a.gold_unseen - a.hit_unseen, missB = b.gold_unseen - b.hit_unseen;
    document.querySelector("#compare-line")!.textContent = `Unseen mentions missed: ${n(missA)} of ${n(a.gold_unseen)} in the case, ${n(missB)} of ${n(b.gold_unseen)} in the comparison.`;
    writePrefs(PREFS_KEY, { a: selA.value, b: selB.value });
  };
  selA.addEventListener("change", update);
  selB.addEventListener("change", update);
  update();

  document.querySelector("#open-saved")!.addEventListener("click", () => { selA.value = savedKey; update(); });

  document.querySelector("#export")!.addEventListener("click", () => {
    const a = resolveCase(data, selA.value)!, b = resolveCase(data, selB.value)!;
    const pack = (c: typeof a) => ({ set: c.set, position: c.position, label: c.label, counts: c.counts });
    downloadJson("conllpp-case-record.json", { case: pack(a), compare: pack(b) }, data, ["C3", "C6", "C8"]);
  });

  const rows = [...document.querySelectorAll<HTMLElement>("#ledger [data-row]")];
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const show = (i: number | null): void => rows.forEach((r, j) => r.classList.toggle("dim", i !== null && j !== i));
  const pb = new Playback(rows.length, 900, (i) => show(i), (s) => { playState.textContent = s; if (s === "done") show(null); });
  playBtn.addEventListener("click", () => { pb.reset(); pb.play(); });
  pauseBtn.addEventListener("click", () => pb.pause());
  const applyMotion = (): void => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; if (reducedMotion.matches) show(null); };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!data.sets || !data.per_document) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
