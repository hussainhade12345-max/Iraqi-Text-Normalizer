# Data provenance

`seed_lexicon.csv` is a **one-time snapshot** taken from the
[IANLP](https://github.com/hussainhade12345-max/Iraqi-Arabic-NLP-Toolkit-IANLP-)
project's `dialect_lexicon.csv` (6 sample entries shown here — replace with
the full 150-entry export before first release).

**This is a fork point, not a live dependency.** Iraqi-Text-Normalizer does
not import from or call into the IANLP repo at runtime, and does not track
IANLP's lexicon as it grows. From this point forward, this project's lexicon
evolves independently — additions/corrections made here do NOT flow back to
IANLP and vice versa, unless someone manually ports them.

Rationale for the fork instead of a dependency:
- IANLP is a research toolkit (corpus + lexicon + papers); this project is a
  standalone, install-and-use text-normalization tool aimed at developers
  and end users, not researchers.
- Keeping them decoupled means this repo's release cadence, versioning, and
  API stability commitments aren't coupled to IANLP's research timeline.
- If the two projects' lexicons diverge meaningfully over time, that's
  acceptable — they're serving different purposes (IANLP: annotated research
  resource; Iraqi-Text-Normalizer: practical normalization tool).

If you want to sync improvements between the two in the future, do it as a
deliberate, reviewed PR — not an automated pull.
