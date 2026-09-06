# Scenarios: start with something you do

**Make scenarios the main entrance; retain anatomy and pathways as reference views.** This is an illustrated explanation, not a scan or a simulation. Decisions come first; the schema and content-agent seeds are implementation reference.

## 1. Browse one list at a time

Keep **280px / flexible brain / 410px**. The [home screenshot](screens/current-home.png) already has two competing scroll areas. Replace them with text tabs: **Scenarios · Anatomy · Pathways**, one searchable list at a time; `/` focuses search. Preserve the hierarchy and all 71 routes in their respective tabs.

Scenarios groups: **Sensing, Moving, Feeling, Thinking, States of mind**. A new visitor lands on **Reach for a cup**, Moving expanded, right pane showing its overview, brain neutral and still. Existing anatomy/pathway deep links bypass this landing.

Start replaces the left catalogue with **← All scenarios**, the story title and numbered stages—not the anatomical tree. Tabs pause and preserve the story; returning restores its outline, paused. Another scenario opens its overview. Reuse **Explore next** in reference panes for **Scenarios involving this** links, derived from scenario references.

## 2. A stepper, not a timeline

Use **5–8 stages**, direct stage selection and **Previous · Play/Pause · Next**. No scrubber: teaching order is not neural time. Start opens stage 1 without auto-advance. Manual steps cancel previous cues/timers, cue once, then hold. Play advances after **8 seconds** by default; Pause preserves remaining time. Stop at the end with Replay, never loop. Pause on tab hiding, camera manipulation or drilling.

**Camera:** on Start, frame the whole story's referenced anatomy with **15% padding**, accounting for both viewport dimensions; reuse the **700ms** eased flight. Hold between stages. An authored view change may reveal hidden anatomy, but never zoom into every relay. Drag cancels flights and holds the user's pose until Reframe. The [gyrus](screens/current-gyrus.png) and [nucleus](screens/current-nucleus.png) demonstrate why emphasis/glass should do most of the work.

**Sync:** one stage and cue clock control heading, number, outline, linked text, active sets and tubes. References in one group appear together; later groups join them and stay bright until the boundary. Their text links brighten simultaneously. Hover/focus previews never change the stage or paragraph.

**Drill:** clicking a structure, mesh or pathway opens its existing pane, keeping the stage outline and **← Back to Reach for a cup · 3 of 6**. Save stage, cue time, camera/target, scroll and keyboard focus once; nested exploration must not overwrite that return point. Return restores everything, paused. Mesh clicks keep the camera; text links may fly.

Use `#scenario=reach-for-a-cup&stage=prepare-reach`; omit stage for overview. Push history on entry/drill, replace on stepping, restore snapshots on browser Back. Reloaded stage links start paused with authored framing.

**Input:** drag rotates, right-drag pans, wheel zooms; preserve the **4px** click/drag threshold. Blank-canvas clicks do nothing. With viewer/stepper focus: `←/→` stage, Space play/pause (**not inflate**), `F` frame active set, `R`/Reframe restore story framing, Escape return before climbing anatomical parents. Drilled pathway arrows step stations. Tab reaches every control/link; native Enter/Space activation remains. Ignore shortcuts in editable fields/other controls. Provide visible focus, polite stage announcements without moving focus, and text-link equivalents for 3D targets.

## 3. Right pane: exact order

| Scenario overview | Active stage |
|---|---|
| 1. Group breadcrumb | 1. Scenario breadcrumb → overview with Resume |
| 2. Title + one-sentence premise | 2. Stage title + “3 of 6” |
| 3. Start / Resume | 3. What happens: **40 words maximum** |
| 4. Numbered stage preview | 4. **Taking part:** ≤5 structure links with short roles, then ≤2 pathway links |
| 5. Visible uncertainty/scope sentence | 5. Essential uncertainty/missing-anatomy notes, visible when relevant |
| 6. **Sources**, collapsed | 6. **Sources**, collapsed to stage citations |
| | 7. Previous · Play/Pause · Next, pinned within pane |

