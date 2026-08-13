# FitPulse — Personal AI Workout & Health Coach

**One-liner:** A conversational fitness coach that creates personalized workouts, tracks progress, and adapts recommendations based on user goals, history, constraints, and feedback.

![FitPulse Demo](assets/demo.gif)

---

## 🎯 Project Overview & North Star

When a user asks, *"What should I do today?"*, **FitPulse** uses their stored goals, workout history, equipment, preferences, and current physical constraints to recommend an optimized workout plan, then remembers the outcome to continuously improve future recommendations.

### 🔁 Agent Execution Loop

1. **Understand & Contextualize**: Parse user goals, experience, schedule, equipment, and physical limitations.
2. **Memory & History Retrieval**: Query Vertex AI Memory Bank and Firestore for past sets, reps, RPE, and injury history.
3. **Knowledge & Data Search**: Retrieve exercises and form guidance via Vertex AI RAG Engine and nutrition/macro databases.
4. **Sandbox Calculation**: Run `AgentEngineSandboxCodeExecutor` in a secure Python sandbox to calculate BMR, TDEE, macros, and 1RM progression.
5. **A2UI Generation**: Render actionable, interactive A2UI workout cards and tables directly in the chat interface.
6. **Log & Adapt**: Collect workout feedback, update Firestore/Memory Bank, and adjust future volume and intensity.

---

## ✨ Key Features

* 🏋️ **Personalized Hypertrophy & Strength Plans**: Tailored weekly splits with auto-calculated volume, sets, and progressive overload.
* 🛡️ **Safety-First Injury Adaptation**: Automatically substitutes exercises for physical limitations (e.g. replacing overhead presses for shoulder impingement).
* 📊 **Calculations in Sandbox**: Accurate BMR, TDEE, Macro targets, and 1 Rep Max (1RM) estimations calculated via sandboxed Python execution.
* 🥗 **Comprehensive Nutrition Lookup**: Combines USDA, Open Food Facts, and Spoonacular data for generic and branded foods.
* 🎨 **Interactive A2UI Cards**: Native A2UI (v0.8) cards for exercise forms, macro breakdowns, and workout logging.
* 🤖 **Autonomous Long-Term Memory**: Remembers preferences, injuries, and performance across sessions without manual re-entry.

---

## ☁️ Google Cloud & Agent Platform Stack

FitPulse leverages the full suite of **Google Cloud & Agent Development Kit (ADK)** services:

* 🧠 **Vertex AI Memory Bank**: Manages persistent long-term memory across sessions for user profiles, workout logs, and physical constraints.
* 🔥 **Firestore**: NoSQL database for the structured exercise library (`exercises`) and user profiles (`user_profiles`).
* 🗄️ **Cloud Storage**: Bucket (`gs://fitpulse-assets-qwiklabs-gcp-03-34e7695c164a`) for storing exercise illustrations and media assets.
* 📚 **Vertex AI RAG Engine**: Vector database for retrieving evidence-based training knowledge and exercise form guides.
* 🖼️ **Imagen (Image Generation)**: Generates visual exercise form illustrations and milestone badges.
* 🎴 **A2UI (v0.8)**: Generates structured, display-ready UI cards for workout routines and macro targets.
* 🧪 **Agent Engine Sandbox**: Isolated Python execution environment (`AgentEngineSandboxCodeExecutor`) for safe mathematical logic.
* 🚀 **Agent Runtime (Reasoning Engine)**: Serverless production deployment on Vertex AI Reasoning Engine in `us-east1`.

---

## 🛡️ Safety & Coaching Logic

* **Conservative Injury Handling**: Avoids aggravating reported physical limitations and prompts for clarification if injury details are incomplete.
* **Non-Medical Boundary**: Provides exercise and nutrition guidance only, encouraging professional medical evaluation for concerning symptoms.
* **Progressive Overload**: Adjusts weights and reps based on reported Rate of Perceived Exertion (RPE) and adherence.

---

## 🚀 Quick Start

### Prerequisites

* Python 3.12+
* `uv` package manager
* Google Cloud SDK with authenticated Application Default Credentials

### Installation

```bash
# Clone repository and navigate to fitpulse
cd fitpulse

# Install dependencies using uv
agents-cli install
```

### Running Locally

Launch the local ADK Web development playground:

```bash
agents-cli playground
```

Open `http://127.0.0.1:8080/dev-ui/?app=app` in your browser.

### Testing & Evals

Run the test suite and agent evaluations:

```bash
# Unit & integration tests
uv run pytest tests/

# Evaluate agent behavior
agents-cli eval
```

### Cloud Deployment

Deploy to Vertex AI Agent Runtime:

```bash
agents-cli deploy
```

---

## 📄 License

Apache 2.0
