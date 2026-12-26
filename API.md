<p align="center"><img src="assets/banner.svg" width="100%" alt="KNLPAI"></p>

<h1 align="center">API reference</h1>

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><a href="#conventions">Conventions</a> · <a href="#domain-api">Domain</a> · <a href="#training">Training</a> · <a href="#nlu">NLU</a> · <a href="#nlg">NLG</a> · <a href="#dialogue">Dialogue</a> · <a href="#functions">Functions</a> · <a href="#rag">RAG</a> · <a href="#utilities">Utilities</a> · <a href="#format">Domain format</a> · <a href="#command-line-tool">CLI</a></p>

<img src="assets/divider.svg" width="100%" alt="">

<a name="conventions"></a>

## <img src="assets/icons/info.svg" width="22" height="22" alt=""> Conventions

```kingcobra
import "knlpai.kc";
```

- Public names start with `kn_`; the version is `KNLPAI_VERSION` (`"1.2.0"`).
- Functions that fail return `null`, `false` or a negative number; read `kn_error()`.
- Reply strings from `kn_dialog_say` are owned by the caller.
- The library's globals are not thread-safe.

This page lists the main public functions. Lower-level helpers are in `src/`.

<img src="assets/divider.svg" width="100%" alt="">

<a name="domain-api"></a>

## <img src="assets/icons/folder.svg" width="22" height="22" alt=""> Domain
| Signature | Purpose |
|---|---|
| `kn_domain_load(path: *u8) -> *KnDomain` | Load a `.knl` file |
| `kn_domain_parse(src: *u8) -> *KnDomain` | Parse domain text |
| `kn_domain_lint(d: *KnDomain) -> *KnVec` | List problems that weaken a model |
| `kn_slot_index(d: *KnDomain, name: *u8) -> int` | Index of a slot, or -1 |
| `kn_intent_index(d: *KnDomain, name: *u8) -> int` | Index of an intent, or -1 |
| `kn_domain_example_count(d: *KnDomain) -> int` | Number of annotated examples |

<img src="assets/divider.svg" width="100%" alt="">

<a name="training"></a>

## <img src="assets/icons/chart.svg" width="22" height="22" alt=""> Training and models
| Signature | Purpose |
|---|---|
| `kn_train_opts() -> *KnTrainOpts` | Default training options |
| `kn_ai_train(d: *KnDomain, o: *KnTrainOpts) -> *KnAi` | Train NLU and generator |
| `kn_ai_save(ai: *KnAi, path: *u8) -> bool` | Write a `.knm` model |
| `kn_ai_load(path: *u8) -> *KnAi` | Read a `.knm` model |
| `kn_eval(d: *KnDomain, folds: int, o: *KnTrainOpts) -> *KnEval` | k-fold cross-validation |
| `kn_ai_calibrate(ai: *KnAi, folds: int, o: *KnTrainOpts) -> float` | Fit the confidence temperature |

<img src="assets/divider.svg" width="100%" alt="">

<a name="nlu"></a>

## <img src="assets/icons/search.svg" width="22" height="22" alt=""> Understanding (NLU)
| Signature | Purpose |
|---|---|
| `kn_ai_parse(ai: *KnAi, text: *u8) -> *KnFrame` | Text to frame |
| `kn_frame_get(f: *KnFrame, name: *u8) -> *u8` | Value of a slot |
| `kn_frame_all(f: *KnFrame, name: *u8) -> *KnVec` | All values of a multi slot |
| `kn_frame_has(f: *KnFrame, name: *u8) -> bool` | Whether a slot is filled |
| `kn_frame_slot(f: *KnFrame, i: int) -> *KnSlotVal` | The i-th slot with raw text, span and confidence |
| `kn_frame_json(d: *KnDomain, f: *KnFrame) -> *u8` | Frame as JSON |
| `kn_frame_free(f: *KnFrame)` | Release a frame |
| `kn_tokenize(text: *u8) -> *KnToks` | Tokenize, detecting the language |
| `kn_extract_all(t: *KnToks, g: *KnGaz) -> *KnVec` | All entity candidates |
| `kn_resolve(t: *KnToks, all: *KnVec) -> *KnVec` | Pick non-overlapping entities |

