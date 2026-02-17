# 🚀 CurricuForge – GenAI-Powered Curriculum Design Platform

CurricuForge is a **production-ready GenAI curriculum builder** that automatically generates **structured, semester-wise academic curricula** based on user-defined constraints such as skill/domain, education level, number of semesters, weekly hours, and industry focus.

Unlike static syllabus templates, CurricuForge uses **local Generative AI (Ollama + LLaMA)** to dynamically design **institution-ready curricula** with topics, learning outcomes, credits, and capstone projects.

---

## 🎯 Problem Statement

Designing academic curricula is a **manual, time-consuming, and repetitive process**.  
Educators and institutions face challenges such as:

- Aligning curricula with fast-changing industry demands  
- Structuring semester-wise learning progression  
- Redesigning programs for new and emerging skills  
- Ensuring consistency in credits, outcomes, and assessments  

---

## 💡 Solution

CurricuForge automates curriculum design using **Generative AI**, allowing educators to generate **custom, industry-aligned, semester-wise curricula in minutes**.

The system dynamically adapts to academic constraints instead of relying on fixed templates, producing **ready-to-use syllabi and downloadable PDFs**.

---

## ✨ Key Features

- 🔹 Dynamic curriculum generation (no fixed templates)
- 🔹 Semester-wise structured syllabus
- 🔹 Learning outcomes for each course
- 🔹 Topic-wise curriculum breakdown
- 🔹 Capstone project generation
- 🔹 PDF export for institutional use
- 🔹 Local AI inference using Ollama (privacy-friendly & offline-ready)
- 🔹 Clean, modern, and responsive UI

---

## 🧠 What Makes CurricuForge Unique?

- ✅ Uses **local GenAI (Ollama)** instead of cloud APIs  
- ✅ Works offline and ensures **data privacy**  
- ✅ Curriculum adapts to **real academic constraints**  
- ✅ Ensures **logical learning progression across semesters**  
- ✅ Produces **judge- and institution-ready outputs**  
- ✅ Fully functional end-to-end system (not just a demo UI)

---

## 🛠️ Technology Stack

### Frontend
- HTML5  
- CSS3  
- JavaScript  

### Backend
- Python  
- Flask  

### AI Engine
- Ollama (LLaMA local model)

### PDF Generation
- ReportLab  

---

## 🧩 System Architecture

1. User enters curriculum requirements  
2. Backend validates inputs  
3. Structured prompt sent to local GenAI (Ollama)  
4. AI generates semester-wise curriculum  
5. Curriculum rendered dynamically in UI  
6. Curriculum exported as a formatted PDF  

---

## 🚀 How to Run the Project Locally

### 1️⃣ Clone the repository
```bash
git clone https://github.com/Ananya-2486/CurricuForge.git
cd CurricuForge

2️⃣ Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

3️⃣ Install dependencies
pip install -r requirements.txt

4️⃣ Start Ollama service
ollama serve

5️⃣ Run Flask application
python app.py

6️⃣ Open in browser
http://127.0.0.1:5000



