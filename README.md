# PDF Section Remover Tool

A Streamlit web application that automatically detects sections and points in PDF files and allows you to remove selected sections to generate a new PDF.

## Features

- 📄 **Automatic Section Detection**: Automatically identifies all sections and points in your PDF
- ✅ **Interactive Selection**: Select which sections you want to remove using checkboxes
- 🚀 **Instant Generation**: Generate modified PDF instantly
- 📥 **Download Ready**: Download your modified PDF with one click

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the Streamlit app:
```bash
streamlit run app.py
```

2. Upload your PDF file using the file uploader

3. The app will automatically detect all sections/points in the PDF

4. Select the sections you want to remove by checking the boxes

5. Click "Generate Modified PDF" to create your new PDF

6. Download the modified PDF

## How It Works

The tool uses PyMuPDF and pdfplumber to:
- Extract text and structure from PDF files
- Detect sections based on patterns (bilingual format, keywords, etc.)
- Remove selected sections using PDF redaction
- Generate a clean, modified PDF

## Requirements

- Python 3.7+
- streamlit
- PyMuPDF (fitz)
- pdfplumber