A `KnFrame` has `text`, `name` (intent, or `"fallback"`), `conf`, `slots`, `missing`, up to four alternatives in `alt` / `altconf`, and `lang`.

### Normalized values

| Type | Form | Example |
|---|---|---|
| number | plain number | `2.5 lakh` → `250000` |
| ordinal | integer | `twenty first` → `21` |
| money | `amount CODE` | `₹1,200` → `1200 INR` |
| percent | `n%` | `15 percent` → `15%` |
| time | `HH:MM` | `half past six in the evening` → `18:30` |
| date | `YYYY-MM-DD` | `next friday` → `2026-12-18` (if today is 2026-12-13) |
| duration | ISO 8601 | `2 hours and 30 minutes` → `PT2H30M` |
| email, url, phone | lowercase, as written, `+digits` | |
| entity | canonical name | `bombay` → `Mumbai` |

<img src="assets/divider.svg" width="100%" alt="">

<a name="nlg"></a>

## <img src="assets/icons/code.svg" width="22" height="22" alt=""> Generation (NLG)
| Signature | Purpose |
|---|---|
| `kn_vals_new() -> *KnVals` | Empty value set |
| `kn_vals_set(v: *KnVals, name: *u8, value: *u8)` | Set a value |
| `kn_vals_add(v: *KnVals, name: *u8, value: *u8)` | Append to a multi value |
| `kn_vals_from_frame(f: *KnFrame) -> *KnVals` | Values from a parsed frame |
| `kn_ai_say(ai: *KnAi, act: *u8, vals: *KnVals) -> *u8` | Say an act (generator, else template) |
| `kn_nlg_say(d: *KnDomain, act: *u8, vals: *KnVals) -> *u8` | Say an act with templates only |
| `kn_render(d: *KnDomain, tpl: *u8, vals: *KnVals) -> *u8` | Render an inline template |
| `kn_gen_variants(g: *KnGen, d: *KnDomain, act: *u8, vals: *KnVals, count: int) -> *KnVec` | Several generated wordings |
| `kn_nlg_set_seed(s: int)` | Vary `[a\|b]` and template choice |

### Templates

`{slot}` · `{slot:filter}` · `{if slot}…{else}…{end}` · `{if !slot}…{end}` · `[one|two|three]`

Filters: `raw date date0..date4 time time24 money duration words ord ordw commas cap upper lower title plural a noun=seat noun=person/people`.

<img src="assets/divider.svg" width="100%" alt="">

<a name="dialogue"></a>

## <img src="assets/icons/chat.svg" width="22" height="22" alt=""> Dialogue
| Signature | Purpose |
|---|---|
| `kn_ai_reply_to(ai: *KnAi, f: *KnFrame) -> *u8` | Reply to one frame |
| `kn_dialog_new(ai: *KnAi) -> *KnDialog` | Start a conversation |
| `kn_dialog_say(dl: *KnDialog, text: *u8) -> *u8` | One turn, returns the reply |
| `kn_dialog_get(dl: *KnDialog, name: *u8) -> *u8` | Collected slot value |
| `kn_dialog_set(dl: *KnDialog, name: *u8, value: *u8) -> bool` | Inject a slot value |
| `kn_dialog_reset(dl: *KnDialog)` | Clear the state |
| `kn_dialog_free(dl: *KnDialog)` | Release the dialogue |
| `kn_dialog_to_json(dl: *KnDialog) -> *u8` | Save state |
| `kn_dialog_from_json(ai: *KnAi, text: *u8) -> *KnDialog` | Restore state (validated) |

<img src="assets/divider.svg" width="100%" alt="">

<a name="functions"></a>

