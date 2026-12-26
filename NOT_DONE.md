# What is not done yet (knlpai 1.2.0)

Honest status. "Verified" means a test in `tests/` covers it (15 files, 522 checks, run with `kcs test`; the GPU file only runs where KGPU is installed). This session ran them with `-DKN_NO_GPU=1` on Linux x86-64 with kcs 2.10.2: all pass.

## Verified
* English NLU/NLG, function mapping, RAG, dialogue, linter, memory behaviour, fuzzing.
* Eight languages **end to end** (`tests/test_poly.kc`): intent, slots, replies, dialogue that asks in the user's language, the language tags and the linter's view of them. Entities in every language (`tests/test_lang.kc`). Retrieval in seven languages (`tests/test_rag_lang.kc`).
* Calibration (ECE, temperature saved in the model), per-intent precision / recall, retrieval evaluation and tuning (`tests/test_eval.kc`), multi-script fuzzing and leak tests in other languages.

## Not done
1. **Small data.** The polyglot domain has 5-10 examples per intent and language (4-fold intent accuracy 0.84, mostly one-word greetings). A real product needs more examples per language; the held-out test sentences pass, but they were written by the same hand as the training ones.
2. **No native-speaker review** of the lexicons (`src/lex_xx.kc`), the built-in messages (`src/msgs.kc`), the stemmer rules, the stop lists or the example phrases. Hindi, Arabic and Russian especially. This cannot be done here.
3. **Entity values are said in their canonical (usually English) form** in replies: "Tokyo" in a Japanese sentence. There are no per-language display names.
4. **Numbers in words:** Hindi and Arabic are said as digits; Arabic 11-19 as words is not parsed; Spanish/German/Russian number words are said only below one million; ordinal words exist only for English (other languages: "5º", "5.", "5-й", "第5").
5. **Known grammar gaps:** Hindi "कल" is always read as *tomorrow* and "परसों" as the day after tomorrow; German "viertel sechs" (5:15) and "dreiviertel" in dates; Chinese casual numerals like 三百二; Russian oblique cases only partly; Arabic months are the Gregorian and some Levantine names; no "this weekend", date ranges, or regional calendars; a bare "at 5" is guessed (1-6 and 12 afternoon).
6. **Language detection is heuristic**: short Latin phrases with no known word default to English; Han-only text is told Chinese from Japanese by marker words; only the eight languages are known (no French, Portuguese, Korean...). `--lang` overrides it.
7. **Retrieval:** the stemmers are light rules (no dictionary, no German compounds, no Arabic roots); Chinese / Japanese bigrams add noise, so `min_coverage` often needs `kb tune`; matching across languages (a Spanish question to a German document) and synonyms ("luggage" -> "baggage") still need an entity synonym; no semantic embeddings.
8. **Calibration covers the intent probabilities only**; slot confidences stay heuristic. With few examples per intent the temperature fit is rough.
9. **Not run:** GPU batches on a real GPU (KGPU was not available in this session, `test_gpu` was skipped), Windows, macOS.

## Limits that remain from 1.0 / 1.1
* A model without `out_of_scope` examples is overconfident on unrelated text.
* The learned generator is a trigram model (its best sentence is reliable, random samples are not); RAG answers are extractive and lexical.
* Library globals (today's date, date order, reply language, forced language, NLG seed, last error, retrieval language hint) are not thread-safe: use one thread per process or serialize calls.
