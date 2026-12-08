# Exposure ledger

Which parts of the test data have been scored by a model, and when. The evaluation cohort must stay unscored until the protocol is sealed.

| Date | Data | Documents | What was looked at | Purpose |
|---|---|---|---|---|
| 2026-12-05 | non_tabular_conll/eng.testb, document index mod 4 = 0 | 40 of 160 | model predictions, F1, recall by seen and unseen surface form | baseline and discriminating-power check |
| 2026-12-05 | conllpp.txt, document index mod 4 = 0 | 33 of 131 | model predictions, F1, recall by seen and unseen surface form | baseline and discriminating-power check |
| 2026-12-05 | both files, all documents | 291 of 291 | tag counts and document counts only (no predictions) | format check during setup |
| 2026-12-05 | non_tabular_conll/eng.train | all | gold entity surface forms | seen or unseen bucket lookup |
