# AgroVision AI 🌱

<p align="center">
  <strong>🌿 Smarter Crop Care. Powered by AI.</strong><br/>
  An AI-powered crop disease detection experience with English and Tamil support.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/AI-Crop%20Health-2E7D32?style=flat-square" alt="AI Crop Health" />
  <img src="https://img.shields.io/badge/Interface-Bilingual-388E3C?style=flat-square" alt="Bilingual interface" />
  <img src="https://img.shields.io/badge/Deployment-Streamlit%20Cloud-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit Cloud deployment" />
</p>

<p align="center">
  <a href="https://agrovision-ai-jeeva424.streamlit.app/"><img src="https://img.shields.io/badge/🚀_Launch_Live_App-AgroVision_AI-176B3A?style=for-the-badge" alt="Launch AgroVision AI" /></a>
  <a href="https://github.com/JEEVA424/AgroVisionAI"><img src="https://img.shields.io/badge/GitHub-Source_Code-181717?style=for-the-badge&logo=github" alt="GitHub source code" /></a>
</p>

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-Deep%20Learning-FF6F00?style=flat-square&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Keras](https://img.shields.io/badge/Keras-Model%20Inference-D00000?style=flat-square&logo=keras&logoColor=white)](https://keras.io/)
[![Languages](https://img.shields.io/badge/Languages-English%20%7C%20Tamil-2E8B57?style=flat-square)](#supported-languages)
[![Live Demo](https://img.shields.io/badge/Live-Demo-176B3A?style=flat-square&logo=streamlit&logoColor=white)](https://agrovision-ai-jeeva424.streamlit.app/)

AgroVision AI is an AI-powered crop disease detection and smart farming assistant built using Python, TensorFlow, and Streamlit.

It helps users identify possible crop diseases from leaf images using deep learning. It also provides disease information, preventive measures, general farming recommendations, scan history, and analytics through a bilingual web application.

> **Try it live:** [agrovision-ai-jeeva424.streamlit.app](https://agrovision-ai-jeeva424.streamlit.app/)

## 🧭 Explore the Project

| 🚀 Live Demo | 💻 Source Code | 🧪 Model & Testing |
|:---:|:---:|:---:|
| [Open AgroVision AI](https://agrovision-ai-jeeva424.streamlit.app/) | [View on GitHub](https://github.com/JEEVA424/AgroVisionAI) | [Evaluation details](#model-evaluation) |

<details>
<summary><strong>📚 Table of Contents</strong></summary>

- [Live Application](#live-application)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [AI Model Information](#ai-model-information)
  - [Model Evaluation](#model-evaluation)
- [Supported Languages](#supported-languages)
- [Installation and Setup](#installation-and-setup)
  - [Prerequisites](#prerequisites)
- [Project Structure](#project-structure)
- [Automated Testing](#automated-testing)
- [Deployment](#deployment)
  - [Deployment Steps](#deployment-steps)
  - [Database Note](#database-note)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [Project Status](#project-status)
- [License](#license)

</details>

---

## 🚀 Live Application

<p align="center">
  <a href="https://agrovision-ai-jeeva424.streamlit.app/">
    <img src="https://img.shields.io/badge/🌱_TRY_AGROVISION_AI-Launch_the_live_application-176B3A?style=for-the-badge&logo=streamlit&logoColor=white" alt="Launch AgroVision AI" />
  </a>
</p>

<p align="center">
  <em>Explore the deployed application and experience AI-assisted crop disease detection.</em>
</p>

The live application includes the Dashboard, Disease Detection, Scan History, and About pages. It supports both English and Tamil.

## Features

| Feature | Description |
|---|---|
| **AI Crop Disease Detection** | Analyze uploaded leaf images using a trained deep learning model. |
| **Top-3 Predictions** | Display the three most likely disease classifications with confidence scores. |
| **Disease Information** | View symptoms, causes, prevention methods, and recommendations for detected diseases. |
| **Bilingual Interface** | Supports English and Tamil. |
| **Scan History** | Save, view, and manage previous disease detection results. |
| **Analytics Dashboard** | Visualize scan statistics, disease distribution, crop distribution, healthy versus diseased results, and activity trends. |
| **Image Validation** | Supports JPG, JPEG, and PNG images with a maximum upload size of 10 MB. |
| **Responsive Interface** | Built with Streamlit for an accessible web-based experience. |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| Streamlit | Web application interface |
| TensorFlow | Deep learning framework |
| Keras | Model loading and inference |
| MobileNetV2 | Image classification architecture |
| NumPy | Numerical processing |
| Pillow | Image loading and preprocessing |
| Pandas | Data processing |
| Plotly | Interactive analytics and charts |
| SQLite | Scan history database |
| scikit-learn | Model evaluation |
| unittest | Automated testing |

## AI Model Information

AgroVision AI uses a trained MobileNetV2-based image classification model to identify crop leaf diseases.

**Model specifications:**

| Specification | Details |
|---|---|
| Architecture | MobileNetV2 |
| Input image dimensions | 224 × 224 pixels |
| Number of output classes | 15 |
| Total parameters | 2,277,199 |
| Dataset | PlantVillage |
| Model file | `models/agrovision_best.keras` |
| Class mapping | `models/class_names.json` |
| Image preprocessing | MobileNetV2 `preprocess_input` |

### Model Evaluation

The model was evaluated using 4,134 held-out validation images from the PlantVillage dataset.

| Evaluation Metric | Result |
|---|---:|
| Accuracy | 89.07% |
| Macro Precision | 87.07% |
| Macro Recall | 89.54% |
| Macro F1-score | 87.82% |
| Weighted Precision | 89.93% |
| Weighted Recall | 89.07% |
| Weighted F1-score | 89.25% |

**Evaluation reports**

The following evaluation files are available in the `reports/` directory:

- `classification_report.csv` – Per-class precision, recall, and F1-score.
- `confusion_matrix.png` – Visualization of classification performance.
- `evaluation_summary.json` – Overall evaluation metrics.

**Model limitations**

The PlantVillage dataset contains images captured under relatively controlled conditions. Real-world field images may produce lower accuracy because of lighting, backgrounds, image quality, and variations in plant symptoms.

Prediction confidence scores are not calibrated probabilities. Predictions should be treated as preliminary guidance rather than a confirmed agricultural diagnosis.

## Supported Languages

The application supports two languages:

- English
- தமிழ் (Tamil)

Users can switch languages through the application interface.

## Installation and Setup

Follow these steps to run AgroVision AI locally.

### Prerequisites

- Python 3.12
- Git
- Internet connection for installing dependencies

### 1. Clone the Repository

```bash
git clone https://github.com/JEEVA424/AgroVisionAI.git
cd AgroVisionAI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\\.venv\\Scripts\\Activate.ps1
```

### 4. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 5. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will normally open at:

`http://localhost:8501`

## Project Structure

```text
AgroVisionAI/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── .streamlit/
│   └── config.toml
│
├── models/
│   ├── agrovision_best.keras
│   └── class_names.json
│
├── src/
│   ├── components/
│   │   ├── dashboard.py
│   │   └── detection.py
│   │
│   └── utils/
│       ├── database.py
│       ├── disease_info.py
│       ├── evaluate_model.py
│       ├── image_validator.py
│       ├── predictor.py
│       └── translations.py
│
├── data/
├── assets/
├── database/
├── reports/
│
└── tests/
    ├── test_database.py
    ├── test_disease_info.py
    ├── test_translations.py
    ├── test_image_validator.py
    ├── test_detection.py
    └── test_predictor.py
```

## Automated Testing

AgroVision AI includes automated unit tests using Python's built-in `unittest` framework.

Run all tests using:

```bash
python -m unittest discover -s tests -v
```

The project contains 27 automated tests covering:

- Database operations
- Disease information
- English and Tamil translations
- Image validation
- Disease detection functionality
- Prediction pipeline

All 27 tests passed during the completed local testing phase.

## Deployment

AgroVision AI is deployed using Streamlit Community Cloud.

**Live application:** [https://agrovision-ai-jeeva424.streamlit.app/](https://agrovision-ai-jeeva424.streamlit.app/)

### Deployment Steps

1. Create or open your GitHub repository.
2. Upload the AgroVision AI project files to the repository.
3. Ensure the trained model `models/agrovision_best.keras` and `models/class_names.json` are included.
4. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
5. Sign in using your GitHub account.
6. Create a new application.
7. Select the AgroVision AI GitHub repository.
8. Set the main application file to `app.py`.
9. Deploy the application.

Streamlit Community Cloud installs the required packages using `requirements.txt`.

### Database Note

AgroVision AI uses SQLite to store crop disease scan history.

The local database is stored in the project's `database/` directory.

Streamlit Community Cloud does not guarantee persistence of files stored in the application's local filesystem. Therefore, scan history may be lost when the application restarts or is redeployed.

For long-term production use, a managed external database is recommended.

## Limitations

- Predictions depend on image quality, lighting, and visible leaf symptoms.
- The model was evaluated on PlantVillage validation data rather than a comprehensive real-world field dataset.
- Similar-looking crop diseases may be misclassified.
- Prediction confidence scores are not calibrated probabilities.
- Environmental conditions and real-world backgrounds may affect prediction performance.
- Farming recommendations are general informational guidance and should not replace professional agricultural advice.
- The application does not provide a guaranteed diagnosis or prescribe chemical pesticide treatments.

## Future Enhancements

Potential future improvements include:

- Integration with real-time weather information.
- Additional crop and disease categories.
- Field-image dataset expansion and model retraining.
- External database integration for persistent scan history.
- Improved model calibration and field performance evaluation.
- Mobile-friendly enhancements.
- More regional language support.

## Project Status

The core AgroVision AI application has been implemented, including:

- Trained AI model integration.
- Crop disease detection and Top-3 predictions.
- English and Tamil language support.
- Disease information and farming recommendations.
- SQLite-based scan history.
- Interactive analytics dashboard.
- Image validation.
- Automated testing and model evaluation.

The application is deployed and available through the live Streamlit link in this README.

## License

No license has been added yet. Add an appropriate open-source license before distributing or publishing this project.

---

<p align="center">
  <strong>🌱 AgroVision AI</strong><br/>
  <em>Empowering Smart Farming Through Artificial Intelligence</em><br/><br/>
  <a href="https://agrovision-ai-jeeva424.streamlit.app/">Launch Live App</a>
  ·
  <a href="https://github.com/JEEVA424/AgroVisionAI">Explore Source Code</a>
</p>
