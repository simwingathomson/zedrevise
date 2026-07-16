# ZedRevise Streamlit Redesign

ZedRevise is redesigned as a Python and Streamlit revision app for learners.

## Stack

| Component | Platform |
| --- | --- |
| Frontend | Streamlit |
| Backend | Python |
| Hosting | Streamlit Community Cloud |
| Deployment | GitHub repository connected to Streamlit Cloud |

## Features

- Login and signup screen
- Learner dashboard after authentication
- Grade selector with Grade 7 focus
- Subject cards for Grade 7 and other grades
- Revision categories for past papers, quizzes, notes, and progress
- Past paper area for attached Grade 7 Special Paper examples
- Simple local demo user storage in `.streamlit_users.json`

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Open Streamlit Community Cloud.
3. Create a new app from the GitHub repository.
4. Set the main file path to `app.py`.
5. Deploy.

For production, replace the local JSON user store with a database or managed authentication provider.
