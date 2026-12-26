<p align="center"><img src="assets/banner.svg" width="100%" alt="KNLPAI: natural language understanding and generation for KingCobra"></p>

<h1 align="center">KNLPAI</h1>
<p align="center"><em>NLU + NLG for KingCobra, with function mapping and RAG</em></p>

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center">
<img alt="version 1.2.0" src="assets/badge-version.svg">
<img alt="MIT license" src="assets/badge-license.svg">
<img alt="language KingCobra" src="assets/badge-language.svg">
<img alt="8 natural languages" src="assets/badge-languages.svg">
</p>

**NLU** turns text into *slots*. **NLG** turns *slots* into text. An intent can call a function whose arguments are those slots, or answer from your documents. KNLPAI is written entirely in KingCobra (no C), is built with `kcs`, and can optionally score batches on a GPU through KGPU.

<p align="center">
<a href="#quick-start">Quick start</a> · <a href="#features">Features</a> · <a href="#cli">CLI</a> · <a href="#languages">Languages</a> · <a href="#quality">Quality</a> · <a href="#limits">Limits</a> · <a href="#docs">Docs</a>
</p>

<img src="assets/divider.svg" width="100%" alt="">

<a name="quick-start"></a>

## <img src="assets/icons/rocket.svg" width="22" height="22" alt=""> Quick start

```sh
kcs install ../kgpu            # once: KGPU is a dependency (or build with -DKN_NO_GPU=1 to leave GPU support out)
kcs install .                  # then `import "knlpai.kc";` works anywhere
kcs build --release            # builds the tool: build/release/knlpai
kcs test                       # 15 test files (the GPU file is skipped without KGPU)
```

```kingcobra
import "knlpai.kc";

fn main() -> int {
    kn_set_today(2026, 12, 13);                                  // reproducible dates
    let dom = kn_domain_load("data/travel.knl");
    let ai  = kn_ai_train(dom, kn_train_opts());

    // NLU: text -> slots
    let f = kn_ai_parse(ai, "book 2 tickets from bengaluru to new york on march 3rd in business class");
    // f->name = "book_flight"  passengers=2  from=Bangalore  to=New York  date=2027-03-03  cabin=business

    // NLG: slots -> text
    println(kn_ai_say(ai, "book_flight", kn_vals_from_frame(f)));
    // "You're all set: a flight from Bangalore to New York on Wednesday, March 3rd, 2027."
    return 0;
}
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="features"></a>

## <img src="assets/icons/layers.svg" width="22" height="22" alt=""> Features

| Part | What it does |
|---|---|
| **Tokenizer** | Words, numbers, e-mails, URLs, phone numbers, currency symbols, `a.m.`/`p.m.`, with byte offsets into the original text |
| **Entity extractors** | Numbers, ordinals, money, percent, durations, times, dates, e-mail, URL, phone, and your own entity types with synonyms, plurals and misspelling tolerance. Every value is normalized |
| **Intent classifier** | Hashed n-gram features, embedding bag, tanh layer, softmax, trained with Adagrad |
| **Slot tagger** | BIO tagging with an averaged structured perceptron and Viterbi decoding |
| **Template engine** | Typed `{slot}` wording, filters, `{if}`/`{else}`, `[a\|b\|c]` variation, agreement and list joining |
| **Learned generator** | Act-conditioned trigram model with beam search or sampling |
| **Dialogue manager** | Keeps slots across turns, asks for what is missing, switches intents, confirms |
| **Function mapping** | An intent calls a KingCobra function; its arguments are slots |
| **RAG** | BM25 + hashed-embedding search, extractive answers with their source, refusal when uncovered |
| **GPU batches** | `kn_nlu_batch_gpu` runs the dense layers on a KGPU device |
| **Models** | One `.knm` file holds domain, network, tagger, generator, documents and temperature |

```mermaid
flowchart LR
    A[User text] --> B[Tokenize<br/>and entities]
    B --> C[NLU<br/>intent + slots]
    C --> D{Dialogue<br/>manager}
    D -->|slot missing| E[Ask]
    D -->|function| F[Your handler]
    D -->|rag| G[Documents]
    F --> H[NLG]
    G --> H
    E --> I[Reply]
    D -->|plain intent| H
    H --> I
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="cli"></a>

## <img src="assets/icons/terminal.svg" width="22" height="22" alt=""> Command line

```sh
knlpai train data/travel.knl -o travel.knm
knlpai parse travel.knm "fly from delhi to goa tomorrow at 6 pm" --today 2026-12-13
knlpai say   travel.knm book_flight from=Pune to=Goa date=2026-12-24
knlpai chat  travel.knm
knlpai extract "pay 2.5 lakh rupees by 5th of march at half past six"
knlpai eval  data/travel.knl 5
```

