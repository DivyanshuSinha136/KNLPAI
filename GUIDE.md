<p align="center"><img src="assets/banner.svg" width="100%" alt="KNLPAI"></p>

<h1 align="center">Guide: build your own assistant</h1>

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><a href="#setup">Setup</a> · <a href="#domain">Domain</a> · <a href="#check">Check and train</a> · <a href="#talk">Talk</a> · <a href="#function">Functions</a> · <a href="#rag">Documents</a> · <a href="#improve">Improve</a> · <a href="#trouble">Troubleshooting</a></p>

This guide builds a small smart-home assistant, then adds a function and a knowledge base.

<img src="assets/divider.svg" width="100%" alt="">

<a name="setup"></a>

## <img src="assets/icons/rocket.svg" width="22" height="22" alt=""> 1. Set up

You need the KingCobra toolchain with `kcs`. GPU support is optional.

```sh
kcs install ../kgpu     # optional; otherwise build with -DKN_NO_GPU=1
kcs install .
kcs build --release     # build/release/knlpai
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="domain"></a>

## <img src="assets/icons/folder.svg" width="22" height="22" alt=""> 2. Write a domain

A domain is one text file. Save this as `home.knl`:

```text
domain home

entity device: light = lights, lamp | fan | heater | tv = television
entity room: kitchen | bedroom = bed room | living room = lounge, hall

slot device: device
slot room: room
slot wait: duration

intent turn_on
  requires: device
  optional: room, wait
  ask device: Which device?
  example: turn on the [lights](device) in the [kitchen](room)
  example: switch on the [fan](device)
  example: please turn on the [tv](device) in the [living room](room)
  example: start the [heater](device) in the [bedroom](room) in [10 minutes](wait)
  example: turn the [tv](device) on

intent turn_off
  requires: device
  optional: room, wait
  ask device: Which device?
  example: turn off the [lights](device) in the [bedroom](room)
  example: switch off the [fan](device)
  example: switch the [fan](device) off
  example: turn the [lights](device) off in [1 hour](wait)
  example: shut down the [tv](device) in [2 hours](wait)

intent out_of_scope
  example: what is the time
  example: tell me a story
  example: play some music
  example: who are you

act turn_on
  template: Turning on the {device}{if room} in the {room}{end}{if wait}, in {wait}{end}.
act turn_off
  template: Turning off the {device}{if room} in the {room}{end}{if wait}, in {wait}{end}.
act fallback
  template: I can switch devices on and off.
```

- `entity` lines list canonical names and their synonyms.
- `[text](slot)` marks a slot inside an example.
- `requires:` slots are asked for when missing.

<img src="assets/divider.svg" width="100%" alt="">

<a name="check"></a>

## <img src="assets/icons/check.svg" width="22" height="22" alt=""> 3. Check, then train

```sh
knlpai check home.knl --strict        # finds what silently makes a model worse
knlpai train home.knl -o home.knm
knlpai info  home.knm
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="talk"></a>

## <img src="assets/icons/chat.svg" width="22" height="22" alt=""> 4. Talk to it

```sh
knlpai parse home.knm "switch the lamp off in 2 hours"
knlpai chat  home.knm
```

From code:

```kingcobra
import "knlpai.kc";

fn main() -> int {
    let ai = kn_ai_load("home.knm");
    if (ai == null) { println("error:", kn_error()); return 1; }
    let dl = kn_dialog_new(ai);
    println(kn_dialog_say(dl, "turn on the television in the lounge"));
    return 0;
}
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="function"></a>

## <img src="assets/icons/function.svg" width="22" height="22" alt=""> 5. Call your own code

Add to `home.knl` and train again:

```text
function set_power
  intent: turn_on
  args: device, room?
```

```kingcobra
fn set_power(a: *KnArgs) -> *u8 {
    if (kn_eq(kn_args_get(a, "device"), "heater")) { kn_set_error("the heater is locked"); return null; }
    return kn_args_keep(a, sprintf("%s is on", kn_args_get(a, "device")));
}

// after loading the model: handlers are not stored in .knm files
kn_ai_register(ai, "set_power", &set_power as int);
```

To dispatch elsewhere, `knlpai call home.knm "turn on the fan"` prints the call as JSON.

To require a yes before the call runs, add `confirm: yes` to the function block.

<img src="assets/divider.svg" width="100%" alt="">

<a name="rag"></a>

## <img src="assets/icons/search.svg" width="22" height="22" alt=""> 6. Answer from documents

A `.kb` file holds documents separated by `---`:

```text
title: Heater safety
topic: heater

Keep the heater one metre away from curtains. It switches itself off after four hours.
```

Declare an intent (say `ask_manual`, with a few example questions), then bind it:

```text
rag
  intent: ask_manual
```

```sh
knlpai ask home.knm --kb manual.kb "when does the heater switch off"
```

Write one question per line, a tab, then the expected document title, and tune the refusal thresholds:

```sh
knlpai kb tune manual.kb questions.tsv
```

<img src="assets/divider.svg" width="100%" alt="">

<a name="improve"></a>

## <img src="assets/icons/chart.svg" width="22" height="22" alt=""> 7. Improve it

```sh
knlpai eval      home.knl 5               # accuracy, slot F1, per-intent scores, calibration
knlpai calibrate home.knl -o home.knm     # fit the confidence temperature
knlpai bench     home.knm
```

Add more phrasings per intent first; it usually helps more than any setting. Keep real user sentences aside as a held-out test.

<img src="assets/divider.svg" width="100%" alt="">

<a name="trouble"></a>

## <img src="assets/icons/alert.svg" width="22" height="22" alt=""> Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Unrelated text gets a confident intent | Add `out_of_scope` examples, then calibrate |
| One-word greetings fall back | Add more examples of them |
| "the function 'x' is not registered" | Call `kn_ai_register` after loading |
| Model file is refused | It is an older format; train again (current: `KNLPAI04`) |
| Wrong day and month | `kn_set_date_order(0)` for month/day |
| Wrong language picked | Pass `--lang xx` or set `kn_force_lang` |
| Build fails on `kgpu.kc` | Install KGPU, or build with `-DKN_NO_GPU=1` |

More examples are in [`examples/`](examples).

<img src="assets/divider.svg" width="100%" alt="">

<p align="center">
<a href="README.md">README</a> · <a href="GUIDE.md">Guide</a> · <a href="API.md">API</a> · <a href="ARCHITECTURE.md">Architecture</a> · <a href="CONTRIBUTE.md">Contribute</a> · <a href="CODE-OF-SOURCE.md">Code of source</a> · <a href="LICENSE">License</a>
</p>

<p align="center"><img src="assets/footer.svg" width="100%" alt="KNLPAI. MIT License. Copyright © 2026 Divyanshu Sinha"></p>
