# UI spec: CoNLL++ seen and unseen recall study

## Audience and job

A professor and students who know named entity recognition and want to judge, in two minutes, whether this check of one CoNLL-2003 tagger on CoNLL++ is sound. Job: read the question and the paper's result, see how far our reproduction lands from the paper and why the setups differ, see the extension result with its control, then open one real test document's counts, compare it with another document or with the whole set, and download a case record that a bundled checker accepts.

## Direction

- Product: a small study page that splits one tagger's recall drop into the part explained by more unseen names and the part left over.
- Character: exact, dry, a little archival.
- World: wire-service news copy. CoNLL-2003 is Reuters news from 1996 and CoNLL++ is Reuters news from 2020, so the page borrows the copy desk: newsprint ground, ink text, a blue copy pencil for the one accent, datelines as section rules.
- Moment: the ledger chart, four recall rows (seen and unseen, two test sets) with the reweighted control drawn as a tick. It is the only place with colour weight.
- Signature: bracketed entity tag marks (`[SEEN]`, `[UNSEEN]`) in Menlo beside each recall figure, in the chart, the document desk and the case record.

## Type pairing

Rockwell for headings (slab, wire-copy feel), Seravek for text and controls, Menlo for tag marks and tabular figures. All three ship with macOS; fallbacks are Georgia, system-ui and ui-monospace. Headings at weight 400 to 700 by size, body 400, no uppercase tracked labels.

## Palette with contrast

Declared in palette.json and checked by `prt contrast`. Light: newsprint `#f7f5ef`, raised `#ffffff`, ink `#1b1a17`, muted ink `#56534b`, hairline `#8a867b`, copy-pencil accent `#0e04c1`. Dark: `#15151a`, raised `#1e1e25`, ink `#ecebe6`, muted `#b0aea6`, hairline `#7b7984`, accent `#aaa6ff`. Seen bars use muted ink; unseen bars use the accent, so the colour always means "unseen mentions". Accent claimed in the design registry.

## Spacing

4 px grid. Page edge 24 (phone 16), section gap 48, inside a group 8 to 12, cards 20 padding. Controls at least 44 px tall.

## Layout archetype

Two-dateline ledger split. First screen: left column holds the question, the paper's finding and one action; right column holds our headline result with its denominator, the control, and one saved case. Below: the paper section, our reproduction, the extension with the one chart, the document desk (the one application view), then disclosures for methods and limits, evidence, sources and licenses, and what was not run. Everything stacks to one column under 760 px and at 200% and 250% text.

## Signature visualisation

The ledger chart: horizontal bars of recall for seen and unseen mentions on each test set, scale from 70% to 100% marked on the axis, value and tag mark at the bar end. A second panel row shows overall recall on each set and the reweighted CoNLL-2003 recall as a tick, so the gap the extension measures (D_within) is drawn as a bracket between the control tick and the CoNLL++ bar.

## Control states

Buttons and selects: default hairline border, hover surface step, focus 3 px accent outline with offset, pressed surface darker, disabled at muted ink. Radio-style set toggle uses `aria-pressed`. Loading: status line with `aria-busy`. Error: plain sentence plus Retry.

## Motion

One user-started walk through the four chart rows (four steps, 900 ms each), pausable, stops on a hidden tab; under reduced motion the button is hidden and all rows show. No other animation; hover is a colour step.

## Copy tone

Plain declarative sentences, numbers with denominators, setting named in every heading. The differing dF1 is framed as a difference in setup, never as a failed replication. Every headline number is read from claims.json display values; per-document counts come from the validated run file.

## References used

1. Liu and Ritter, ACL 2023, Table 5 layout: decided that the paper half shows dF1 rows exactly as the paper names them (mBERT, BERT-Large).
2. Wire-service copy and datelines (Reuters style): decided the section rules and the newsprint and ink palette.
3. Unslop by Damir Sokolovsky, signs list: decided quiet chrome, one accent used for one meaning, sentence-case labels, no glow or gradient.
4. Cleveland and McGill style dot and bar comparisons on a shared axis: decided one common recall axis for all four bars so the drops are read by length.
5. conlleval output format: decided the Menlo tag marks and tabular figures in the document desk.
