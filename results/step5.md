# Step 5: learning about the person over time

Budget 60. The fixed engine uses v4's settings (tuned in step 4 for a standard person). The learning engine starts from the same settings and keeps learning while it runs, from which memories get asked about -- never from answers. 100 test lives per kind of person.

## standard

| system | overall | misled_rate | past_acc | important_recall | trivial_recall |
|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.824 ± 0.008 | 0.015 ± 0.003 | 0.950 ± 0.009 | 0.544 ± 0.019 | 0.559 ± 0.020 |
| engine, fixed | 0.949 ± 0.003 | 0.002 ± 0.002 | 0.927 ± 0.017 | 0.995 ± 0.003 | 0.531 ± 0.019 |
| engine, learning (cautious) | 0.949 ± 0.004 | 0.003 ± 0.002 | 0.928 ± 0.018 | 0.996 ± 0.003 | 0.527 ± 0.021 |
| engine, learning (unified + adaptive) | 0.953 ± 0.003 | 0.003 ± 0.002 | 0.985 ± 0.007 | 0.992 ± 0.004 | 0.524 ± 0.020 |

Cautious learning minus fixed (paired): overall -0.000 (p=0.83) · misled_rate +0.001 (p=0.09) · past_acc +0.001 (p=0.84) · important_recall +0.001 (p=0.28) · trivial_recall -0.004 (p=0.26)

Unified + adaptive learning minus fixed (paired): overall +0.004 (p=8.7e-07) · misled_rate +0.001 (p=0.09) · past_acc +0.058 (p=1.3e-10) · important_recall -0.003 (p=0.00053) · trivial_recall -0.007 (p=0.035)

## noisy talker (says things they don't mean 4x as often)

| system | overall | misled_rate | past_acc | important_recall | trivial_recall |
|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.758 ± 0.009 | 0.065 ± 0.006 | 0.909 ± 0.011 | 0.448 ± 0.019 | 0.453 ± 0.019 |
| engine, fixed | 0.939 ± 0.004 | 0.014 ± 0.004 | 0.883 ± 0.021 | 0.993 ± 0.003 | 0.527 ± 0.017 |
| engine, learning (cautious) | 0.942 ± 0.004 | 0.007 ± 0.003 | 0.896 ± 0.022 | 0.996 ± 0.002 | 0.531 ± 0.018 |
| engine, learning (unified + adaptive) | 0.944 ± 0.004 | 0.007 ± 0.003 | 0.937 ± 0.019 | 0.990 ± 0.004 | 0.525 ± 0.018 |

Cautious learning minus fixed (paired): overall +0.003 (p=0.0012) · misled_rate -0.007 (p=2.8e-07) · past_acc +0.013 (p=0.004) · important_recall +0.003 (p=0.0033) · trivial_recall +0.005 (p=0.12)

Unified + adaptive learning minus fixed (paired): overall +0.005 (p=3.3e-05) · misled_rate -0.007 (p=2.2e-07) · past_acc +0.054 (p=1.4e-10) · important_recall -0.003 (p=0.053) · trivial_recall -0.002 (p=0.58)

## dramatic (trivia sounds emotional; what matters is flagged 'remember this')

| system | overall | misled_rate | past_acc | important_recall | trivial_recall |
|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.824 ± 0.008 | 0.015 ± 0.003 | 0.950 ± 0.009 | 0.544 ± 0.019 | 0.559 ± 0.020 |
| engine, fixed | 0.839 ± 0.007 | 0.003 ± 0.002 | 0.469 ± 0.027 | 0.691 ± 0.021 | 0.624 ± 0.020 |
| engine, learning (cautious) | 0.845 ± 0.007 | 0.004 ± 0.002 | 0.462 ± 0.028 | 0.723 ± 0.022 | 0.618 ± 0.020 |
| engine, learning (unified + adaptive) | 0.863 ± 0.007 | 0.003 ± 0.002 | 0.591 ± 0.035 | 0.751 ± 0.020 | 0.606 ± 0.020 |

