# Django CSV Upload Project

## Overview

This Django project provides a REST API endpoint to upload CSV files and insert validated records into the database efficiently using batch inserts.

## Features

* Upload CSV files using a REST API.
* Validate data using Django REST Framework serializers.
* Handle large files efficiently with batch processing.
* Return a detailed upload summary (saved, rejected, duplicates, validation errors).

## Requirements

* Python 3.8+
* Django 4.x+
* Django REST Framework 3.x+

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/vgthomson/API-Development
cd API-Development
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

* **Windows:**

```bash
venv\Scripts\activate
```

* **macOS/Linux:**

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run migrations

```bash
python manage.py makemigrations
python manage.py migrate
```
### 6. Run tests

```bash
python manage.py test
```

### 7. Run the development server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser.



## API Usage

### Endpoint

```
POST http://127.0.0.1:8000/upload-csv/
```

### Request Type

`multipart/form-data`

### File for Test
* Upload CSV file from utilities folder, modify if required.

### Example cURL for Testing/ You can use Postman.
* Open a terminal in the same project folder, `cd utilities`
```
curl -X POST http://127.0.0.1:8000/upload-csv/ \
-F "file=@sample_input.csv"
```
* Check the output JSON file.

### Files in Utilities Folder

* sample_input.csv
* sample_output.json
* unit_tests_results.png
