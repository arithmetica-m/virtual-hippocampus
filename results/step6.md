# Step 6: from structured facts to language

Readers trained on 30 training lives; all numbers from 50 test lives that speak with a **different phrasebook** (wordings and synonyms never seen in training).

## A. How well the readers understand new phrasings

| skill | spelling only | + meaning (pretrained) |
|---|---|---|
| kind_acc | 0.972 | 0.992 |
| topic_acc | 0.749 | 0.939 |
| topic+value_acc | 0.748 | 0.937 |
| retraction_precision | 1.000 | 0.998 |
| retraction_recall | 0.336 | 0.915 |
| remember_precision | 0.000 | 0.738 |
| remember_recall | 0.000 | 0.857 |
| emotion_correlation | 0.577 | 0.612 |

## B. Memory systems, budget unlimited

| reading | system | overall | current_acc | stale_rate | misled_rate | past_acc | important_recall | context_recall | volatility_acc | mean_size |
|---|---|---|---|---|---|---|---|---|---|---|
| perfect | log | 0.962 | 0.939 | 0.017 | 0.056 | 0.942 | 1.000 | 0.879 | 0.454 | 314.7 |
| perfect | act_r(d=0.7,tau=-4) | 0.970 | 0.964 | 0.098 | 0.011 | 0.943 | 0.984 | 0.863 | 0.488 | 111.7 |
| perfect | rag(k=5) | 0.812 | 0.696 | 0.410 | 0.121 | 0.724 | 1.000 | 0.879 | 0.450 | 314.7 |
| perfect | v4 (engine) | 0.993 | 0.989 | 0.043 | 0.001 | 0.991 | 1.000 | 0.924 | 0.963 | 104.6 |
| reader | log | 0.810 | 0.776 | 0.091 | 0.183 | 0.712 | 0.817 | 0.733 | 0.324 | 314.7 |
| reader | act_r(d=0.7,tau=-4) | 0.820 | 0.803 | 0.198 | 0.131 | 0.701 | 0.806 | 0.721 | 0.369 | 108.6 |
| reader | rag(k=5) | 0.734 | 0.649 | 0.334 | 0.128 | 0.630 | 0.817 | 0.733 | 0.482 | 314.7 |
| reader | v4 (engine) | 0.837 | 0.819 | 0.130 | 0.132 | 0.760 | 0.817 | 0.760 | 0.667 | 106.8 |
| meaning | log | 0.905 | 0.889 | 0.057 | 0.093 | 0.879 | 0.904 | 0.796 | 0.397 | 314.7 |
| meaning | act_r(d=0.7,tau=-4) | 0.921 | 0.926 | 0.144 | 0.033 | 0.881 | 0.890 | 0.781 | 0.434 | 111.2 |
| meaning | rag(k=5) | 0.778 | 0.683 | 0.351 | 0.102 | 0.689 | 0.904 | 0.796 | 0.506 | 314.7 |
| meaning | v4 (engine) | 0.944 | 0.952 | 0.088 | 0.022 | 0.935 | 0.904 | 0.842 | 0.867 | 104.8 |

Paired test, engine (v4) minus each baseline on overall, meaning reader:

| vs | difference | p |
|---|---|---|
| log | +0.039 | 2.4e-16 |
| act_r(d=0.7,tau=-4) | +0.023 | 4.5e-13 |
| rag(k=5) | +0.166 | 2.2e-24 |

## B. Memory systems, budget 60 items

| reading | system | overall | current_acc | stale_rate | misled_rate | past_acc | important_recall | context_recall | volatility_acc | mean_size |
|---|---|---|---|---|---|---|---|---|---|---|
| perfect | log | 0.625 | 0.882 | 0.017 | 0.049 | 0.183 | 0.273 | 0.279 | 0.518 | 59.2 |
| perfect | act_r(d=0.7,tau=-4) | 0.824 | 0.963 | 0.099 | 0.011 | 0.943 | 0.535 | 0.519 | 0.656 | 57.0 |
| perfect | rag(k=5) | 0.606 | 0.848 | 0.042 | 0.051 | 0.178 | 0.273 | 0.279 | 0.514 | 59.2 |
| perfect | v4 (engine) | 0.948 | 0.986 | 0.054 | 0.000 | 0.914 | 0.995 | 0.649 | 0.970 | 56.5 |
| reader | log | 0.518 | 0.714 | 0.071 | 0.155 | 0.137 | 0.221 | 0.228 | 0.402 | 59.2 |
| reader | act_r(d=0.7,tau=-4) | 0.693 | 0.799 | 0.196 | 0.125 | 0.698 | 0.444 | 0.425 | 0.476 | 57.0 |
| reader | rag(k=5) | 0.523 | 0.723 | 0.042 | 0.077 | 0.141 | 0.221 | 0.228 | 0.430 | 59.2 |
| reader | v4 (engine) | 0.799 | 0.822 | 0.140 | 0.126 | 0.754 | 0.817 | 0.523 | 0.682 | 56.3 |
| meaning | log | 0.594 | 0.838 | 0.037 | 0.081 | 0.170 | 0.250 | 0.249 | 0.495 | 59.2 |
| meaning | act_r(d=0.7,tau=-4) | 0.785 | 0.925 | 0.145 | 0.031 | 0.881 | 0.483 | 0.458 | 0.563 | 57.1 |
| meaning | rag(k=5) | 0.565 | 0.785 | 0.044 | 0.070 | 0.166 | 0.250 | 0.249 | 0.488 | 59.2 |
| meaning | v4 (engine) | 0.902 | 0.950 | 0.098 | 0.021 | 0.898 | 0.904 | 0.633 | 0.876 | 56.4 |

Paired test, engine (v4) minus each baseline on overall, meaning reader:

| vs | difference | p |
|---|---|---|
| log | +0.308 | 1.9e-43 |
| act_r(d=0.7,tau=-4) | +0.117 | 1.9e-28 |
| rag(k=5) | +0.337 | 6.7e-44 |