Move the preview left on Start; never duplicate it. Taking part labels groups **Together / Then**, so colour is not the only cue. Finish offers **Choose another scenario**.

The [pathway screenshot](screens/current-pathway.png) puts a long summary before its route. Do **not** copy the structure template: no Why it matters, Function, damage, facts, connection-chip clouds, textbook, encyclopedia or live research. These remain behind drilling. No cards, meters, heatmap scales, floating labels, speed slider or achievements.

## 4. Activity extends the existing emphasis rule

Retain background `#0a0a0b`, pane `#0d0d0f`, 24px headings, 14px narrative and blue focus—not emotion/category colours.

| Element | Parameters |
|---|---|
| Active | Opacity **1**; existing cortex **65% blue tint**, mesh emission `#3a6fd8`. One **600ms**, maximum **10%** brightness swell per entering group, then steady. |
| Route context | Existing **0.9 cortex / 0.75 mesh** opacity and lighter tint, only for the displayed segment's other stations. |
| Rest | Cortex brightness **×0.42**, alpha **0.1** for internal focus, otherwise **1**. Other meshes **0.06 × base opacity**. Stage crossfade **300ms**. |
| Tubes | ≤2 referenced segments; preserve system colours. Radius **1.4 → 0.8mm**, opacity **0.55**; one **1,600ms** directional crest at **0.85**, then still. No scenario beads or oversized terminal arrows. |

Groups enter together at **0ms**, then at **800/1,600ms** if sequential. Clock starts after framing. Retained structures do not pulse again. Bright means **discussed now**, not firing rate; dark does not mean inactive. Label playback **“Illustration, not recorded activity.”**

Reduced motion: immediate framing and final emphasis, no pulse/flow; explicit Play can advance text. Keep actionable small text at least `#b8b8be`, unlike the faint current canvas hint.

## 5. Build complete slices

1. **One story:** Reach for a cup, six sourced stages, manual steps/cues, landing, panes, deep links, drill/return, keyboard and reduced motion. Include cortex, internal focus and one route segment. Wait for referenced geometry before enabling Start. Test stage 3 → structure → pathway → Back, checking camera/focus restoration.
2. **Playback and breadth:** Play/pause, one reviewed story per group, parallel groups and two-route scenes. Test hidden-tab pause and no automatic restart. Share the clock with planned pathway playback. `drawPath()` clears its group: assemble stage routes once, not repeated `followPath()` calls.
3. **Remaining seeds:** publish after scientific review. Defer PLAN's compare, slice and extra research panels.

In slice 1, replace—not retain—the stacked pathway list, home Start/Keys and long canvas hint. Put interior/inflate/parcellation/isolate under **View**, shortcuts under **Help**, and leave Reframe visible. Merge scenario links into Explore next rather than adding another knowledge section.

## Implementation reference: content contract

