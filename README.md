<div align="center">

# 🐾 Cat Shelter Insights

**Upload a cat photo and get its breed. Plus shelter population trends, powered by deep learning.**

A Flask web app with two parts: a **cat breed classifier** (MobileNetV2, 50 breeds) and a **shelter insights** page with LSTM time-series forecasts.

![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-web-000000?logo=flask&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-model-EE4C2C?logo=pytorch&logoColor=white)

</div>

---

## ✨ Features

### 🐱 Cat breed classification
- Upload a photo and the model predicts the breed with a **confidence score**
- Recognises **50 breeds** (Abyssinian, Bengal, Maine Coon, Persian, Ragdoll, Sphynx, …) plus an *Unknown* class for mixed or rare cats
- Shows a short description of the predicted breed
- Old uploads are cleaned up automatically

### 📈 Shelter insights
Visualisations of cat **intake** at a shelter, built with an **LSTM** time-series model:
- Daily prediction trend
- Last 7 days comparison
- Weekday averages
- 60-day trend

The goal: help shelter managers plan cage capacity, food, and staff ahead of time.

## 🧠 Model

| | |
|---|---|
| Architecture | MobileNetV2 (`mobilenetv2_100` via `timm`) |
| Classes | 51 (50 breeds + Unknown) |
| Weights | `best_model_mobilenetv2_100_balanced.pth` (trained on a balanced dataset) |
| Runs on | CPU or CUDA GPU, picked automatically |

## 🚀 Getting started

**Requirements:** Python 3.9+

```bash
git clone https://github.com/zuralazu/deeplearning-web.git
cd deeplearning-web
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open **http://localhost:5001**.

## 📁 Project structure

```
├── app.py                 # Flask app, model loading & prediction
├── best_model_*.pth       # Trained model weights
├── templates/
│   ├── landing.html       # Shelter insights page
│   └── predict_breed.html # Breed classifier page
└── static/
    ├── images/            # Trend charts
    └── uploads/           # Uploaded photos (not committed)
```

---

<div align="center">

Built by **[Azzura](https://github.com/zuralazu)** · Deep learning project

</div>
