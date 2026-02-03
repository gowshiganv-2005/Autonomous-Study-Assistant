# 🤖 Autonomous Study Assistant AI Agent

An intelligent, self-managing study partner that helps you achieve your academic goals through structured planning and progress tracking.

## ✨ Features
- **Goal-Oriented Planning**: Enter a goal like "Prepare for ML exam," and the agent splits the syllabus.
- **Dynamic Roadmap**: Generates a 7-day (or custom) roadmap with specific targets.
- **JSON Memory**: Stores all tasks and progress locally.
- **Interactive Dashboard**: Premium UI with progress charts and task management.
- **Autonomous Chat**: Get help, explanations, or updates to your plan via an integrated AI tutor.

## 🚀 Getting Started

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set API Key**:
   - Create a `.env` file from `.env.example`.
   - Add your [Google AI API Key](https://aistudio.google.com/app/apikey).
   - Alternatively, enter it directly in the app sidebar.

3. **Run the Agent**:
   ```bash
   run.bat
   ```

## 🛠️ Tech Stack
- **AI Brain**: Gemini 1.5 Flash (Google Generative AI)
- **Frontend**: Streamlit
- **Data Viz**: Plotly & Pandas
- **Storage**: JSON-based persistent memory
