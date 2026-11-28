# Model Card

For additional information see the Model Card paper: https://arxiv.org/pdf/1810.03993.pdf

## Model Details

- **Task:** binary classification. The model predicts whether a person's
  annual income is `>50K` or `<=50K` (the `salary` column).
- **Algorithm:** scikit-learn 1.7.2 `RandomForestClassifier` with
  `n_estimators=100`, `max_depth=15`, `min_samples_leaf=2`, `random_state=42`,
  `n_jobs=-1` and default settings for all other parameters.
- **Input features:** 6 continuous features (`age`, `fnlgt`, `education-num`,
  `capital-gain`, `capital-loss`, `hours-per-week`). The model also uses 8
  categorical features (`workclass`, `education`, `marital-status`,
  `occupation`, `relationship`, `race`, `sex`, `native-country`), one-hot
  encoded. Together they make 108 model inputs.
- **Preprocessing:** `starter/ml/data.py` strips leading and trailing
  whitespace from column names and string values. Hyphenated feature names
  and category values, including `?` for missing values, are kept unchanged.
  A `OneHotEncoder(handle_unknown="ignore")` encodes the categorical features
  and a `LabelBinarizer` encodes the label. Both are fitted on the training
  split only. Continuous features are not scaled.
- **Artifacts:** stored in `model/` and loaded with
  `starter.ml.model.load_artifacts`:
  - `model.pkl`: the fitted classifier
  - `encoder.pkl`: the fitted `OneHotEncoder`
  - `lb.pkl`: the fitted `LabelBinarizer`, with classes `<=50K` → 0 and
    `>50K` → 1
- **Training command:** `python -m starter.train_model`, run on Python 3.13.
- **Developed for:** Udacity CD16209, "Building and Serving an ML Model with
  FastAPI".

## Intended Use

This model is an educational artifact. It shows how to train, evaluate,
slice-test and serve a model through a local FastAPI service. It suits
demonstrations, coursework and experiments with ML deployment workflows on
aggregate Census-style data.

It is **not** intended for decisions about real individuals, such as credit,
hiring, insurance, housing or benefits eligibility. It is also not intended
for any use where the demographic disparities described below could cause
harm.

## Training Data

The data is the bundled `data/census.csv`. It has 32,561 rows, 14 features and
the `salary` label, matching the publicly available UCI Census Income (Adult)
extract of the 1994 US Census. The label is imbalanced: 24,720 rows (75.9%)
are `<=50K` and 7,841 rows (24.1%) are `>50K`. Missing values appear as the
category `?`, in `workclass` (1,836 rows), `occupation` (1,843) and
`native-country` (583). These are kept as their own category.

The data is split with `train_test_split(test_size=0.20, random_state=42)`,
stratified on `salary`. The training split has **26,048 rows** with the same
24.1% positive rate.

## Evaluation Data

The held-out split has **6,513 rows**: 4,945 `<=50K` and 1,568 `>50K`. It is
never used to fit the model or the preprocessing objects. It is transformed
only with the encoder and label binarizer fitted on the training split.

`python -m starter.slice_evaluation` loads the saved artifacts, rebuilds the
same split and recomputes the metrics without retraining.

## Metrics

All metrics are computed with `starter.ml.model.compute_model_metrics`, where
`>50K` is the positive class. It reports precision, recall and F1, with
`zero_division=1`.

**Overall held-out performance:**

| Metric    | Value  |
|-----------|--------|
| Precision | 0.8009 |
| Recall    | 0.5874 |
| F1        | 0.6777 |

The model is fairly precise when it predicts `>50K`. However, it misses
about 41% of the people who actually earn `>50K`.

**Slice performance.** `slice_output.txt` lists metrics for every value of
`education`, `race` and `sex` in the held-out split. Selected results
(`n` = rows, `pos` = actual `>50K` rows):

| Slice | n | pos | Precision | Recall | F1 |
|---|---|---|---|---|---|
| sex = Female | 2158 | 245 | 0.8803 | 0.5102 | 0.6460 |
| sex = Male | 4355 | 1323 | 0.7897 | 0.6017 | 0.6830 |
| race = White | 5533 | 1410 | 0.8069 | 0.5929 | 0.6836 |
| race = Black | 662 | 93 | 0.8000 | 0.4731 | 0.5946 |
| race = Asian-Pac-Islander | 200 | 52 | 0.6667 | 0.6538 | 0.6602 |
| race = Amer-Indian-Eskimo | 73 | 9 | 0.7500 | 0.3333 | 0.4615 |
| education = Bachelors | 1096 | 437 | 0.7470 | 0.8650 | 0.8017 |
| education = Masters | 318 | 182 | 0.8426 | 0.9121 | 0.8760 |
| education = HS-grad | 2120 | 339 | 0.9506 | 0.2271 | 0.3667 |
| education = Some-college | 1475 | 280 | 0.7464 | 0.3679 | 0.4928 |

Recall is much higher for degree-holders (Bachelors and above, 0.86–0.95)
than for HS-grad (0.23) and Some-college (0.37). For several small education
slices (`5th-6th`, `7th-8th`, `Preschool`, and `race = Other`), the reported
precision or recall of 1.0 comes from `zero_division=1`, or from only a
handful of rows. These values are not evidence of good performance.

## Ethical Considerations

- The data includes sensitive attributes (`race`, `sex`, `native-country`,
  `marital-status`, `relationship`), and the model uses them directly as
  inputs. Its predictions may encode historical income disparities in the
  1994 data.
- Performance differs between groups. Recall is lower for women than for men
  (0.51 vs 0.60), and lower for Black (0.47) and Amer-Indian-Eskimo (0.33)
  individuals than for White individuals (0.59). Missing true `>50K` cases
  is therefore more likely for those groups.
- `fnlgt` is a Census sampling weight rather than a personal attribute. It is
  used as an ordinary input feature here.
- No fairness mitigation, such as reweighting or threshold adjustment, was
  applied.

## Caveats and Recommendations

- The data is about 30 years old, and income thresholds are not adjusted for
  inflation. Do not expect the results to transfer to current populations.
- All results come from a single stratified 80/20 split with one random seed.
  No cross-validation or confidence intervals were computed. Treat small
  slices (tens of rows or fewer) as unreliable.
- The dataset has 24 exact duplicate rows, some of which may fall in both
  splits.
- No hyperparameter search or decision-threshold tuning was done. If missing
  `>50K` cases is costly, consider lowering the threshold, using class
  weights, or trying gradient-boosted models.
- Unseen categorical values at inference time are encoded as all-zeros
  because of `handle_unknown="ignore"`. They do not raise an error.
- Artifacts are pickled with joblib. Load them only from trusted sources,
  using the same scikit-learn version (1.7.2).
