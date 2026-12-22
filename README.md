# Canine ECG comparison | research prototype

This Python tool extracts peak times from a cropped canine ECG image, retrieves five similar strips using KNN and ranks published examples by interval similarity. The included bank has 272 strips from 17 [PhysioZoo](https://doi.org/10.13026/p63q-hq95) dog records. See [data attribution](source/LICENSE.txt) and [clinical figure credits](cases/index.json).

**Research use only.** Retrieved labels describe the published examples. They cannot diagnose the input. The upstream CNN–LSTM is separate and its flag is passed by the caller. Never infer absence of disease from a bypass, low score or timing match.

## Run locally (tested on Python 3.12)

    python -m pip install -r requirements.txt
    python report.py images/D01_000.png --seconds 8 --exclude 1 --out example.html

Open the generated example.html locally to see a disagreement between the direct timing rule and the neighbor vote.

## Analyze your own strip

Keep private inputs outside the repository or in the ignored private/ directory. Replace your_strip.png and the duration with the actual path and seconds.

    python report.py your_strip.png --seconds 8 --flag bad --out result.html
    python model.py your_strip.png --seconds 8

## Reproduce the evaluation

    python build.py
    python audit.py

These commands regenerate the PhysioZoo images, reference bank, grouped evaluation, gallery audit and demo. The stored bank is the fitted nonparametric model. No GPU or network needed after installing. Always set the actual visible duration, excluding margins. Supply a single dark trace on pale background, horizontal, no text, calibration marks, other leads or frames. Use 1600 x 280 for 8 s where possible. Accepts 2–30 s but only 8 s evaluated. Check every peak time manually. Do not use for a photograph, screen capture with annotations, or an uncalibrated strip. HTML embeds the input, so keep the output private. Use a new output filename.

For integration call report.report(path, seconds, flag='bad' if int(bad_ecg)==1 else 'good', out='review.html'). Use --exclude N for any included dog N, or neighbors can contain the query. The CLI defaults to an already flagged example. Neither raw CNN inference nor patient-level diagnostic outputs are included.

## Files and limitations

- source/ contains 17 PhysioZoo ECG recordings with marks, see source/LICENSE.txt and license.html. images/ has 16 nonoverlapping eight-second windows per record. bank.json lists reference and detected times in seconds, reference rate and CV, and features [rate, CV, max/median RR, half-height peak span in milliseconds]. Null denotes rejection. Labels are operational timing bins with CV priority (>=0.16), then rate (<105, 105 to <130, >=130). No clinical thresholds.
- cases/index.json contains 18 manually indexed panels from ten unmodified published images. Each entry includes author, DOI, title, CC BY 4.0 link, original image URL, caption, panel and analyst estimates of horizontal peak positions (pixels from left). Read each original caption. Different panels may be the same dog. No expert validation of these coordinates. The images are reference material, not formatted query inputs.
- results.csv contains seven runs per strip. Full is five-neighbor voting, timing uses two variables, rate uses one, direct applies bins, jpeg and small alter the input, speed misstates duration. The holdout excludes the whole source recording. Status match means supported vote, review means weak support, reject means no vector. The reported raw candidate score counts rejected inputs as errors and includes review candidates.
- gallery_audit.csv shows the top three published panels for supported queries. These are illustrative comparisons only. No disease accuracy, diagnosis, calibrated risk, treatment or clearance for work. Rate/CV cannot verify P waves, distinguish types of block, adjudicate ectopy or identify structural disease. Check lead, gain, timing, artifact and clinical context with a veterinary cardiologist. Distances from different stages have different units. All cases may be irrelevant.

Run python metrics.py to regenerate summary.txt (peak tolerances in seconds and record-level resampling). To verify the stored numerical outputs on Linux use sha256sum -c checksums. The example report highlights the shortest and longest detected intervals. Each strip necessarily has extremes, even if entirely normal.
