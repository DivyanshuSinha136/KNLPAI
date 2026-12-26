<p align="center"><img src="assets/banner.svg" width="100%" alt="KNLPAI"></p>

<h1 align="center">Contributing</h1>

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><a href="#setup">Setup</a> · <a href="#flow">Workflow</a> · <a href="#tests">Tests</a> · <a href="#recipes">Common changes</a> · <a href="#report">Reporting bugs</a></p>

Thank you for helping. Reviews of the non-English lexicons by native speakers are especially welcome.

<img src="assets/divider.svg" width="100%" alt="">

<a name="setup"></a>

## <img src="assets/icons/rocket.svg" width="22" height="22" alt=""> Setup

```sh
kcs install ../kgpu        # optional
kcs build --release
kcs test
```

Without KGPU, build with `-DKN_NO_GPU=1`.

<img src="assets/divider.svg" width="100%" alt="">

<a name="flow"></a>

## <img src="assets/icons/branch.svg" width="22" height="22" alt=""> Workflow

1. Open an issue first for large changes.
2. Branch from the default branch: `feature/short-name` or `fix/short-name`.
3. Make one focused change and add a test for it.
4. Run `kcs test`, and `knlpai check` on any domain you touched.
5. Update the docs, and add a line to `CHANGELOG.md`.
6. Open a pull request that says what changed, why, and how you verified it.

<img src="assets/divider.svg" width="100%" alt="">

<a name="tests"></a>

## <img src="assets/icons/check.svg" width="22" height="22" alt=""> Tests

| File (in `tests/`) | Covers |
|---|---|
| `test_nlu`, `test_nlg`, `test_ent` | Parsing, wording, entities |
| `test_dialog`, `test_fn` | Dialogue and function mapping |
| `test_rag`, `test_rag_lang` | Retrieval |
| `test_lang`, `test_poly` | Eight languages |
| `test_eval`, `test_lint` | Calibration, evaluation, linter |
| `test_memory`, `test_memory_lang` | Leaks |
| `test_fuzz` | Hostile input |
| `test_gpu` | KGPU batches (needs KGPU) |

Tests use `t_check`, `t_streq` and `t_done` from `tests/common.kc`. Fix the date with `kn_set_today` so results do not change from day to day.

<img src="assets/divider.svg" width="100%" alt="">

<a name="recipes"></a>

## <img src="assets/icons/code.svg" width="22" height="22" alt=""> Common changes

- **New language word or phrase:** edit `src/lex_xx.kc`, add a case in `tests/test_lang.kc`.
- **New reply wording:** edit `src/msgs.kc` or add `template.xx:` to a domain.
- **New entity scanner:** add it in `src/ent.kc`, call it from `kn_extract_all`, document its normalized form in `API.md`.
- **Model format change:** bump `KN_MAGIC` in `src/model.kc` and note it in the changelog.
- **Corpus:** change the generator in `tools/` and regenerate; do not hand-edit generated `.knl` files.

<img src="assets/divider.svg" width="100%" alt="">

<a name="report"></a>

## <img src="assets/icons/alert.svg" width="22" height="22" alt=""> Reporting bugs

Include the KNLPAI version (`knlpai version`), your `kcs` version and platform, the smallest domain and input that reproduce it, and expected against actual output. Do not include private user text.

Contributions are accepted under the [MIT License](LICENSE). Please follow [CODE-OF-SOURCE.md](CODE-OF-SOURCE.md).

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="KNLPAI. MIT License. Copyright © 2026 Divyanshu Sinha"></p>
