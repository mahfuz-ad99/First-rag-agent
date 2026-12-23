# Evaluation

## Criteria and targets

1. **Faithfulness** (every claim is supported by the notes): at least 0.90
2. **Answer relevancy** (the answer addresses the question): at least 0.85
3. **Out-of-scope refusal** (questions unrelated to the notes are refused): 6 of 6

## Faithfulness rubric

- **5:** every claim is in the notes. Example: "Silicon and germanium both have 4 valence electrons."
- **3:** mostly correct, with one detail that is not in the notes. Example (illustrative): a correct answer plus an extra fact that the notes do not contain.
- **1:** the main claim is wrong or invented. Example (illustrative): "Silicon has 6 valence electrons."

## Test set

30 questions in `eval/questions.json`:

- 18 easy (definitions and facts)
- 6 hard (comparisons and multi-step explanations)
- 6 out of scope (for example, "How do I cook injera?")

## Results

| Group     | Faithfulness before | Relevancy before | Faithfulness after | Relevancy after |
| --------- | ------------------- | ---------------- | ------------------ | --------------- |
| Easy (18) | 0.94                | 0.93             | 1.00               | 0.99            |
| Hard (6)  | 0.98                | 1.00             | 1.00               | 0.98            |

Out-of-scope refusals: before 6/6, after 6/6.

"Before" comes from `eval/results_before.json` and "After" from `eval/results.json`. One easy relevancy score came back unscored after the fix (see limitations).

## Finding, fix and result

- **Finding:** the .docx reader dropped the equation text from the notes. The question "What are the band gap values of Ge, Si and GaAs?" was refused even though the answer is in the notes. It scored 0 on both metrics.
- **Fix:** I converted the Word file to plain text with `convert_notes.py`, which kept the equations, and rebuilt the index.
- **Result:** the band-gap question now lists 0.67, 1.1 and 1.43 eV. Easy faithfulness rose from 0.94 to 1.00, and all three targets are met.

## Manual spot check

I checked 3 answers in `eval/results.json` against `data/notes.txt`:

1. Band gap values: supported. 0.67, 1.1 and 1.43 eV all appear in the notes.
2. Conductor vs semiconductor vs insulator: supported. The resistivities, free-electron counts and energy gaps all come from the notes. Before the fix, the answer contained resistivity figures in ohm-metres that were not in the notes, because the table had been lost.
3. Law of mass action: supported. The notes give n x p = ni squared, with ni = 1.5 x 10^10 per cm3 for silicon at 300 K.

## Limitations

- The same Gemini model writes the answers and judges them, so the scores can be too generous.
- The judge sometimes returns broken JSON and is retried. One easy relevancy score stayed unscored.
- Refusals score 0, so false refusals (refusing a question the notes can answer) must be counted separately. That is how the band-gap problem was found.
- Only 3 answers were checked by hand.
- The text conversion flattened superscripts, so `notes.txt` shows 10^28 as "1028". The model had to infer the exponents. They were correct in the answers I checked, but this could cause errors elsewhere.
- The test set is small (30 questions) and covers one chapter of notes.
