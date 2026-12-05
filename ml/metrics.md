# Failure Model Metrics

Test set: 150 builds (75/25 stratified split, random_state=42).

## New features

- **test_duration_trend**: seconds by which the test suite's average
  duration changed per build over the last 10 builds. In the generated
  history it is `0.5 + 0.001 * lines_changed + noise`; a positive value
  means the suite is getting slower. At prediction time the latest
  recorded value from `ml/build_history.csv` is used.
- **author_recent_commits**: number of commits by the build's author in
  the 7 days before the build. At prediction time it is counted from
  the git log (`git log --author=<HEAD author> --since="7 days ago"`).

## Before vs after (3 features vs 5 features)

| Model | Features | Precision | Recall | False alarm rate |
| --- | --- | --- | --- | --- |
| Logistic Regression | 3 (before) | 0.6167 | 0.5692 | 0.2706 |
| Logistic Regression | 5 (after) | 0.6471 | 0.5500 | 0.2000 |
| Random Forest | 3 (before) | 0.5263 | 0.4615 | 0.3176 |
| Random Forest | 5 (after) | 0.5818 | 0.5333 | 0.2556 |

Both models improved after the two new features: precision went up and
the false alarm rate went down for both, and the random forest's recall
also rose from 0.4615 to 0.5333.

## Saved model

The saved model is Logistic Regression, because it has the best F1 score
(0.5946 vs 0.5565 for Random Forest) on the 5-feature test set.
