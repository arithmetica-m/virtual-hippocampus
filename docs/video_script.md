# Video script: about 2 minutes, recorded over the demo

Screen-record the demo page (<https://claude.ai/artifact/A8poGWXPwzqWeo5HiMjcXx>) and the trade-off map. Speak plainly; each part lists what to show and roughly what to say. Words are a guide, not a script to read word for word.

| Time | Show | Say |
|---|---|---|
| 0:00-0:15 | Demo header | "When a drug or early Alzheimer's harms memory, is the damage done while a memory is stored, or while it's recalled? In a person you can't tell: the drug or the disease is there the whole time. So I built a brain circuit where I can." |
| 0:15-0:35 | Scroll to the two circuit panels, healthy on the left | "This is a spiking model of the hippocampus: input cells, the dentate gyrus, and CA3, about 1,600 neurons, learning from spike timing. These are real recordings from one of the tested circuits. Here it stores a memory, then recalls it from half the clue. The rings are the cells that make up the memory; good recall fills them." |
| 0:35-0:55 | Pick "Weak CA3 brakes in both", memory E | "Early Alzheimer's weakens the brakes, the inhibitory cells. Same circuit, same memories, same random input: only the brakes differ. CA3 floods with activity and recalls the wrong memory, E-prime, the one that's similar to E. People with early Alzheimer's mix up similar memories too." |
| 0:55-1:15 | Click "Weak CA3 brakes while storing", then "while recalling" | "Because it's a simulation, I can weaken the brakes only while storing, or only while recalling. Across 12 new circuits, nearly all the damage happened during storing. Weakening them only at recall did almost nothing. You can't run that experiment in a person." |
| 1:15-1:30 | Trade-off map | "I also plotted every drug and disease change: memory against activity. In half the cases memory got worse while activity looked normal. So a treatment that only calms the brain wouldn't prove it rescues memory." |
| 1:30-1:50 | "Where the model breaks" section | "I wrote the rules for every test before running it, and I kept every failure: a scoring bug I found and fixed, a timing problem, a test that couldn't fail, and a drug, levetiracetam, that this model simply can't represent: it made the circuit more active instead of calming it. Knowing where a model stops being right is part of building it." |
| 1:50-2:00 | "How it was tested" and the commands | "Everything's reproducible: the code, the rules, the raw data for every simulation. It's a model, not a person, and not medical advice. But it lets you ask questions that can't be asked any other way." |

**Before recording:** let the page finish loading, use a laptop-width window, and pause the replay (Pause button) when talking over a still frame. Strength levels are model settings: don't call them doses.