The full command list is in [API.md](API.md#command-line-tool).

<img src="assets/divider.svg" width="100%" alt="">

<a name="functions"></a>

## <img src="assets/icons/function.svg" width="22" height="22" alt=""> Function mapping and RAG

```text
function book_flight                # in the domain file
  intent: book_flight
  args: from, to, date, passengers = 1, cabin = economy
  says: booked

rag
  intent: ask_policy
  filter: topic <- topic            # document metadata key <- slot
  says: policy_answer
```

```kingcobra
fn book(a: *KnArgs) -> *u8 {
    let n = kn_args_int(a, "passengers", 1);
    kn_args_out(a, "ref", "KN4821");                       // {ref} in the reply template
    return kn_args_keep(a, sprintf("%d seat(s)", n));      // {result}
}

kn_ai_register(ai, "book_flight", &book as int);
kn_ai_load_kb(ai, "data/airline_policy.kb");
let dl = kn_dialog_new(ai);
kn_dialog_say(dl, "book a flight");                  // asks "Where will you be flying from?"
kn_dialog_say(dl, "how much luggage can i carry");   // answers from the documents, with the source
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="languages"></a>

## <img src="assets/icons/globe.svg" width="22" height="22" alt=""> Languages

English, Spanish, German, Hindi (Devanagari), Chinese, Japanese, Arabic and Russian, end to end: tokenizing, entities, intents, slots, reply wording and retrieval. The vocabulary and grammar were written from general knowledge of each language, so **a native speaker's review is still needed**.

```text
langs: en, hi, zh          # reply languages; the first is the default
```

`data/polyglot.knl` covers all eight. `data/polyglot_big.knl` (about 2,100 examples) and `data/polyglot_xl.knl` (about 14,000) are generated by `tools/make_corpus.py` and `tools/make_corpus_xl.py`. Scores on them are inflated because the sentences come from templates, so judge the model on real phrasing.

<img src="assets/divider.svg" width="100%" alt="">

<a name="quality"></a>

## <img src="assets/icons/chart.svg" width="22" height="22" alt=""> Quality

Figures reported by the project; re-run with `knlpai eval`.

| Domain | Method | Intent accuracy | Slot precision / recall / F1 |
|---|---|---|---|
| travel | 5-fold | 0.76 | 0.96 / 0.99 / 0.97 |
| pizza | 5-fold | 0.79 | 0.97 / 1.00 / 0.99 |
| polyglot (8 languages) | 4-fold | 0.84 | F1 0.97 |

Training sets are tiny. Most intent misses are one-word utterances such as "hello" or "cheers" that occur only once.

<img src="assets/divider.svg" width="100%" alt="">

<a name="limits"></a>

## <img src="assets/icons/alert.svg" width="22" height="22" alt=""> Limits you should know

- Eight languages only. Language detection is heuristic; `--lang` or `kn_force_lang` overrides it.
- `13/12/2026` is day/month by default (`kn_set_date_order(0)` for US order).
- Slot confidences are heuristic. Only intent confidences can be calibrated.
- Add an `out_of_scope` intent, or the model is overconfident on unrelated text.
- RAG is lexical, not semantic. Answers are whole sentences from your documents.
- Library globals are not thread-safe.
- GPU batches were verified on KGPU's CPU interpreter only; Windows and macOS were not run.

See [NOT_DONE.md](NOT_DONE.md) for the full status.

<img src="assets/divider.svg" width="100%" alt="">

<a name="docs"></a>

## <img src="assets/icons/book.svg" width="22" height="22" alt=""> Documentation

| Document | Read it for |
|---|---|
| [GUIDE.md](GUIDE.md) | Building your own assistant, step by step |
| [API.md](API.md) | Functions, domain format, CLI |
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the pieces fit together |
| [CONTRIBUTE.md](CONTRIBUTE.md) | Setting up and sending changes |
| [CODE-OF-SOURCE.md](CODE-OF-SOURCE.md) | Source code standards |
| [docs/KNLPAI.md](docs/KNLPAI.md) | The long-form reference |
| [CHANGELOG.md](CHANGELOG.md) | Release history |

<img src="assets/divider.svg" width="100%" alt="">

<a name="license"></a>

## <img src="assets/icons/license.svg" width="22" height="22" alt=""> License

[MIT](LICENSE). Copyright © 2026 Divyanshu Sinha. See [COPYRIGHT](COPYRIGHT).

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="KNLPAI. MIT License. Copyright © 2026 Divyanshu Sinha"></p>
