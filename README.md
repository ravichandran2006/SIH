# 🌾 FarmAI Advisor API

Intelligent Agricultural Advisory System powered by FastAPI.

## 🚀 Quick Start

### 1. Clone the repository

```sh
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2. Create a virtual environment (recommended)

```sh
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```sh
pip install -r requirements.txt
```

If `requirements.txt` is missing, install manually:

```sh
pip install fastapi uvicorn
```

Add any other dependencies from your `src/` modules as needed.

### 4. Run the API server

```sh
python main.py
```

Or with hot-reload (recommended for development):

```sh
uvicorn main:app --reload
```

### 5. Access the API

- Root: [http://localhost:8000/](http://localhost:8000/)
- Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📁 Project Structure

```
farmai-advisor-backend/
│   main.py
│   requirements.txt
│   README.md
│   .gitignore
└───src/
    └───core/
    └───intelligence/
    └───api/
```

---

## ⚙️ Dependencies

- Python 3.8+
- FastAPI
- Uvicorn

Other dependencies may be required based on your `src/` modules.

---

## 🛠️ Development

- CORS is enabled for local and React Native development.
- Modify `main.py` for custom endpoints.
- Use `requirements.txt` to manage dependencies.

---

## 🙋‍♂️ Need help?

Open an issue or contact the maintainer.
