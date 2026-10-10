# Parked for later: a multi-day forgetting test that tells two kinds of memory failure apart

Status: agreed with the user on 2026-10-05. To be started after the visual demo is built.

## The question

> Can a brain-based model tell "memory never got established" (consolidation failure)
> apart from "memory stored but locked away" (retrieval failure) from a short at-home
> multi-day test -- and what test design does it best?

## Why it matters now

- **Accelerated long-term forgetting.** Recall is normal at about 30 minutes, then lost faster
  over days and weeks. It is linked to tau and cortical thinning in people with no symptoms,
  measured by 7-day at-home testing (BRANCH; Molinare et al. 2024–2025; Papp et al. 2024,
  *npj Digital Medicine*).
- **Memories may be locked, not lost.** In early-Alzheimer's mice, memories are stored but
  can't be retrieved, and activating the memory cells restores them (Roy et al. 2016,
  *Nature*; Tonegawa lab, MIT).
- **Current analysis uses a single number.** Model-based analysis today mostly fits one
  "speed of forgetting", which cannot tell these two failures apart.

## Plan

1. **Literature check.** Has a mechanistic model plus optimal multi-day test design for
   consolidation vs retrieval already been done? If so, build on it and cite it.
2. **Simulated people.** Generate people with known consolidation (κ), retrieval/access (d)
   and encoding parameters, and simulate their answers to candidate test designs. Designs
   vary in which days are tested and in the hint type (free recall, partial cue,
   recognition).
3. **Identifiability.** Fit the engine to each simulated person's answers and check whether
   it recovers the true cause. Map the designs where it cannot.
4. **Optimal design.** Find the fewest sessions and items that identify the cause reliably.
5. **Build the test** as a web or phone app using that design.
6. **Feasibility pilot** with healthy adult volunteers who consent. No patients and no
   diagnosis claims.

## Expected fingerprints

- **Consolidation failure:** normal on day 0, steep loss over the following days, and cues
  don't rescue it.
- **Retrieval failure:** impaired from the start, and strong cues or recognition rescue it.
- **Normal ageing:** slow, even loss.

## Side option (ML)

Test whether the step-7b tipping point (fast consolidation collapsing under interference)
appears in real neural networks that use sleep-like replay (cf. Tadros et al. 2022,
*Nature Communications*).