Proposed `models/scenarios.json`: an array of objects matching this JSON Schema. The reader applies defaults; milliseconds pace the explanation, not biology.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object", "additionalProperties": false,
  "required": ["id", "title", "group", "premise", "uncertainty", "refs", "stages"],
  "properties": {
    "id": {"$ref": "#/$defs/id"},
    "title": {"type": "string", "minLength": 1},
    "group": {"enum": ["sensing", "moving", "feeling", "thinking", "states"]},
    "premise": {"type": "string", "minLength": 1},
    "uncertainty": {"type": "string", "minLength": 1},
    "view": {"$ref": "#/$defs/view", "default": "left"},
    "refs": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/ref"}},
    "stages": {"type": "array", "minItems": 5, "maxItems": 8, "items": {"$ref": "#/$defs/stage"}}
  },
  "$defs": {
    "id": {"type": "string", "pattern": "^[a-z0-9]+(?:-[a-z0-9]+)*$"},
    "view": {"enum": ["left", "right", "front", "back", "below"]},
    "ref": {
      "type": "object", "additionalProperties": false,
      "required": ["title", "authors", "year", "pmid"],
      "properties": {
        "title": {"type": "string"}, "authors": {"type": "string"},
        "year": {"type": "integer"}, "pmid": {"type": "string", "pattern": "^[0-9]+$"}
      }
    },
    "structure": {
      "type": "object", "additionalProperties": false,
      "required": ["name", "atlas", "side", "role"],
      "properties": {
        "name": {"type": "string"}, "role": {"type": "string"},
        "atlas": {"enum": ["mesh", "dk", "destrieux", "hcp", "hcpsec", "ba", "yeo7", "yeo17"]},
        "side": {"enum": ["left", "right", "both", "median"]}
      }
    },
    "pathway": {
      "type": "object", "additionalProperties": false,
      "required": ["name", "side", "segment", "role"],
      "properties": {
        "name": {"type": "string"}, "role": {"type": "string"},
        "side": {"enum": ["left", "right"]},
        "segment": {"type": "array", "minItems": 2, "maxItems": 2, "items": {"type": "integer", "minimum": 0}}
      }
    },
    "beat": {
      "type": "object", "additionalProperties": false,
      "required": ["atMs", "structures", "pathways"],
      "properties": {
        "atMs": {"enum": [0, 800, 1600]},
        "structures": {"type": "array", "maxItems": 5, "items": {"$ref": "#/$defs/structure"}},
        "pathways": {"type": "array", "maxItems": 2, "items": {"$ref": "#/$defs/pathway"}}
      }
    },
    "stage": {
      "type": "object", "additionalProperties": false,
      "required": ["id", "title", "text", "beats", "sourcePmids"],
      "properties": {
        "id": {"$ref": "#/$defs/id"}, "title": {"type": "string"}, "text": {"type": "string"},
        "holdMs": {"type": "integer", "minimum": 6000, "maximum": 15000, "default": 8000},
        "view": {"$ref": "#/$defs/view"},
        "beats": {"type": "array", "minItems": 1, "maxItems": 3, "items": {"$ref": "#/$defs/beat"}},
        "uncertainty": {"type": "string"}, "notShown": {"type": "string"},
        "sourcePmids": {"type": "array", "minItems": 1, "uniqueItems": true, "items": {"type": "string", "pattern": "^[0-9]+$"}}
      }
    }
  }
}
```

**Validate:** unique IDs; increasing beats starting at zero; ≤5 structures/2 tubes across a stage; cumulative references; `holdMs` includes cues. Omitted stage view means keep. Structure **name + atlas** resolves a selectable tree node (`mesh` means no scheme); validate side, never silently substitute/mirror. Precentral gyrus exists in DK and Destrieux: today's name-only `byName` is insufficient. Avoid overlapping atlas parcels.

Pathway names match `models/pathways.json`. `segment` is inclusive, zero-based `[first,last]`, first < last. Resolve sides on the **whole** route before slicing, including `cross` and forced `name|side` stations. Empty `cross` does not prove no crossing (Visual pathway). Carry relevant `missing` warnings into `notShown`; unmodelled steps may have empty activation sets. Coactivity alone warrants no tube: the Default mode network is not a directed cable.

Reuse `{title, authors, year, pmid}` citations; stage PMIDs must exist in scenario refs and support their claims. State visibly that stages overlap/recur. Record scientific uncertainty separately from missing geometry. Consciousness accounts need caveats; dopamine is not pleasure. Seeds below are prompts, **not verified neural sequences**.

## Implementation reference: 25 content-agent seeds

Premise, then ordered **teaching-stage titles**.

### Sensing

- **See a red cup** — Recognise colour and shape. Capture light / Filter input / Find edges / Combine features / Recognise cup.
- **Hear your name** — Pick a voice from noise. Sound arrives / Separate pitches / Locate voice / Recognise name / Turn attention.
- **Smell coffee** — Connect odour with experience. Odour binds / Pattern emerges / Identify aroma / Recall kitchen / Approach source.
- **Taste an orange** — Taste and smell form flavour. Taste buds respond / Relay input / Register taste / Combine aroma / Judge flavour.
- **Feel a warm mug** — Distinguish pressure, texture and warmth. Skin responds / Signals ascend / Locate contact / Read texture / Sense warmth.
- **Find your hand, eyes shut** — Sense a limb without vision. Receptors stretch / Signals ascend / Map position / Compare intention / Correct pose.
- **Turn your head** — Keep vision steady while moving. Head accelerates / Inner ear signals / Brainstem relays / Eyes compensate / Update balance.

### Moving

- **Reach for a cup** — Turn sight into controlled grasp. See cup / Locate handle / Prepare reach / Send command / Feel contact / Correct grip.
- **Walk across a room** — Move while staying upright. Set destination / Shift weight / Start stepping / Sense ground / Adjust gait.
- **Run for a bus** — Speed up without losing balance. Choose to run / Lean forward / Drive legs / Match breathing / Correct stride.
- **Catch a ball** — Update movement as the target moves. Track ball / Predict arrival / Ready hands / Adjust reach / Absorb impact.
- **Say hello** — Turn intention into speech. Choose greeting / Arrange sounds / Ready speech / Move mouth / Hear yourself.

### Feeling

- **Touch a hot pan** — Withdraw and experience pain. Detect heat / Withdraw hand / Relay warning / Feel pain / Protect skin.
- **Hear a sudden crash** — React, then assess danger. Detect onset / Orient quickly / Prepare body / Check context / Settle down.
- **Enjoy a favourite song** — Separate anticipation from pleasure. Recognise tune / Expect phrase / Hear resolution / Feel pleasure / Learn preference.
- **Be reassured by a friend** — Familiarity changes emotion. Hear voice / Read expression / Recall trust / Reassess threat / Relax body.

### Thinking

- **Find your keys** — Direct attention toward a goal. Set target / Scan room / Match candidates / Reject distractions / Select keys.
- **Ignore a phone alert** — Maintain a task despite interruption. Hold goal / Detect alert / Weigh relevance / Suppress response / Resume task.
- **Plan tomorrow's journey** — Compare routes before acting. Set destination / Recall routes / Imagine options / Weigh costs / Choose plan.
- **Recall a holiday** — Reconstruct an event from a cue. Notice cue / Find associations / Recover setting / Rebuild details / Check memory.
- **Read a sentence** — Turn print into meaning. See letters / Recognise words / Connect sounds / Combine meanings / Update understanding.

### States of mind

- **Wake up** — Regain sustained awareness of surroundings. Arousal rises / Inputs gain influence / Orient body / Recognise surroundings / Hold attention.
- **Fall asleep** — Shift from engagement into early sleep. Sleep pressure builds / Alertness fades / Attention loosens / Sleep begins / Sleep stabilises.
- **Dream** — Explore one account of REM dreaming. REM begins / Imagery unfolds / Emotion colours / Scenes shift / Recall fragments.
- **Notice hunger** — Turn bodily need into a goal. Body signals / Needs register / Food gains value / Weigh choices / Seek meal.

### Evidence

Captures: **1440 × 1000**, after cortex loading; pathway reached by three Right-arrow presses. No page-script errors. Code: `index.html:7–89` layout; `175–201` tubes; `256–314` emphasis; `338–374` picking/camera; `391–552` panes/navigation/keys; `583–587` flight. Also read `README.md`, `PLAN.md`, `models/pathways.json:173–216` (Visual pathway) and `models/content/index.json` entries Precentral gyrus / Putamen. PLAN's branching, playback and missing structures are not assumed shipped.
