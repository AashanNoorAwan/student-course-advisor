# 🎓 Student Course Advisor — Multi-Objective Optimization

**M-Tech Python Internship | Phase 1, Week 1 Project**
**Student:** Muhammad Aashan Noor (Mtech-PY26020)
**Algorithm:** Multi-Objective Optimization (Weighted Sum + Pareto Dominance)
**GUI:** PyQt5

## What it does

Choosing university courses means balancing goals that fight each other: you want a **high GPA**, a **low weekly workload**, and courses that are **interesting and relevant to your career**. You can't maximize all three at once — easy courses may be boring, interesting courses may be heavy.

This app treats course selection as a **multi-objective optimization problem**:

1. **Search space generation** — it builds every possible course combination that fits inside your chosen credit-hour range (e.g., 12–16 credits).
2. **Objective evaluation** — each combination is scored on three objectives: average expected GPA (maximize), total weekly workload hours (minimize), and average interest/career-relevance (maximize).
3. **Normalization** — scores are scaled to 0–1 so the objectives can be compared fairly.
4. **Weighted sum** — the three sliders in the GUI set how much each objective matters to *you*. The app combines the normalized scores into one final score using your weights.
5. **Pareto front** — it also detects Pareto-optimal combinations (marked ★): combinations where no other option is better in *all* objectives at once. These are the "no-regret" choices.
6. The **top 10 combinations** are shown in a results table, best first.

## How to run it

```bash
pip install PyQt5
python course_advisor.py
```

Requires Python 3.8+. Tkinter is not used — the GUI is pure PyQt5 as assigned.

**Using the app:**
1. Look at the course catalog (left table).
2. Move the three sliders to say what matters most to you (0–10 each).
3. Set your minimum and maximum credit hours.
4. (Optional) Tick "Show only Pareto-optimal combinations."
5. Click **Recommend Best Combinations** — the top 10 appear below, with the search-space size and weights shown in the status box.

## Screenshots

<!-- Add 2–3 screenshots here before pushing to GitHub:
1. Main window on launch
2. Results after clicking Recommend with default weights
3. Results with "Pareto only" checked or different slider settings -->

![Main window](screenshots/main.png)
![Results](screenshots/results.png)

## How I used AI

I used Claude to **learn and understand** multi-objective optimization — specifically the difference between the weighted-sum method and Pareto dominance, and how to normalize objectives so the weights are fair. I also used it to debug PyQt5 layout issues and to review my code structure. The problem framing (which objectives to use, the course catalog data, the credit-hour constraint, and how the sliders map to weights) is my own design, and I can explain every function in the code.

## 🌐 Bonus: Live web demo

The same algorithm is also available as a colorful web app (`web_app.py`, built with Streamlit + Plotly), featuring an interactive **Pareto front trade-off chart**.

**Try it live:** `<paste your Streamlit/Replit link here>`

Run it yourself:
```bash
pip install -r requirements.txt
streamlit run web_app.py
```

> The PyQt5 desktop app (`course_advisor.py`) is the official submission as required by the task sheet. The web version is a bonus demo of the same optimization logic.

## Project structure

```
course_advisor.py   # official submission (PyQt5 desktop, algorithm + GUI)
web_app.py          # bonus web version (Streamlit + Plotly Pareto chart)
requirements.txt    # dependencies for both versions
README.md           # this file
screenshots/        # app screenshots
```

## Grading rubric mapping

| Criteria | How this project meets it |
|---|---|
| Solves real problem (30) | Directly recommends course combinations for real students |
| Phase 1 algorithm (25) | Multi-objective optimization: weighted sum + Pareto front |
| GUI functionality (25) | Full PyQt5 UI: catalog table, sliders, spinboxes, results table |
| Code quality (15) | Separated algorithm functions, comments, meaningful names |
| Testing (5) | Handles empty ranges, min>max, all-zero weights without crashing |
