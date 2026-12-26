<p align="center"><img src="assets/banner.svg" width="100%" alt="KNLPAI"></p>

<h1 align="center">Code of source</h1>

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><a href="#principles">Principles</a> · <a href="#style">Style</a> · <a href="#safety">Memory and safety</a> · <a href="#origin">Origin and licensing</a> · <a href="#conduct">Conduct</a></p>

The standards that source code in KNLPAI is expected to meet.

<img src="assets/divider.svg" width="100%" alt="">

<a name="principles"></a>

## <img src="assets/icons/shield.svg" width="22" height="22" alt=""> Principles

1. **KingCobra only.** No C in the library.
2. **No hidden models.** Nothing is downloaded or called at run time.
3. **Honest claims.** A feature counts as verified only when a test covers it. Gaps go in `NOT_DONE.md`.
4. **Deterministic where possible.** Seeds and dates can be fixed.

<img src="assets/divider.svg" width="100%" alt="">

<a name="style"></a>

## <img src="assets/icons/code.svg" width="22" height="22" alt=""> Style

- Public names start with `kn_` (functions), `Kn` (types) or `KN_` / `KL_` (constants).
- Indent with four spaces.
- Start each source file with a comment saying what it does and who wrote it.
- Document public functions with `///`.
- Failing functions return `null` (or `false`, or `-1`) and record why with `kn_set_error`.

```kingcobra
/// the value collected so far for a slot (null when none)
fn kn_dialog_get(dl: *KnDialog, name: *u8) -> *u8 { return kn_vals_get(dl->vals, name); }
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="safety"></a>

## <img src="assets/icons/check.svg" width="22" height="22" alt=""> Memory and safety

- Free what a request allocates; use arenas for scratch work. The memory tests must stay green.
- Treat every domain, model file, knowledge base, JSON state and message as hostile. Check sizes, counts and types before using them.
- Never put secrets in error messages: handler errors are shown to users.
- New globals must be listed as not thread-safe.

<img src="assets/divider.svg" width="100%" alt="">

<a name="origin"></a>

## <img src="assets/icons/license.svg" width="22" height="22" alt=""> Origin and licensing

- Submit only code and data you wrote or have the right to license under MIT.
- Name the source and licence of any borrowed material in the file that uses it.
- Do not add real personal data to domains, knowledge bases or tests.
- Keep existing copyright and author notices.

<img src="assets/divider.svg" width="100%" alt="">

<a name="conduct"></a>

## <img src="assets/icons/chat.svg" width="22" height="22" alt=""> Conduct

Be respectful and specific. Criticise code, not people. Harassment and discrimination are not accepted. The maintainer may edit or remove contributions and comments that break these rules. Report problems privately to the maintainer, Divyanshu Sinha.

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="KNLPAI. MIT License. Copyright © 2026 Divyanshu Sinha"></p>
