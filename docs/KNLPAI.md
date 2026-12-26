# KNLPAI reference

Sections: 1 domain file · 2 values · 3 API · 4 templates · 5 how it works · 6 function mapping · 7 RAG

## 1. The domain file (`.knl`)

```
domain travel
threshold: 0.45                 # intent confidence below this -> out of scope ("fallback")

entity city: Delhi = new delhi, dilli | Mumbai = bombay | Goa      # canonical = synonyms ; items separated by |
slot from: city                 # slot <name>: <type> [multi]
slot date: date
slot toppings: topping multi    # may be filled more than once

intent book_flight
  requires: from, to, date      # the dialogue manager asks for these
  optional: passengers
  ask from: Where will you be flying from?        # per intent; rendered as a template
  example: book a flight from [Delhi](from) to [Mumbai](to) [tomorrow](date)

act book_flight                 # the response for the intent of the same name
  template: Booked {from} to {to} on {date}{if passengers} for {passengers}{end}.
  say: from=Delhi, to=Goa, date=2026-12-18 => You're booked from Delhi to Goa on Friday, December 18th.
```

* **Slot types**: `text number ordinal money percent time date duration email url phone` or the name of an entity. `text` slots take whatever the tagger marks; every other type is normalized from an entity candidate (a tagged span with no matching entity is dropped).
* **Reserved names**: intent `out_of_scope` (answered with act `fallback`), acts `fallback`, and acts named like intents.
* Lines starting with `#` are comments. Unknown slots or types are reported with their line number.
* An intent with no `requires:`/`optional:` accepts any slot.
* `say:` lines are the learned generator's training pairs: write the sentence the way you want it said; values are found in it by their raw form or by how their type is said.

## 2. Normalized values

| type | value | example |
|---|---|---|
| number | plain number | `2.5 lakh` → `250000` |
| ordinal | integer | `twenty first` → `21` |
| money | `amount CODE` | `₹1,200` → `1200 INR` (USD EUR GBP INR JPY) |
| percent | `n%` | `15 percent` → `15%` |
| time | `HH:MM` (24 h) | `half past six in the evening` → `18:30` |
| date | `YYYY-MM-DD` | `next friday` → `2026-12-18` |
| duration | ISO 8601 | `2 hours and 30 minutes` → `PT2H30M` |
| email / url / phone | lowercase / as written / `+digits` | |
| entity | the canonical name | `bombay` → `Mumbai` |

## 3. API (everything is `kn_*`; functions return null and set `kn_error()` on failure)

**Domain**: `kn_domain_load(path)`, `kn_domain_parse(text)`, `kn_slot_index`, `kn_intent_index`, `kn_dom_intent(d, i)`, …

**Training and models**: `kn_train_opts()` (fields `intent_epochs tag_epochs lr aug seed nf nh h`), `kn_ai_train(dom, opts) -> *KnAi`, `kn_ai_save(ai, path)`, `kn_ai_load(path)`, `kn_eval(dom, folds, opts)`, `kn_set_verbose(1)`.

**NLU**: `kn_ai_parse(ai, text) -> *KnFrame`; frame fields `name` (intent, `"fallback"` when out of scope), `conf`, `slots` (`kn_frame_slot(f, i)`: `name value raw start end conf kind`), `missing`, `alt[]`. Helpers `kn_frame_get(f, slot)`, `kn_frame_all(f, slot)` (multi slots), `kn_frame_has`, `kn_frame_json(dom, f)`, `kn_frame_free`. Lower level: `kn_tokenize`, `kn_extract_all`, `kn_resolve`, `kn_nlu_parse_with(nlu, text, intent)`.

