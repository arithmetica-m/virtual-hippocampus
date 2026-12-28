# Video script: about 2 minutes, recorded over the demo

Screen-record the demo page (<https://claude.ai/artifact/A8poGWXPwzqWeo5HiMjcXx>). One question runs
through the whole thing: **how do you know when a computational experiment deserves to be believed?**
The circuit and its findings are the substance; the checking is how I learned to judge them. Speak
plainly; the words are a guide, not a script to read out.

| Time | Show | Say |
|---|---|---|
| 0:00-0:12 | Demo header | "When a drug or early Alzheimer's harms memory, is the damage done while a memory is stored, or while it's recalled? In a person you can't tell - the drug is there the whole time. So I built a hippocampus where I can." |
| 0:12-0:30 | The two circuit panels, healthy on the left | "A spiking model: input cells, dentate gyrus, CA3, about 1,600 neurons learning from spike timing. These are real recordings. It stores a memory, then recalls it from half the clue; the rings are the cells the memory is made of." |
| 0:30-0:50 | Pick "Weak CA3 brakes in both", memory E | "Weaken the inhibitory cells, as happens early in Alzheimer's. Same wiring, same memories, same random input - only the brakes differ. CA3 floods and recalls E-prime, the memory that's similar to E. Then, because it's a simulation, I weakened them only while storing, or only while recalling. Nearly all the damage is in storing. You can't run that experiment in a person." |
| 0:50-1:10 | Interference cards | "Second question: when a new memory pushes an old one out, what makes it do that? I pre-registered a test of two explanations and wrote down both predictions, so neither answer could be rewritten afterwards. The result was null - the two came out the same size within noise. It couldn't tell them apart." |
| 1:10-1:25 | The three-arm numbers | "What rescued the run was a control arm I'd put in as a floor. New memories that resemble nothing already stored never take an old memory's place - flat zero. Ones built to resemble an existing memory do. So it's overlap that drives it, not simply storing more. A real finding out of an experiment that failed, and I can only claim it because the floor was there before I saw the result." |
| 1:25-1:45 | The "can you trust the experiment" band | "Enough of my results had turned out not to mean what I thought that I built this: a checker that asks whether an experiment could have answered its question at all - did the control store anything, did the manipulation do anything. It caught a mistake of mine within hours of being built. Then it failed an experiment that was correctly designed: it demanded the same inputs in every condition, and those conditions are *supposed* to differ. The validator's assumptions were wrong, not the experiment. I had to fix the checker." |
| 1:45-2:00 | "What it is for" and the commands | "Passing those checks isn't the same as a conclusion being true - one of my runs passes every check and still concludes nothing. Three findings here were withdrawn and two restated, and they're all still in the record with their reasons. It's a model, not a person, and not medical advice. But it lets me ask questions that can't be asked any other way - and say which answers deserve to be believed." |

**Notes.** Don't tell it as a run of discoveries; two of the five beats are failures, and that is the
point. Keep the neuroscience in front - the circuit and what it showed are the science, the checker
is how the claims get judged. The most memorable moment is the checker rejecting a correct
experiment, so give it a beat. Mention the trade-off map or the replay receiver only if a part runs
short; both are in [results/robustness.md](../results/robustness.md).

**Before recording:** let the page finish loading, use a laptop-width window, pause the replay when
talking over a still frame, and say "strength levels" or "model settings", never doses.