Cautious learning minus fixed (paired): overall +0.007 (p=2e-09) · misled_rate +0.002 (p=0.013) · past_acc -0.008 (p=0.025) · important_recall +0.032 (p=1.8e-13) · trivial_recall -0.006 (p=0.049)

Unified + adaptive learning minus fixed (paired): overall +0.025 (p=9.7e-21) · misled_rate +0.001 (p=0.19) · past_acc +0.121 (p=2.6e-14) · important_recall +0.060 (p=7.4e-18) · trivial_recall -0.018 (p=0.00084)

## calm (emotion barely shows in their words)

| system | overall | misled_rate | past_acc | important_recall | trivial_recall |
|---|---|---|---|---|---|
| act_r(d=0.7,tau=-4) | 0.824 ± 0.008 | 0.015 ± 0.003 | 0.950 ± 0.009 | 0.544 ± 0.019 | 0.559 ± 0.020 |
| engine, fixed | 0.909 ± 0.005 | 0.002 ± 0.002 | 0.733 ± 0.029 | 0.887 ± 0.014 | 0.574 ± 0.020 |
| engine, learning (cautious) | 0.910 ± 0.005 | 0.003 ± 0.002 | 0.744 ± 0.029 | 0.890 ± 0.014 | 0.571 ± 0.020 |
| engine, learning (unified + adaptive) | 0.923 ± 0.005 | 0.003 ± 0.002 | 0.955 ± 0.020 | 0.874 ± 0.014 | 0.554 ± 0.019 |

Cautious learning minus fixed (paired): overall +0.001 (p=0.11) · misled_rate +0.001 (p=0.06) · past_acc +0.012 (p=0.027) · important_recall +0.002 (p=0.22) · trivial_recall -0.003 (p=0.34)

Unified + adaptive learning minus fixed (paired): overall +0.014 (p=3.1e-17) · misled_rate +0.001 (p=0.14) · past_acc +0.222 (p=5.9e-33) · important_recall -0.013 (p=1.2e-05) · trivial_recall -0.020 (p=6.8e-08)

## Which learning loop contributes what (50 lives per person)

| person | fixed | + refresh on retrieval | + learned cue weights | + learned noise rate | all three (cautious) | unified + adaptive |
|---|---|---|---|---|---|---|
| standard | 0.948 | 0.951 | 0.949 | 0.949 | 0.949 | 0.953 |
| noisy talker | 0.936 | 0.939 | 0.937 | 0.939 | 0.940 | 0.942 |
| dramatic | 0.842 | 0.844 | 0.848 | 0.841 | 0.848 | 0.862 |
| calm | 0.909 | 0.913 | 0.910 | 0.910 | 0.911 | 0.924 |

## Learning curve: accuracy per quarter of the year (50 lives)

If the engine learns about the person, its advantage over the fixed rule should grow later in the year.

| person | system | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|---|
| standard | fixed | 0.997 | 0.970 | 0.938 | 0.910 |
| standard | learning (unified + adaptive) | 0.998 | 0.971 | 0.940 | 0.924 |
| standard | **difference** | +0.000 | +0.001 | +0.002 | +0.013 |
| noisy talker | fixed | 0.992 | 0.958 | 0.926 | 0.889 |
| noisy talker | learning (unified + adaptive) | 0.993 | 0.956 | 0.930 | 0.908 |
| noisy talker | **difference** | +0.001 | -0.002 | +0.005 | +0.019 |
| dramatic | fixed | 0.997 | 0.874 | 0.797 | 0.769 |
| dramatic | learning (unified + adaptive) | 0.998 | 0.889 | 0.815 | 0.807 |
| dramatic | **difference** | +0.001 | +0.015 | +0.018 | +0.039 |
| calm | fixed | 0.997 | 0.960 | 0.888 | 0.833 |
| calm | learning (unified + adaptive) | 0.998 | 0.962 | 0.906 | 0.864 |
| calm | **difference** | +0.000 | +0.002 | +0.018 | +0.031 |