**NLG**: `kn_vals_new/set/add/get/del`, `kn_vals_from_frame(f)`; `kn_ai_say(ai, act, vals)` (learned generator when the act has `say:` pairs, else template); `kn_nlg_say(dom, act, vals)` (templates only); `kn_gen_say(gen, dom, act, vals, sample)` (0 = beam, n = sample seed); `kn_gen_variants(...)`; `kn_render(dom, template, vals)`; `kn_nlg_set_seed(n)` varies `[a|b]` and template choices. `kn_ai_reply_to(ai, frame)` answers a frame (asks for a missing slot, or says the intent's act).

**Dialogue**: `kn_dialog_new(ai)`, `kn_dialog_say(dl, text) -> reply`, `kn_dialog_get(dl, slot)`, `kn_dialog_reset(dl)`.

**Calendar and verbalizers**: `kn_set_today(y,m,d)`, `kn_set_date_order(dmy)`, `kn_say_date(iso, style)`, `kn_say_time`, `kn_say_money`, `kn_say_duration`, `kn_num_to_words`, `kn_ordinal`, `kn_ordinal_words`, `kn_plural`, `kn_a_an`, `kn_join_list`.

**GPU**: `kn_nlu_batch_gpu(nlu, ctx, texts)` and `kn_nlu_batch_cpu(nlu, texts)` return a B×C array of intent probabilities; `kn_kb_dense_gpu` does the same for retrieval (section 7).

**Function mapping and RAG**: `kn_ai_register`, `kn_args_*`, `kn_call_json`, `kn_fulfill(ai, intent, vals, query)` (carry out a complete intent), `kn_kb_*` (sections 6 and 7).

## 4. Templates

`{slot}` · `{slot:filter:filter}` · `{if slot}…{else}…{end}` · `{if !slot}…{end}` · `[one|two|three]` · `\{` `\[` `\\`

Filters: `raw date date0..date4 time time24 money duration words ord ordw commas cap upper lower title plural a noun=seat noun=person/people`. Without a filter a value is said by its slot's type. A multi slot is said as a list. After rendering, spacing before punctuation, sentence capitals and a/an are fixed. An act with several templates uses the one that mentions the most given slots and needs none that are missing; ties are broken by a hash of the values plus `kn_nlg_set_seed`.

## 5. How it works

1. **Tokens** carry byte offsets; protected spans (e-mail, URL, phone) are found first.
2. **Entity candidates** from every extractor (overlaps allowed); `kn_resolve` picks a non-overlapping set (longer span, then type priority).
3. **Intent**: features → embedding bag (mean of hashed-feature rows) → tanh layer → softmax. Confidence = probability × (0.6 + 0.4 × share of words seen in training), compared with `threshold`.
4. **Slots**: BIO labels by Viterbi over per-token hashed features (word, neighbours, affixes, shape, covering entity kinds and the words before them). Spans are normalized through the best overlapping candidate of the slot's type.
5. **Training data** is augmented by swapping annotated spans for other surfaces of the same slot (and gazetteer entries).
6. **Generator**: values → placeholders; five back-off levels (act trigram, act bigram, global trigram, global bigram, unigram) are interpolated; the beam may emit a placeholder only for a given slot, once, and may end only when every slot the act mentions ≥ 50% of the time is said.

## 6. Function mapping

```
function search_flights              # the name you register in code
  intent: book_flight                # one function per intent; the intent must be declared above
  args: from, to, date, passengers = 1, note?, origin <- from
  says: flights_found                # act used to say the result (default: the intent's own act)
```

An argument is `name` (slot of the same name, required), `name?` (optional), `name = value` (optional with a default), or `arg <- slot` (the argument has another name than its slot; combine with `?` or `= value`). Argument slots become legal slots of the intent. Before calling, the dialogue manager asks for every required argument that is still empty (with the intent's `ask` text, or "What is the <slot>?").

Handler: `fn(a: *KnArgs) -> *u8`, registered with `kn_ai_register(ai, "search_flights", &handler as int)`.

* read: `kn_args_get(a, "to")` (string, normalized: `2026-12-18`, `17:30`, `400 USD`, `Goa`), `kn_args_has`, `kn_args_int`, `kn_args_float`, `kn_args_days` (date → days since 1970), `kn_args_minutes` (time → minutes after midnight), `kn_args_seconds` (duration), `kn_args_money(a, name, &code)`, `kn_args_list` (multi slots)
* return the result string (becomes `{result}`); return null after `kn_set_error("why")` to fail (the reply is the `function_error` act with `{error}` and `{function}`, or "Sorry, I could not do that: why")
* `kn_args_out(a, "ref", "AB12")` adds `{ref}` for the reply template. Arguments with their defaults are also available to the reply under their slot names.
* a function that is not registered gives "the function 'x' is not registered" in the reply, not a crash.

`kn_call_json(dom, frame)` returns `{"function":"name","arguments":{...},"missing":[...]}` without calling anything: numbers are JSON numbers, money is `{"amount":..,"currency":".."}`, multi slots are arrays, defaults are filled in, `missing` lists required arguments. With no function bound, the function name is the intent and the arguments are the frame's slots.

## 7. RAG

**Knowledge base file (.kb)**: documents separated by a line `---`; optional header lines `key: value` before a blank line (`title:` sets the title, anything else is metadata, e.g. `topic: baggage`); then the text. In code: `kn_kb_new()`, `kn_kb_load(kb, path)`, `kn_kb_parse(kb, text)`, `kn_kb_add(kb, title, text)` + `kn_kb_set_meta(doc, key, value)`; attach to an AI with `kn_ai_set_kb` / `kn_ai_load_kb`. A saved `.knm` model carries its documents.

**Index**: paragraphs → sentences → chunks of ≤ 60 words (the last sentence repeated at the start of the next chunk). Terms are lowercased, stop-word-free and stemmed (plural, -ing, -ed, -ation, final e, doubled letter). Two indexes: BM25 (k1 1.5, b 0.75) and a 256-dimensional signed-hash embedding of terms and character trigrams weighted by tf·idf. Score = 0.65·BM25/max + 0.35·cosine. A query word that is not in the vocabulary is replaced by a vocabulary word within edit distance 1 (2 for long words).

**Slots in retrieval** (`rag` block): entity and text slot values are added to the query as extra terms (weight 1.5); `filter: key <- slot` compares the slot value with the document metadata `key`: equal → +0.15, different → ×0.4 (a soft filter, so one NLU mistake does not hide the answer).

**Answer**: the sentence(s) of the three best chunks that contain the most (rarity-weighted) question terms, plus any other sentence of that chunk scoring ≥ 60% of the best, at most two, in reading order. A term that came only from a slot counts less than the user's own words when choosing the sentence. Values for the reply template: `{answer} {title} {source} {sources} {score} {query}`; act `answer` unless the block says otherwise; act `no_answer` on refusal. Defaults when the acts are missing: "<answer> (source: <title>)" and "I could not find that in my documents."

**Refusal**: no answer when the best score is below `min_score` (default 0.25) or when *coverage* is below `min_coverage` (default 0.35): coverage is the share of the question's rarity-weighted terms that the answer chunk contains (a word the documents never use counts as half of the rarest word; a slot term confirmed by the chunk, its title or its metadata explains one such word). If no slot confirmed the topic, at least 0.75 coverage is required. For a knowledge base used without a domain call `kn_kb_answer(kb, question, null, null, top, min_score, min_cov, max_sentences)`; 0.4 is a reasonable start there (a question whose words the documents mostly lack scores about 0.35 or less).

**GPU**: `kn_kb_dense_gpu(kb, ctx, questions)` returns the Q×N cosine matrix computed as one matrix product on a KGPU device; `kn_kb_dense_cpu` is the host reference.

**Tool**: `knlpai ask domain.knl --kb docs.kb "question"`, `knlpai kb search docs.kb "question" --top 3`, `knlpai kb info docs.kb`, `knlpai kbbatch docs.kb questions.txt`, `knlpai call model "text"`.

## 8. Languages

**Supported:** `en es de hi zh ja ar ru` (`KL_EN` ... `KL_RU`). `kn_detect_lang(text)` returns the language and sets `kn_detect_evidence` (> 0 when a script or common words showed it, 0 for "ok", "Goa"). Set `kn_force_lang` (or pass `--lang xx` to the tool) to treat every text as one language.

**Pipeline:** the UTF-8 tokenizer folds case and diacritics (ß -> ss, ё -> е, fullwidth -> ASCII, digits of every script -> ASCII) and cuts Chinese / Japanese by lexicon (`src/lex_xx.kc`); entity scanners are concept based (a word means "tomorrow", "month 3", "pm", "lakh" ...), so one scanner serves all languages. Intent features are hashed words, bigrams, trigrams and character 3/4-grams **of code points** (Chinese and Japanese words of two characters have them too).

**Domain file:**

```
langs: en, hi, zh                 # reply languages, the first is the default; omit for all eight
entity city: Delhi = दिल्ली, 德里 | Tokyo = Tokio, 東京     # synonyms in any script
intent book_flight
  ask.es to: ¿A dónde quieres ir?     # the question in a language; an untagged ask is used for all
  example: reserva un vuelo de [Delhi](from) a [Tokio](to) [mañana](date)
act book_flight
  template.de: Gebucht! Ein Flug von {from} nach {to} am {date}.
  say.es: from=Delhi, to=Tokyo, date=2026-12-14 => ¡Reservado! Un vuelo de Delhi a Tokyo el lunes, 14 de diciembre.
```

The reply language of a turn is the language of the user's text when it is in `langs:` (and showed evidence), else the first language of `langs:`; inside a dialogue it follows the user. A `say.xx` sentence must contain the values as the language's verbalizer writes them (`knlpai check` reports the ones that do not). The learned generator keeps the spelling of its training sentences (capitals, accents, `¡`), lower-casing only the first word of a sentence. Entity values are said as their canonical name (e.g. "Tokyo" in a Japanese reply): write the canonical names in the language you reply in, or use a template.

**Linter:** wording for a language that is not in `langs:`, an act with no wording for a language in `langs:`, a missing `ask.xx` (a note).

**Retrieval:** stop words and light stemmers for es, de, ru, ar, hi; Latin-script words use the stemmer of the text's language (a short question with no evidence uses the language the knowledge base is mostly in); Chinese and Japanese are indexed as character bigrams cut at particles; typo repair and hashed n-grams work on code points; sentences end at `. ! ?`, `。！？`, `؟`, `।` (a sentence start needs a capital, a digit, an opening mark or a letter of an uncased script).

## 9. Evaluation and calibration

* `knlpai eval domain.knl [folds]`: k-fold cross validation; intent accuracy, slot precision / recall / F1, **precision / recall / F1 per intent**, and the **expected calibration error** (10 bins) before and after temperature scaling. `kn_eval` gives the same numbers (`tp`, `fp`, `fn_` per intent, held-out probabilities in `probs`).
* `knlpai calibrate domain.knl -o model.knm [folds]` / `kn_ai_calibrate(ai, folds, opts)`: fits the temperature T (0.4 ... 4, minimum negative log-likelihood on the held-out examples) and stores it in the model (`kn_ai_set_temperature`). Intent probabilities are `p^(1/T)` renormalized; the order of intents never changes, only the confidence compared with `threshold:`. With only a few examples per intent the fit is rough: use more folds data, not more folds.
* `knlpai kb eval docs.kb questions.tsv`: one question per line, a tab, the title of the document that should answer it (`-` or nothing when none does). Prints the rank of the right document (top 1, top 3, MRR) and whether `min_score` / `min_coverage` answered or refused correctly. `kb tune` searches both thresholds (grid 0.05) for the most right decisions and prints the strictest best pair; copy them into the `rag` block. API: `kn_kb_eval`, `kn_kb_tune`.
* `knlpai bench model.knm --kb docs.kb`: training or load time, parse utterances per second, retrieval questions per second.

