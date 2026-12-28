# ResumeLens — Resume Section Classifier

ResumeLens turns PDF, DOCX and text resumes into editable, structured sections. It is an educational document-layout and heading classifier, not an ATS rating, candidate ranking or hiring-decision tool.

## Demo features

- Upload text-based PDF, Word or UTF-8 TXT files, paste text or explore a fictional sample.
- Detect common headings (summary, education, skills, experience, projects and more) using normalized aliases with conservative character n-gram Linear SVM suggestions.
- Inspect the method and original line number for each section, retain unclassified content and correct labels or content.
- Visualize section categories and export the reviewed structure as JSON, CSV or Markdown.

## Quick start

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

No external model API or private training data is required. The demo uses handwritten heading examples; it has no claim of real-world classification accuracy. Scanned PDFs require OCR, which is not included. PDF reading order may be imperfect with multi-column layouts. Check extracted text before relying on the output.

The app processes uploaded documents in memory on the hosting server. Use fictional or non-sensitive samples on public hosting. The size limit is 8 MB and the PDF page limit is 12.

## Regression tests

```bash
python -m unittest discover -s tests -v
```

## Original research notebook

The original [ResumeSectionClassifier.ipynb](resume%20section%20claasifier/ResumeSectionClassifier.ipynb) remains unchanged. It uses word-level formatting features and an RBF SVM (gamma 0.7, C 1.0). To reproduce it, obtain its original training/test data and vocabulary from a trusted source (not bundled here) and arrange them under the repository root:

```text
input/
  data-resume/1.pickle ... 30.pickle
  test-resume/31.pickle ... 35.pickle
  vocabfile/nltk_words.vocab
```

Launch Jupyter from the notebook directory, then run its cells sequentially. Only load trusted pickles. The interactive demo above is an independent heading-text model, not the notebook's original trained model.

## Deployment

Streamlit Community Cloud: select this repository, branch `main` (or the repository's default branch) and entry point `app.py`. No secrets are needed.


### Vercel (browser version)

Import the repository into Vercel using its default branch and repository root. The included `vercel.json` serves only the `web/` directory as a static application. There are no server-side functions or API keys. Documents are processed locally using PDF.js, Mammoth and the exported character n-gram Linear SVM (the same training examples as the Python demo). PDF/DOCX parsing libraries load from a pinned CDN when needed. Review the text and classification; this is not an ATS score or a hiring recommendation.

Local browser preview: `python -m http.server 8000 --directory web` then open http://localhost:8000.

Regenerate the browser model: `python export_model.py`. Web classifier tests: `node web-tests/classifier.test.mjs`.

## License

See [LICENSE](LICENSE).

