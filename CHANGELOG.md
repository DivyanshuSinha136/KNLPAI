# Changelog

## 1.2.0 (see NOT_DONE.md for what is still open)
* **Multilingual end to end**: `data/polyglot.knl` (eight languages) and `tests/test_poly.kc` (intent, slots and replies for held-out sentences in every language, the language tags, dialogue that asks in the user's language). Found and fixed on the way: the learned generator folded case and accents (German nouns, `¡ Reservado`), the linter checked `say.xx` pairs in English.
* **Multilingual retrieval**: stop words and stemmers (es de ru ar hi), character bigrams (zh ja), code-point typo repair and n-grams, a sentence splitter for all scripts, `data/polyglot.kb`, `tests/test_rag_lang.kc`.
* Intent character n-grams are of code points. **Model files are version 4** (`KNLPAI04`): older ones are refused with a message and must be trained again.
* **Calibration and measurement**: precision / recall per intent and expected calibration error in `knlpai eval`; temperature scaling (`knlpai calibrate`, `kn_ai_calibrate`, stored in the model); `kb eval` / `kb tune` for retrieval thresholds; `knlpai bench`; `knlpai detect` and `--lang`.
* Linter knows `template.xx` / `ask.xx` / `say.xx` / `langs:`. Tests: 15 files, 522 checks (multi-script fuzzing, leak tests in other languages).
* (earlier in 1.2.0)
* **Hardening**: a fuzz test (hostile text, templates, knowledge bases, domains, damaged model files); every request path is leak-free and a regression test guards it (`mem_stats`); scratch arenas for retrieval and beam search; `kn_free`; `kn_args_keep` for handler results; `kn_set_error` copies its message.
* **Domain linter**: `kn_domain_lint` / `knlpai check` finds what silently makes a model worse; `returns:` in function blocks.
* **Dialogue**: confirmation before side-effecting functions (`confirm:`), corrections while confirming, "start over", slots injected from outside (`kn_dialog_set`), dialogue state as JSON (`kn_dialog_to_json` / `kn_dialog_from_json`, untrusted input is validated); a strict JSON reader.
* **Languages**: English, Spanish, German, Hindi (Devanagari), Chinese, Japanese, Arabic, Russian. UTF-8 tokenizer for all scripts with case/diacritic folding and digits of every script; CJK segmentation by lexicon; language detection; concept lexicons (`lex_xx.kc`) and concept-based entity scanners for numbers, dates, times, durations, money and percent; verbalizers per language (dates, times, durations, money, number words, plural forms, lists, case); `template.xx:` / `ask.xx` / `say.xx:` / `langs:` in the domain format; per-turn reply language; yes/no/reset words and built-in messages in every language.

## 1.1.0
* **Function mapping**: `function` blocks in the domain bind an intent to a KingCobra function; its arguments are slots (`args: from, to, passengers = 1, note?, origin <- from`). `kn_ai_register(ai, name, &handler)`, typed argument access (`kn_args_int/float/days/minutes/seconds/money/list`), extra reply values (`kn_args_out`), required arguments are asked for by the dialogue manager, results and errors reach the reply templates (`{result}`, `{error}`), `kn_call_json` gives the same call as `{"function":..,"arguments":{..},"missing":[..]}`.
* **RAG**: knowledge bases (`.kb` files or `kn_kb_add`), chunking, BM25 + hashed-embedding hybrid search with typo repair, metadata filters and query boosts from slots, extractive answers with their source, refusal by score and coverage; `rag` blocks bind an intent to retrieval; dense scoring of question batches on a KGPU device (`kn_kb_dense_gpu`).
* Multi-value slots are said as lists. Model files are version 3 (`KNLPAI03`) and carry the knowledge base; version 2 files are refused with a clear message.
* CLI: `ask`, `call`, `kb search|info`, `kbbatch`, `--kb`. Examples 05 and 06. Tests: 6 files, 177 checks.

## 1.0.0
First release. Tokenizer, entity extractors (numbers, ordinals, money, percent, time, date, duration, e-mail, URL, phone, domain entities with synonyms and fuzzy matching), intent classifier, BIO slot tagger, slot normalization with back-off, template engine, learned generator, dialogue manager, `.knl` domain format, `.knm` model files, KGPU batch scoring, the `knlpai` tool, tests and examples.
