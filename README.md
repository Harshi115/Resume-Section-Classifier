 Resume Section Classifier

A machine learning-based system that automatically identifies and classifies section headings in resumes, such as Skills, Projects, Experience, Education, and other key sections.

## 📋 Overview

This project uses Support Vector Machine (SVM) to classify words in a resume and identify which words represent section headers. The classifier analyzes various features of text including font properties, formatting, and positioning to distinguish section headers from regular content.

## ✨ Features

- **Automatic Section Detection**: Identifies key resume sections like Experience, Education, Skills, Projects, etc.
- **Machine Learning Based**: Uses SVM with RBF kernel for accurate classification
- **Feature Engineering**: Extracts relevant features from text formatting and positioning
- **Scalable Training**: Can be trained on multiple resume samples
- **Word-Level Classification**: Operates at the word level for precise section identification

## 🚀 Getting Started

### Prerequisites

- Python 3.6 or higher
- Jupyter Notebook (optional, for running the notebook)

### Dependencies

```bash
pip install numpy pandas scikit-learn pickle-mixin
```

Required libraries:
- `numpy` - Numerical computing
- `pandas` - Data manipulation and analysis
- `scikit-learn` - Machine learning algorithms
- `pickle` - Data serialization

## 📊 Dataset Format

The project expects data in pickle format with the following structure:
- Training data: Pickle files containing feature arrays and labels
- Test data: Similar format for evaluation
- NLTK word vocabulary: JSON file mapping word IDs to actual words

### Features Used

The model uses 10 key features extracted from each word:
1. Font size
2. Bold formatting
3. Italic formatting
4. Capitalization patterns
5. Other text formatting attributes

Features **NOT** used (dropped during preprocessing):
- Word position (X, Y coordinates)
- Font style name
- Font color
- Page ID
- Word ID

## 🔧 Methodology

### Training Pipeline

1. **Data Loading**: Convert pickle files to CSV format
2. **Feature Selection**: Select relevant features and drop unnecessary ones
3. **Data Preprocessing**: 
   - Convert boolean values to binary (0/1)
   - Remove unwanted columns
   - Normalize data
4. **Data Merging**: Combine all training CSVs into a single dataset
5. **Model Training**: Train SVM classifier with RBF kernel (gamma=0.7, C=1.0)

### Testing Pipeline

1. **Data Preparation**: Process test pickle files similarly to training data
2. **Prediction**: Use trained SVM model to predict section headers
3. **Word Mapping**: Map predicted word IDs back to actual words using vocabulary
4. **Output**: Generate list of identified section header words

## 📁 Project Structure

```
resume-section-classifier/
├── LICENSE                          # MIT License
├── README.md                        # This file
├── ResumeSectionClassifier.ipynb   # Main Jupyter notebook
├── data/
│   ├── training/                   # Training pickle files (1-30)
│   ├── testing/                    # Testing pickle files (31-35)
│   └── nltk_words.vocab            # Word vocabulary JSON
└── output/
    ├── CSVFILE*.csv               # Converted training CSVs
    ├── MERGEDCSVFILE.csv          # Merged training data
    └── FILETEST*.csv              # Converted test CSVs
```

## 💻 Usage

### Running the Classifier

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/resume-section-classifier.git
cd resume-section-classifier
```

2. **Prepare your data**:
   - Place training pickle files (1.pickle to 30.pickle) in the data directory
   - Place test pickle files (31.pickle to 35.pickle) in the test directory
   - Ensure nltk_words.vocab is available

3. **Run the notebook**:
```bash
jupyter notebook ResumeSectionClassifier.ipynb
```

4. **Execute cells sequentially** to:
   - Load and preprocess data
   - Train the SVM model
   - Predict section headers on test data
   - View results

### Example Output

The classifier will identify section header words such as:
```python
['work', 'experience', 'education', 'it', 'language', 'known', 'other']
```

## 🎯 Model Performance

- **Training Dataset**: 30 resume samples (~30,521 words)
- **Test Dataset**: 5 resume samples
- **Algorithm**: Support Vector Machine (SVM) with RBF kernel
- **Hyperparameters**: 
  - Kernel: RBF (Radial Basis Function)
  - Gamma: 0.7
  - C (Regularization): 1.0

## 🔄 Customization

### Adjusting the Model

To modify the SVM parameters:
```python
C = 1.0  # Regularization parameter
rbf_svc = svm.SVC(kernel='rbf', gamma=0.7, C=C).fit(X_train, Y_train)
```

### Adding More Features

To include additional features, modify the feature selection step in cells 6-7 and adjust the column indices accordingly.

### Using Different Classifiers

The code also imports `RandomForestClassifier` which can be used as an alternative:
```python
from sklearn.ensemble import RandomForestClassifier
clf = RandomForestClassifier(n_estimators=100)
clf.fit(X_train, Y_train)
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

Copyright (c) 2025 HARSHITA CHATURVEDI

## 👥 Author

**HARSHITA CHATURVEDI**

## 🙏 Acknowledgments

- NLTK for word vocabulary resources
- scikit-learn for machine learning algorithms
- The open-source community for various tools and libraries

## 📧 Contact

For questions or feedback, please open an issue on the GitHub repository.

---

**Note**: This project is designed for educational and research purposes in the field of resume parsing and document understanding.fier