## <img src="assets/icons/function.svg" width="22" height="22" alt=""> Function mapping
| Signature | Purpose |
|---|---|
| `kn_ai_register(ai: *KnAi, name: *u8, handler: int) -> bool` | Bind a handler to a `function` block |
| `kn_args_get(a: *KnArgs, name: *u8) -> *u8` | Argument as normalized string |
| `kn_args_has(a: *KnArgs, name: *u8) -> bool` | Whether it was given |
| `kn_args_int(a: *KnArgs, name: *u8, dflt: int) -> int` | As integer |
| `kn_args_float(a: *KnArgs, name: *u8, dflt: float) -> float` | As float |
| `kn_args_days(a: *KnArgs, name: *u8, dflt: int) -> int` | Date as days since 1970 |
| `kn_args_minutes(a: *KnArgs, name: *u8, dflt: int) -> int` | Time as minutes after midnight |
| `kn_args_seconds(a: *KnArgs, name: *u8, dflt: int) -> int` | Duration in seconds |
| `kn_args_money(a: *KnArgs, name: *u8, code: **u8) -> float` | Amount and currency code |
| `kn_args_list(a: *KnArgs, name: *u8) -> *KnVec` | Multi-slot values |
| `kn_args_out(a: *KnArgs, key: *u8, value: *u8)` | Add `{key}` for the reply |
| `kn_args_keep(a: *KnArgs, s: *u8) -> *u8` | Keep a result string alive with the arguments |
| `kn_call_json(d: *KnDomain, f: *KnFrame) -> *u8` | The call as JSON, without running it |

A handler has the shape `fn(a: *KnArgs) -> *u8`. Return the result (`{result}`), or call `kn_set_error` and return `null`.

<img src="assets/divider.svg" width="100%" alt="">

<a name="rag"></a>

## <img src="assets/icons/book.svg" width="22" height="22" alt=""> Retrieval (RAG)
| Signature | Purpose |
|---|---|
| `kn_ai_load_kb(ai: *KnAi, path: *u8) -> int` | Load documents into an AI |
| `kn_ai_set_kb(ai: *KnAi, kb: *KnKb)` | Attach a knowledge base |
| `kn_kb_new() -> *KnKb` | Empty knowledge base |
| `kn_kb_load(kb: *KnKb, path: *u8) -> int` | Load a `.kb` file |
| `kn_kb_parse(kb: *KnKb, text: *u8) -> int` | Parse `.kb` text |
| `kn_kb_add(kb: *KnKb, title: *u8, text: *u8) -> *KnDoc` | Add a document |
| `kn_kb_set_meta(d: *KnDoc, key: *u8, value: *u8)` | Set document metadata |
| `kn_kb_search(kb: *KnKb, query: *u8, extra: *KnVec, filters: *KnVals, top: int) -> *KnVec` | Ranked chunks |
| `kn_kb_answer(kb: *KnKb, query: *u8, extra: *KnVec, filters: *KnVals, top: int, min_score: float, min_cov: float, max_sent: int) -> *KnAnswer` | Extractive answer with source |
| `kn_answer_free(a: *KnAnswer)` | Release an answer |
| `kn_kb_eval(kb: *KnKb, questions: *KnVec, titles: *KnVec, min_score: float, min_cov: float) -> *KnKbEval` | Retrieval accuracy |
| `kn_kb_tune(kb: *KnKb, questions: *KnVec, titles: *KnVec, best_score: *float, best_cov: *float) -> float` | Best refusal thresholds |

<img src="assets/divider.svg" width="100%" alt="">

<a name="utilities"></a>

## <img src="assets/icons/terminal.svg" width="22" height="22" alt=""> Utilities
| Signature | Purpose |
|---|---|
| `kn_error() -> *u8` | Last error message |
| `kn_set_error(msg: *u8)` | Record an error (use in handlers) |
| `kn_free(p: *u8)` | Release library memory |
| `kn_set_today(y: int, m: int, d: int)` | Fix the current date |
| `kn_set_date_order(dmy: int)` | 1 day/month, 0 month/day |
| `kn_detect_lang(text: *u8) -> int` | Language of a text |
| `kn_say_date(iso: *u8, style: int) -> *u8` | Date in words |
| `kn_say_time(hhmm: *u8, style: int) -> *u8` | Time in words |
| `kn_say_money(val: *u8) -> *u8` | Money in words |
| `kn_num_to_words(v: int) -> *u8` | Number in words |

