# AI Career Path Recommender

Internee.pk task: an AI system that suggests career paths and learning
roadmaps based on an intern's skills and interests, and tracks their
progress over time.

## Stack
- **Python** — core language
- **TensorFlow** — small feed-forward neural net that matches a skill
  vector to career paths (trained on synthetic data generated from the
  career dataset in `data/careers.py`)
- **OpenAI-compatible API** (OpenRouter or OpenAI) — turns the raw model
  scores into a warm, personalized written recommendation
- **SQLite** — stores intern profiles and tracks learning-path milestones
- **Streamlit** — UI

## Setup

```bash
cd career_recommender
pip install -r requirements.txt
```

Set your API key as an environment variable (use **one** of these —
you mentioned you have an OpenRouter key, so use the first):

```bash
# OpenRouter (recommended — matches your existing key)
export OPENROUTER_API_KEY="sk-or-..."

# OR plain OpenAI
export OPENAI_API_KEY="sk-..."
```

On Windows PowerShell:
```powershell
$env:OPENROUTER_API_KEY="sk-or-..."
```

Or create a `.env` file and load it (e.g. with `python-dotenv`) if you
prefer — just make sure the variable is present in the process
environment before `streamlit run` starts.

## Run

```bash
streamlit run app.py
```

First run will automatically train the TensorFlow model (a few seconds)
and cache it as `model/career_model.keras`. Delete that file any time to
force retraining.

## How it works

1. **Input** — intern selects skills + writes interests.
2. **TensorFlow model** (`model/recommender.py`) scores skill-overlap
   against 7 predefined career paths and returns top-3 ranked matches.
3. **LLM layer** (`llm/roadmap_generator.py`) takes those raw scores and
   writes a personalized, human-readable recommendation + reasoning.
4. **SQLite** (`db/progress_tracker.py`) saves the profile and creates a
   checklist of learning-path milestones the intern can tick off over
   time — visible in the "My Progress" tab.

## Extending it

- Add more careers / skills in `data/careers.py`, then delete
  `model/career_model.keras` to retrain.
- Swap the synthetic training data for real submitted intern profiles
  once you have enough of them, for a genuinely learned model instead
  of a rule-derived one.
- Deploy on Oracle Cloud (matches your existing always-on setup) with
  `streamlit run app.py --server.port 8501 --server.address 0.0.0.0`.
