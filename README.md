# Survey QA evaluation task: a rubric-graded test for AI models

This repository is a complete sample of the kind of evaluation task I design for AI training work. It gives a model a realistic professional job, checking a land survey before a client relies on it, together with a set of source documents, a reference answer worked out from those documents, and a 100-point rubric for grading the model's response.

I built it from scratch for this portfolio so it can be shared publicly. **All people, firms and parcels are fictional, the field data are simulated, and nothing here comes from a client or from any AI training project I have worked on.**

## The task

A survey quality assurance officer must decide whether a six-sided boundary traverse can be released to a client for subdivision design, and if so, provide the adjusted corner coordinates and the parcel area. The prompt is in [`task/prompt.md`](task/prompt.md) and the eight source documents are in [`task/documents/`](task/documents/).

Answering correctly takes six documents read together: the current accuracy standard, the two field books, the control record, the calibration record and the site notes. The task is designed so that a solver who reads carelessly reaches a confident, specific and wrong answer:

| Approach | Linear misclosure | Precision | Verdict | Area error |
| --- | ---: | ---: | --- | ---: |
| **Correct method** | **0.017 m** | **1:55,100** | **Release** | **0 m²** |
| Uses the day-1 D–E distance the site notes reject | 0.497 m | 1:1,900 | Re-survey | +66.4 m² |
| Averages the two D–E distances | 0.247 m | 1:3,800 | Re-survey | +33.2 m² |
| Averages D–E and uses the superseded 2019 standard | 0.247 m | 1:3,800 | Release | +33.2 m² |
| Skips the −17 mm prism constant correction | 0.020 m | 1:46,900 | Release | +13.7 m² |
| Treats slope distances as horizontal | 0.040 m | 1:23,300 | Release | +16.9 m² |

Two features make the traps fair rather than tricks. Every trap is resolved by a sentence in the documents, such as the site notes saying the day-1 D–E distance "must not be used" and the 2025 standard forbidding averaging. And the superseded 2019 standard, which permits averaging, is clearly marked as superseded. A careful professional would get every item right.

## Reference answer

[`reference/reference_answer.md`](reference/reference_answer.md) is computed by `scripts/build_reference.py` from the task documents alone. Because the data are simulated, the true corner positions are known, and the tests confirm that the reference coordinates match them within 5 mm and the area within 1 m².

| Figure | Reference |
| --- | --- |
| Angular misclosure | −10.0″ against an allowance of 36.7″ (15″ × √6) |
| Linear misclosure | 0.017 m on a perimeter of 939.593 m |
| Precision | 1:55,100 against a minimum of 1:5,000 |
| Verdict | Release for design |
| Area | 63,130.4 m² (6.3130 ha) |

## Rubric

[`rubric/rubric.csv`](rubric/rubric.csv) has 12 criteria worth 100 points. Each one names the figure or behaviour to check, its tolerance, and the type of failure it detects, so a grader can mark it yes or no without judgement calls.

| Failure type | Points | What it catches |
| --- | ---: | --- |
| Omission | 38 | Corrections, allowances or units left out |
| Hallucination | 34 | Wrong or invented figures and coordinates |
| Misinterpretation | 10 | Using the rejected D–E distance |
| Inference | 10 | A verdict not supported by passing figures under the current standard |
| Dependency | 8 | Applying the superseded standard |

The verdict criterion only awards points when the verdict rests on figures that pass under the current standard. A response that reaches "release" through the wrong method gets no credit for it.

## Example of grading

[`examples/illustrative_flawed_memo.md`](examples/illustrative_flawed_memo.md) is a memo **I wrote myself** to show the common mistakes in one place; it is not output from an AI model. It averages the D–E distances and applies the 2019 standard, and reaches the right verdict for the wrong reason. Graded with the rubric, it scores 24 out of 100:

```bash
python scripts/score_response.py examples/illustrative_flawed_memo_graded.csv
```

## Use it

```bash
pip install -r requirements.txt
python scripts/build_reference.py      # rebuilds the reference answer and trap table
python -m pytest -q                    # 7 tests
```

To test a model, give it `task/prompt.md` and the files in `task/documents/`, copy `rubric/grading_sheet_template.csv`, mark each criterion yes or no against the model's memo, and score it with `scripts/score_response.py`. No model responses are included in this repository.

`scripts/generate_documents.py` holds the true parcel corners and rebuilds the field data from them; change its seed or error settings to make new versions of the task.