### GPU batches
| Signature | Purpose |
|---|---|
| `kn_nlu_batch_gpu(nlu: *KnNlu, ctx: *KgCtx, texts: *KnVec) -> *f32` | Intent probabilities on a device |
| `kn_nlu_batch_cpu(nlu: *KnNlu, texts: *KnVec) -> *f32` | The same on the host |
| `kn_kb_dense_gpu(kb: *KnKb, ctx: *KgCtx, queries: *KnVec) -> *f32` | Retrieval similarity on a device |
| `kn_kb_dense_cpu(kb: *KnKb, queries: *KnVec) -> *f32` | The same on the host |

GPU functions need KGPU and are absent when built with `-DKN_NO_GPU=1`.

<img src="assets/divider.svg" width="100%" alt="">

<a name="format"></a>

## <img src="assets/icons/folder.svg" width="22" height="22" alt=""> Domain format (`.knl`)

| Line | Meaning |
|---|---|
| `domain name` | Domain name |
| `langs: en, hi` | Reply languages, first is default |
| `threshold: 0.45` | Below this confidence the answer is `fallback` |
| `entity city: Delhi = dilli \| Goa` | Entity type, canonical = synonyms |
| `slot from: city` | Slot of a type; add `multi` for several values |
| `intent name` | Starts an intent |
| `requires:` / `optional:` | Slot lists |
| `ask slot:` / `ask.xx slot:` | Question for a missing slot |
| `example: ... [text](slot)` | Annotated training sentence |
| `act name` | Starts a reply |
| `template:` / `template.xx:` | Reply wording |
| `say: k=v, ... => sentence` | Generator training pair (`say.xx:` per language) |
| `function name` | `intent:`, `args:`, `returns:`, `says:`, `confirm:` |
| `rag` | `intent:`, `top:`, `min_score:`, `min_coverage:`, `filter:`, `says:` |
| `# ...` | Comment |

Slot types: `text number ordinal money percent time date duration email url phone`, or an entity name. Arguments are written `name`, `name?`, `name = value` or `arg <- slot`. In a `rag` block the defaults are `top` 3, `min_score` 0.25 and `min_coverage` 0.35.

<img src="assets/divider.svg" width="100%" alt="">

<a name="command-line-tool"></a>

## <img src="assets/icons/terminal.svg" width="22" height="22" alt=""> Command line tool

`<model>` is a `.knm` model or a `.knl` domain (trained on the spot).

| Command | Does |
|---|---|
| `train domain.knl [-o model.knm] [--epochs N] [--seed N] [-v]` | Train and save |
| `parse <model> "text" [--today YYYY-MM-DD]` | Frame as JSON |
| `say <model> <act> slot=value ...` | Word an act |
| `chat <model>` | Conversation in the terminal |
| `extract "text"` | Entities only |
| `eval domain.knl [folds]` | Cross-validation |
| `calibrate domain.knl [-o model.knm] [folds]` | Fit temperature |
| `batch <model> file.txt` | One utterance per line, GPU or host |
| `ask <model> --kb docs.kb "question"` | Function call or retrieval |
| `call <model> "text"` | Function call as JSON |
| `kb search docs.kb "question" [--top N]` | Retrieval without a domain |
| `kb info docs.kb` | Documents and chunks |
| `kb eval\|tune docs.kb questions.tsv [--min-score S] [--min-cov C]` | Retrieval accuracy and thresholds |
| `kbbatch docs.kb questions.txt` | Dense retrieval in a batch |
| `check domain.knl [--strict]` | Lint a domain |
| `detect "text"` | Language and evidence |
| `bench <model> [--kb docs.kb]` | Throughput |
| `info <model>` | Model summary |
| `version` | Version |

Every command accepts `--lang xx`. `parse`, `chat`, `ask` and `bench` accept `--kb` (repeatable).

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="KNLPAI. MIT License. Copyright © 2026 Divyanshu Sinha"></p>
