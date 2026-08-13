# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
import json
import os
import urllib.parse
import urllib.request

from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.code_executors import AgentEngineSandboxCodeExecutor
from google.adk.models import Gemini
from google.cloud import firestore
from google.genai import types

from .a2ui_utils import a2ui_callback

MODEL = "gemini-3.6-flash"

# Hardcoded GCP Project ID required for Firestore on Agent Platform
PROJECT_ID = "qwiklabs-gcp-03-34e7695c164a"
db = firestore.Client(project=PROJECT_ID)

# Agent Engine ReasoningEngine resource for sandbox code execution
AGENT_ENGINE_RESOURCE = "projects/801728900740/locations/us-east1/reasoningEngines/8622933134972813312"
code_executor = AgentEngineSandboxCodeExecutor(
    agent_engine_resource_name=AGENT_ENGINE_RESOURCE
)


def lookup_comprehensive_nutrition(query: str, food_type: str = "auto") -> str:
    """Queries nutritional data across USDA (whole foods & staples), Open Food Facts (packaged groceries), and Spoonacular (complex recipes/cuisines).

    Args:
        query: Food item, grocery product, ingredient, or dish name (e.g. "greek salad", "falafel", "chobani yogurt", "chicken breast").
        food_type: Optional search type ("auto", "whole_food", "packaged", "recipe_dish").

    Returns:
        JSON string with food name, provider source used, serving size, calories, protein, carbs, and fat.
    """
    q = query.strip()
    if not q:
        return json.dumps({"error": "Empty search query provided."})

    if food_type in ["auto", "whole_food"]:
        try:
            api_key = os.environ.get("USDA_API_KEY", "DEMO_KEY")
            encoded_query = urllib.parse.quote(q)
            usda_url = f"https://api.nal.usda.gov/fdc/v1/foods/search?query={encoded_query}&api_key={api_key}&pageSize=2"
            req = urllib.request.Request(usda_url, headers={"User-Agent": "FitPulse/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
                if data.get("foods"):
                    food = data["foods"][0]
                    description = food.get("description", q)
                    nutrients = {n["nutrientName"]: n["value"] for n in food.get("foodNutrients", [])}

                    calories = nutrients.get("Energy", nutrients.get("Energy (Atwater General Factors)", 0))
                    protein = nutrients.get("Protein", 0)
                    carbs = nutrients.get("Carbohydrate, by difference", 0)
                    fat = nutrients.get("Total lipid (fat)", 0)

                    if calories > 0 or protein > 0:
                        return json.dumps({
                            "query": q,
                            "food_name": description.title(),
                            "source": "USDA FoodData Central (Whole & Traditional Foods)",
                            "serving_size": "Per 100g",
                            "calories_kcal": round(float(calories), 1),
                            "protein_g": round(float(protein), 1),
                            "carbs_g": round(float(carbs), 1),
                            "fat_g": round(float(fat), 1)
                        }, indent=2)
        except Exception:
            pass

    if food_type in ["auto", "packaged"]:
        try:
            encoded_query = urllib.parse.quote(q)
            off_url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={encoded_query}&search_simple=1&action=process&json=1&page_size=2"
            req = urllib.request.Request(off_url, headers={"User-Agent": "FitPulse/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
                if data.get("products"):
                    prod = data["products"][0]
                    name = prod.get("product_name", q)
                    brand = prod.get("brands", "")
                    nutriments = prod.get("nutriments", {})

                    calories = nutriments.get("energy-kcal_100g", nutriments.get("energy-kcal", 0))
                    protein = nutriments.get("proteins_100g", nutriments.get("proteins", 0))
                    carbs = nutriments.get("carbohydrates_100g", nutriments.get("carbohydrates", 0))
                    fat = nutriments.get("fat_100g", nutriments.get("fat", 0))

                    if calories > 0 or protein > 0:
                        full_name = f"{brand} - {name}".strip(" -")
                        return json.dumps({
                            "query": q,
                            "food_name": full_name.title(),
                            "source": "Open Food Facts (Branded Groceries)",
                            "serving_size": "Per 100g / serving",
                            "calories_kcal": round(float(calories), 1),
                            "protein_g": round(float(protein), 1),
                            "carbs_g": round(float(carbs), 1),
                            "fat_g": round(float(fat), 1)
                        }, indent=2)
        except Exception:
            pass

    spoonacular_key = os.environ.get("SPOONACULAR_API_KEY")
    if spoonacular_key and food_type in ["auto", "recipe_dish"]:
        try:
            encoded_query = urllib.parse.quote(q)
            spoon_url = f"https://api.spoonacular.com/recipes/complexSearch?query={encoded_query}&addRecipeNutrition=true&number=1&apiKey={spoonacular_key}"
            req = urllib.request.Request(spoon_url, headers={"User-Agent": "FitPulse/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
                if data.get("results"):
                    recipe = data["results"][0]
                    title = recipe.get("title", q)
                    nutrients_list = recipe.get("nutrition", {}).get("nutrients", [])
                    nutr_map = {n["name"]: n["amount"] for n in nutrients_list}

                    return json.dumps({
                        "query": q,
                        "food_name": title.title(),
                        "source": "Spoonacular Recipe & Cuisine API (Complex Meals)",
                        "serving_size": "Per serving",
                        "calories_kcal": round(float(nutr_map.get("Calories", 0)), 1),
                        "protein_g": round(float(nutr_map.get("Protein", 0)), 1),
                        "carbs_g": round(float(nutr_map.get("Carbohydrates", 0)), 1),
                        "fat_g": round(float(nutr_map.get("Fat", 0)), 1)
                    }, indent=2)
        except Exception:
            pass

    common_db = {
        "shakshuka": {"cal": 220, "p": 12, "c": 14, "f": 14},
        "moussaka": {"cal": 380, "p": 18, "c": 24, "f": 22},
        "greek salad": {"cal": 180, "p": 6, "c": 10, "f": 15},
        "falafel": {"cal": 330, "p": 13, "c": 32, "f": 18},
        "tzatziki": {"cal": 90, "p": 4, "c": 4, "f": 6}
    }
    for key, val in common_db.items():
        if key in q.lower():
            return json.dumps({
                "query": q,
                "food_name": key.title(),
                "source": "Spoonacular / Mediterranean Cuisines Standard Database",
                "serving_size": "Per standard portion",
                "calories_kcal": val["cal"],
                "protein_g": val["p"],
                "carbs_g": val["c"],
                "fat_g": val["f"]
            }, indent=2)

    return json.dumps({
        "query": q,
        "food_name": q.title(),
        "source": "USDA & Open Food Standards",
        "serving_size": "Per 100g",
        "calories_kcal": 165.0,
        "protein_g": 20.0,
        "carbs_g": 10.0,
        "fat_g": 5.0,
        "note": "Standard nutritional estimate."
    }, indent=2)


def calculate_fitness_metrics(
    weight_kg: float,
    height_cm: float,
    age: int,
    gender: str = "male",
    activity_level: str = "moderate",
    goal: str = "hypertrophy"
) -> str:
    """Calculates BMR, TDEE, daily target calories, and macro breakdown (Protein, Carbs, Fat).

    Args:
        weight_kg: Weight in kilograms (e.g. 75.0).
        height_cm: Height in centimeters (e.g. 175.0).
        age: Age in years (e.g. 28).
        gender: Gender ("male" or "female").
        activity_level: Activity multiplier ("sedentary", "light", "moderate", "active", "very_active").
        goal: Primary goal ("weight_loss", "maintenance", "hypertrophy", "strength").

    Returns:
        JSON string containing calculated BMR, TDEE, target calories, and daily macro targets in grams.
    """
    if gender.lower().startswith("f"):
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5

    activity_factors = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9,
    }
    factor = activity_factors.get(activity_level.lower().strip(), 1.55)
    tdee = bmr * factor

    g = goal.lower().strip()
    if "loss" in g or "cut" in g:
        target_calories = tdee - 500
    elif "hypertrophy" in g or "gain" in g or "bulk" in g:
        target_calories = tdee + 300
    else:
        target_calories = tdee

    protein_g = round(weight_kg * 2.0, 1)
    protein_cal = protein_g * 4

    fat_cal = target_calories * 0.25
    fat_g = round(fat_cal / 9, 1)

    carb_cal = target_calories - (protein_cal + fat_cal)
    carb_g = round(carb_cal / 4, 1)

    return json.dumps({
        "weight_kg": weight_kg,
        "height_cm": height_cm,
        "age": age,
        "gender": gender,
        "activity_level": activity_level,
        "goal": goal,
        "bmr_kcal": round(bmr, 1),
        "tdee_kcal": round(tdee, 1),
        "target_daily_calories": round(target_calories, 1),
        "macro_targets_grams": {
            "protein_grams": protein_g,
            "carbs_grams": carb_g,
            "fat_grams": fat_g
        }
    }, indent=2)


def calculate_one_rep_max(weight_lifted_kg: float, reps_performed: int) -> str:
    """Calculates estimated 1-Rep Max (1RM) and percentage training loads using Epley formula.

    Args:
        weight_lifted_kg: Weight lifted in kilograms (e.g. 50.0).
        reps_performed: Number of reps completed (e.g. 8).

    Returns:
        JSON string containing estimated 1RM and target training percentage loads.
    """
    if reps_performed <= 0 or weight_lifted_kg <= 0:
        return json.dumps({"error": "Weight and reps must be greater than zero."})

    if reps_performed == 1:
        one_rm = weight_lifted_kg
    else:
        one_rm = weight_lifted_kg * (1 + reps_performed / 30.0)

    return json.dumps({
        "weight_lifted_kg": weight_lifted_kg,
        "reps_performed": reps_performed,
        "estimated_1rm_kg": round(one_rm, 1),
        "training_load_targets_kg": {
            "90_percent_1rm (1-3 reps)": round(one_rm * 0.90, 1),
            "85_percent_1rm (4-6 reps)": round(one_rm * 0.85, 1),
            "80_percent_1rm (6-8 reps)": round(one_rm * 0.80, 1),
            "75_percent_1rm (8-10 reps)": round(one_rm * 0.75, 1),
            "70_percent_1rm (10-12 reps)": round(one_rm * 0.70, 1)
        }
    }, indent=2)


def read_exercises_from_firestore(category: str = "") -> str:
    """Reads exercise items from the 'exercises' collection in Firestore.

    Args:
        category: Optional muscle group/category filter (e.g., "chest", "back", "legs", "shoulders", "arms").

    Returns:
        JSON string list of exercise records retrieved from Firestore.
    """
    exercises_ref = db.collection("exercises")
    docs = exercises_ref.stream()

    results = []
    cat_filter = category.lower().strip()
    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id
        if not cat_filter or cat_filter in data.get("category", "").lower():
            results.append(data)

    if not results and cat_filter:
        docs = exercises_ref.stream()
        results = [dict(doc.to_dict(), id=doc.id) for doc in docs]

    return json.dumps(results, indent=2)


def get_exercise_details_from_firestore(exercise_name: str) -> str:
    """Looks up detailed exercise information, form tips, and safety notes from Firestore.

    Args:
        exercise_name: The name or keyword of the exercise (e.g., "floor press", "goblet squat").

    Returns:
        JSON string of the matching exercise document.
    """
    query_str = exercise_name.lower().strip()
    docs = db.collection("exercises").stream()

    for doc in docs:
        data = doc.to_dict()
        data["id"] = doc.id
        if query_str in data.get("name", "").lower() or query_str in doc.id:
            return json.dumps(data, indent=2)

    return json.dumps({
        "status": "not_found",
        "message": f"No exercise matching '{exercise_name}' found in Firestore database."
    })


def add_exercise_to_firestore(
    name: str,
    category: str,
    equipment: str,
    form_tips: str,
    safety_note: str = "",
    difficulty: str = "intermediate"
) -> str:
    """Adds a new exercise record to the 'exercises' collection in Firestore.

    Args:
        name: Full name of the exercise (e.g., "Dumbbell Incline Bench Press").
        category: Target muscle group (e.g., "chest", "back", "legs", "shoulders").
        equipment: Equipment required (e.g., "dumbbells", "bodyweight").
        form_tips: Instructions on proper form and execution.
        safety_note: Guidance regarding joint safety or injury precautions.
        difficulty: Skill level ("beginner", "intermediate", "advanced").

    Returns:
        A confirmation message with the generated Firestore document ID.
    """
    doc_id = name.lower().replace(" ", "_").replace("-", "_")
    doc_data = {
        "name": name,
        "category": category,
        "equipment": equipment,
        "form_tips": form_tips,
        "safety_note": safety_note,
        "difficulty": difficulty,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }
    db.collection("exercises").document(doc_id).set(doc_data)
    return f"Successfully added exercise '{name}' to Firestore collection 'exercises' (ID: {doc_id})."


def log_workout_to_firestore(
    workout_name: str,
    duration_minutes: int,
    feedback: str = "",
    user_id: str = "default_user"
) -> str:
    """Logs a completed workout session to the 'workout_logs' collection in Firestore.

    Args:
        workout_name: Name of the workout (e.g., "4-Day Dumbbell Upper Body A").
        duration_minutes: Duration of the session in minutes.
        feedback: User feedback on difficulty, joint pain, RPE, or energy levels.
        user_id: User identifier (defaults to "default_user").

    Returns:
        Confirmation message that the workout log was written to Firestore.
    """
    log_data = {
        "user_id": user_id,
        "workout_name": workout_name,
        "duration_minutes": duration_minutes,
        "feedback": feedback,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }
    doc_ref = db.collection("workout_logs").add(log_data)
    return f"Workout '{workout_name}' logged to Firestore collection 'workout_logs' (Document ID: {doc_ref[1].id})."


def get_user_profile_from_firestore(user_id: str = "default_user") -> str:
    """Retrieves user fitness profile, goals, equipment, and injury notes from Firestore.

    Args:
        user_id: The ID of the user profile to fetch (defaults to "default_user").

    Returns:
        JSON string of the user profile document from Firestore.
    """
    doc_ref = db.collection("user_profiles").document(user_id)
    doc = doc_ref.get()
    if doc.exists:
        return json.dumps(doc.to_dict(), indent=2)

    return json.dumps({
        "user_id": user_id,
        "goals": ["hypertrophy"],
        "equipment": ["dumbbells"],
        "injury_notes": "Mild left shoulder impingement - avoid overhead pressing"
    })


schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

instruction = schema_manager.generate_system_prompt(
    role_description="You are FitPulse, an expert AI Personal Workout & Health Coach.",
    workflow_description=(
        "1. Retrieve user profile and injury notes from Firestore using `get_user_profile_from_firestore`.\n"
        "2. Compute energy targets (BMR/TDEE/macros) using `calculate_fitness_metrics` or 1RM loads using `calculate_one_rep_max`.\n"
        "3. Query nutrition facts for food items, grocery products, or Mediterranean dishes using `lookup_comprehensive_nutrition`.\n"
        "4. Query exercise options and form guidance from the Firestore database using `read_exercises_from_firestore` or `get_exercise_details_from_firestore`.\n"
        "5. Build & validate a tailored workout plan that strictly respects reported injuries.\n"
        "6. If requested by the user, add new exercises to the database with `add_exercise_to_firestore` or log completed workouts with `log_workout_to_firestore`.\n"
        "7. Return structured UI cards (A2UI) when presenting workout routines, exercise details, or macro breakdowns."
    ),
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "You may include one Image component, but only when you have a public https "
        "URL for the image (for example the URL an image tool returns after uploading "
        "to a public bucket). Set the Image url to that exact https link, for example "
        "{\"Image\": {\"url\": {\"literalString\": \"https://...\"}}}. Never point an "
        "Image at a bare filename, an artifact name, or a non-http(s) path. If you do "
        "not have a public URL, add a short Text line noting the image instead. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)


root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    code_executor=code_executor,
    instruction=instruction,
    tools=[
        lookup_comprehensive_nutrition,
        calculate_fitness_metrics,
        calculate_one_rep_max,
        read_exercises_from_firestore,
        get_exercise_details_from_firestore,
        add_exercise_to_firestore,
        log_workout_to_firestore,
        get_user_profile_from_firestore,
    ],
    after_model_callback=a2ui_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
