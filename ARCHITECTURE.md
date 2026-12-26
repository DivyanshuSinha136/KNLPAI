<p align="center"><img src="assets/banner.svg" width="100%" alt="KNLPAI"></p>

<h1 align="center">Architecture</h1>

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><a href="#pipeline">Pipeline</a> · <a href="#modules">Modules</a> · <a href="#nlu">NLU</a> · <a href="#dialogue">Dialogue</a> · <a href="#nlg">NLG</a> · <a href="#retrieval">Retrieval</a> · <a href="#model">Model file</a> · <a href="#rules">Design rules</a></p>

<img src="assets/divider.svg" width="100%" alt="">

<a name="pipeline"></a>

## <img src="assets/icons/layers.svg" width="22" height="22" alt=""> Pipeline

```mermaid
flowchart TD
    T[Text] --> TOK["tok.kc / uni.kc<br/>tokens, folding, scripts, language"]
    TOK --> ENT["ent.kc / cal.kc<br/>entity candidates + gazetteer"]
    ENT --> INT["intent.kc<br/>intent classifier"]
    ENT --> TAG["tagger.kc<br/>BIO slot tagger"]
    INT --> NLU["nlu.kc<br/>frame"]
    TAG --> NLU
    NLU --> AI["ai.kc<br/>dialogue manager"]
    AI --> FN["fnmap.kc<br/>functions"]
    AI --> RAG["rag.kc / rag_lang.kc<br/>retrieval"]
    FN --> NLG["nlg.kc / gen.kc<br/>wording"]
    RAG --> NLG
    AI --> NLG
    NLG --> R[Reply]
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="modules"></a>

## <img src="assets/icons/folder.svg" width="22" height="22" alt=""> Modules

| Files (in `src/`) | Role |
|---|---|
| `util.kc`, `json.kc` | Strings, vectors, maps, arenas, binary buffers, a strict JSON reader |
| `uni.kc`, `tok.kc`, `lex.kc`, `lex_xx.kc`, `dlex.kc` | Unicode folding, tokenizer, sentences, detection, lexicons, yes/no/reset words |
| `ent.kc`, `cal.kc`, `i18n.kc`, `msgs.kc` | Entity scanners, calendar, verbalizers and plurals, built-in messages |
| `domain.kc`, `lint.kc` | The `.knl` format and its linter |
| `intent.kc`, `tagger.kc`, `nlu.kc`, `gpu.kc` | The two models, parsing, batch scoring on KGPU |
| `nlg.kc`, `gen.kc` | Template engine, learned generator |
| `fnmap.kc`, `ai.kc` | Function mapping, dialogue, evaluation |
| `rag.kc`, `rag_lang.kc` | Knowledge bases, search, per-language terms |
| `evalx.kc`, `model.kc` | Calibration and retrieval tuning; `.knm` files |

`knlpai.kc` is the public import. `tools/knlpai.kc` is the command line program.

<img src="assets/divider.svg" width="100%" alt="">

<a name="nlu"></a>

## <img src="assets/icons/search.svg" width="22" height="22" alt=""> Understanding

1. **Tokens** carry byte offsets. E-mail, URL and phone spans are found first.
2. **Entity candidates** come from every extractor and may overlap. `kn_resolve` picks a non-overlapping set (longer span, then type priority).
3. **Intent:** hashed features, mean of embedding rows, tanh layer, softmax. Confidence is `probability × (0.6 + 0.4 × share of words seen in training)`; below `threshold` the result is `fallback`.
4. **Slots:** Viterbi over BIO labels with per-token hashed features. Spans are normalized through the best overlapping candidate of the slot's type.
5. **Augmentation:** annotated spans are swapped for other surfaces of the same slot during training.

Default training options (`kn_train_opts`): `nf` 16384, `nh` 65536, `h` 32, 60 intent epochs, 25 tagger epochs, learning rate 0.2, `aug` 3, seed 1.

<img src="assets/divider.svg" width="100%" alt="">

<a name="dialogue"></a>

## <img src="assets/icons/chat.svg" width="22" height="22" alt=""> Dialogue

```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Asking: required slot missing
    Asking --> Asking: still missing
    Asking --> Confirming: complete, confirm set
    Idle --> Confirming: complete, confirm set
    Idle --> Idle: complete, fulfil
    Asking --> Idle: complete, fulfil
    Confirming --> Confirming: correction
    Confirming --> Idle: yes, no or new topic
    Asking --> Idle: start over
```

A new intent with confidence of 0.75 or more replaces a pending one. State can be saved with `kn_dialog_to_json` and restored with `kn_dialog_from_json`, which validates it as untrusted input.

`kn_fulfill` runs a complete intent in this order: bound function, else `rag` block, else the act named after the intent.

<img src="assets/divider.svg" width="100%" alt="">

<a name="nlg"></a>

## <img src="assets/icons/code.svg" width="22" height="22" alt=""> Generation

- **Templates** say each value by its slot type and pick the variant that uses the most available slots.
- **Learned generator:** values become placeholders, five back-off levels of n-grams are interpolated, and the beam must say each commonly mentioned slot exactly once.
- `kn_ai_say` uses the generator when the act has `say:` pairs, otherwise a template.

<img src="assets/divider.svg" width="100%" alt="">

<a name="retrieval"></a>

## <img src="assets/icons/book.svg" width="22" height="22" alt=""> Retrieval

- Paragraphs, then sentences, then chunks of up to 60 words with one sentence of overlap.
- Two indexes: BM25 (`k1` 1.5, `b` 0.75) and a 256-dimension signed-hash embedding of terms and character trigrams.
- Score is `0.65 × BM25/max + 0.35 × cosine`. Misspelt query words are replaced by close vocabulary words.
- Slots add query terms and act as soft metadata filters.
- An answer is refused below `min_score` or `min_coverage`.

<img src="assets/divider.svg" width="100%" alt="">

<a name="model"></a>

## <img src="assets/icons/folder.svg" width="22" height="22" alt=""> Model file (`.knm`, `KNLPAI04`)

In order: magic, domain source, network sizes, intent weights, seen-feature bits, sparse tagger weights and transitions, generator counts, generator flag, documents, calibration temperature. Floats are stored as f32, little endian. The retrieval index is rebuilt on load. Function handlers are **not** stored.

<img src="assets/divider.svg" width="100%" alt="">

<a name="rules"></a>

## <img src="assets/icons/shield.svg" width="22" height="22" alt=""> Design rules

- No C and no external model.
- Everything a request allocates is freed (`tests/test_memory*.kc`).
- Domains, models, dialogue JSON and text are validated, never trusted (`tests/test_fuzz.kc`).
- Globals (today, date order, reply language, forced language, seed, last error) are not thread-safe.

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="KNLPAI. MIT License. Copyright © 2026 Divyanshu Sinha"></p>
