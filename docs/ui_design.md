# The memory panel app: interface design (2026-10-15)

Two views of one app, sharing one person-fitted memory model (ame/person/).

## 1. The memory panel: for the person with dementia (tablet, sits with them)

**Design rules**, from dementia and older-adult design guidance (mostly expert guidance and
small studies, not large trials):

- **Large text** (at least 28 px for the main text) and **large buttons**, about 2 cm, spaced
  apart to avoid mis-taps. (Expert study of touch targets; Alzheimer's Society digital design
  guidance; scoping review of mHealth for dementia, Int. J. Med. Inform. 2021.)
- **One thing per screen, in a straight line.** No menus, no scrolling, no hidden navigation,
  and the same layout every time. (Alzheimer's Society guidance; age-friendly app review 2025.)
- **Always the same way back to the start.**
- **Familiar, personal pictures and voices**, never stock images. (Expert panels in the touch-screen
  guidelines study.)
- **Simple, warm wording, and the person is never tested or told they are wrong.** It tells
  first ("This is your wedding day, 1975"), then asks gently ("Does this feel familiar?"), and
  both answers are fine. (Errorless learning: Clare et al. 2002.)
- **Orientation always visible**: today's date, part of the day, where they are, who is visiting.
  (Orientation aids in dementia care.)
- **Calm**: high contrast, soft colours, no animation, no time pressure, no sounds unless tapped.

**Screens** (a straight line, ending at a calm finish):

```
 [ today: Thursday 15 October · morning · you are at Sunrise House · Anna visits Sunday ]
   memory 1  ->  "does this feel familiar?"  ->  memory 2  ->  ...  ->  "that's all for today"
```

The answer ("Yes" / "Not today") is the signal the estimator learns from.

## 2. The family view: for relatives and carers

- **Add memories:** a photo, a few words, who is in it, when (a year for life memories, a date
  for recent events), how important and how emotional (1–5), and an optional recorded voice
  telling it.
- **Add visits**, which appear on the panel's orientation bar.
- **"How memory is doing"**, in plain language, labelled clearly *"a model's estimate from
  the panel; not a medical assessment"*:
  - which memories are still strong, starting to fade, or hard to reach now;
  - recent events vs older memories;
  - the estimate over time, with its uncertainty band, and a note when it is still too
    uncertain to read;
  - this week's recognitions.
- **Today's plan:** which three memories the panel will show, and why.

## What the model does behind the screens

- Each answer updates the estimator (Bayes' rule).
- Each day the planner picks three memories: likely to be recognised, favouring important
  ones that are fading, plus one strong one for comfort.
- Memories added later are fitted into the model when they are added.
