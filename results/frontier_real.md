# Best-possible memory on the real conversation (2026-10-11)

How many of the 20 fresh questions could ANY memory answer, given a size limit, if it knew in
advance which questions would be asked? This is an upper bound with hindsight: no real system
can reach it, but it shows where the headroom is.

Computed exactly (all subsets checked) from the answer key: 14 memory questions, each tied to
its source message, plus 6 "I don't know" questions that cost nothing. "Gists" uses the
hand-labelled one-line version of a memory where that alone answers the question (13 of 14).

| characters | best possible, whole messages only | best possible, gists allowed | measured |
|---|---|---|---|
| 400 | 11/20 | 13/20 | |
| 800 | 14/20 | 18/20 | |
| 1,200 | 17/20 | 20/20 | |
| ~1,650 | 20/20 | 20/20 | engine + AI 6, chatbot 6, RAG + AI 6, notes memory 10 |
| 4,545 (everything) | 20/20 | 20/20 | chatbot 17, engine + AI 16, RAG + AI 16, notes memory 8 |

The 12 messages needed take 1,676 characters whole, or 1,079 as gists.

**Findings.**

- At the tested limit (~1,650 characters), a perfect selector storing **whole messages** could
  have answered all 20. The engine answered 6 and the best real system 10. So the gap is
  mostly about **keeping the wrong things**, not about the detail level of what is kept.
- Storing gists adds headroom only at tighter limits (e.g. 14 → 18 at 800 characters).
- **This corrects the run-7 conclusion,** which blamed full-size storage. The engine spent its
  space on three belief lines and the four newest messages, none of which were asked about.
- Every system is far below the bound. The open problem is **predicting what will be needed**.

Related work found on the same day (summaries only, not read in full): rate–distortion views of
agent memory (arXiv 2607.08032; DeMem 2605.10870), fidelity levels chosen by value per byte
(CrystalMem 2608.00303), MemRefine, surprise-gated memorisation (Titans 2501.00663), and human
memory as optimal lossy compression (Nagy, Török & Orbán 2020). Multi-resolution storage is
therefore existing work, to be used and cited, not claimed.
