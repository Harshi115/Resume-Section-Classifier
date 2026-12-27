# Resume Section Classifier

A machine-learning notebook that identifies likely section headings in resumes using word-level formatting features and a support vector machine (SVM).

## Requirements

- Python and Jupyter Notebook
- NumPy, pandas, and scikit-learn
- The original training/test data and word vocabulary (not included in this repository)

```bash
git clone https://github.com/Harshi115/Resume-Section-Classifier.git
cd Resume-Section-Classifier
python -m pip install numpy pandas scikit-learn jupyter
```

Only load pickle files from a trusted source; unpickling can execute code.

## Prepare the data

The notebook uses relative paths and expects these folders at the repository root:

```text
Resume-Section-Classifier/
├── resume section claasifier/
│   └── ResumeSectionClassifier.ipynb
└── input/
    ├── data-resume/
    │   └── 1.pickle ... 30.pickle
    ├── test-resume/
    │   └── 31.pickle ... 35.pickle
    └── vocabfile/
        └── nltk_words.vocab
```

Each training/test pickle contains the word-feature rows and their labels. The vocabulary is JSON used to map predicted word IDs back to words.

## Run

Launch Jupyter from the notebook directory so these paths resolve correctly:

```bash
cd "resume section claasifier"
jupyter notebook ResumeSectionClassifier.ipynb
```

Execute the cells in order. The notebook converts the input data to CSV, removes unused columns, combines the training samples, trains an RBF-kernel SVM, and predicts section headings. It preprocesses five test files; the final prediction cells currently use sample 31.

The generated CSV files are intermediate outputs. Re-running the merge cell overwrites its output rather than appending duplicate rows.

## Model

- Algorithm: support vector machine with RBF kernel
- Hyperparameters: `gamma=0.7`, `C=1.0`
- Output: predicted section-header word IDs and the corresponding words from the vocabulary

This project is intended for educational and research use; the original dataset is needed to reproduce a full training run.

## License

See [LICENSE](LICENSE) for the repository's license.
