"""Seed script for FitPulse Firestore database."""

import sys
from google.cloud import firestore

PROJECT_ID = "qwiklabs-gcp-03-34e7695c164a"


def seed_database():
    print(f"Connecting to Firestore with project ID: {PROJECT_ID}")
    try:
        db = firestore.Client(project=PROJECT_ID)

        # Seed exercises collection
        exercises_ref = db.collection("exercises")

        initial_exercises = [
            {
                "id": "db_goblet_squat",
                "name": "Dumbbell Goblet Squat",
                "category": "legs",
                "equipment": "dumbbells",
                "form_tips": "Hold dumbbell vertically at chest level. Keep chest tall, hinge hips back, and keep knees tracking over toes.",
                "safety_note": "Keeps weight centered. Low shoulder joint strain.",
                "difficulty": "beginner",
            },
            {
                "id": "db_neutral_floor_press",
                "name": "Neutral-Grip Dumbbell Floor Press",
                "category": "chest",
                "equipment": "dumbbells",
                "form_tips": "Lie flat on floor with knees bent. Hold dumbbells with palms facing each other, lower elbows until triceps touch floor.",
                "safety_note": "Limits shoulder extension at bottom. Highly recommended for mild shoulder impingement.",
                "difficulty": "beginner",
            },
            {
                "id": "db_bentover_row",
                "name": "Supported One-Arm Dumbbell Row",
                "category": "back",
                "equipment": "dumbbells",
                "form_tips": "Support opposite hand on bench. Pull dumbbell smoothly towards hip crease, squeezing shoulder blade.",
                "safety_note": "Engage core to protect lower back. Minimal strain on shoulder joint.",
                "difficulty": "intermediate",
            },
            {
                "id": "scapular_lateral_raise",
                "name": "Scapular-Plane DB Lateral Raise",
                "category": "shoulders",
                "equipment": "dumbbells",
                "form_tips": "Raise light dumbbells ~30 degrees in front of torso rather than directly to sides.",
                "safety_note": "Reduces subacromial impingement. Use light weight and stop if acute pain occurs.",
                "difficulty": "intermediate",
            },
            {
                "id": "db_hammer_curl",
                "name": "Dumbbell Hammer Curl",
                "category": "arms",
                "equipment": "dumbbells",
                "form_tips": "Palms face each other throughout movement. Keep upper arms stationary.",
                "safety_note": "Neutral grip is gentle on biceps tendon and shoulder attachment.",
                "difficulty": "beginner",
            },
        ]

        for ex in initial_exercises:
            doc_id = ex["id"]
            doc_data = {k: v for k, v in ex.items() if k != "id"}
            exercises_ref.document(doc_id).set(doc_data)
            print(f"Seeded exercise: {ex['name']} ({doc_id})")

        # Seed initial user profile / preferences
        user_ref = db.collection("user_profiles").document("default_user")
        user_data = {
            "user_id": "default_user",
            "goals": ["hypertrophy", "strength"],
            "experience": "intermediate",
            "equipment": ["dumbbells", "bench", "bodyweight"],
            "injury_notes": "Mild left shoulder impingement - avoid heavy overhead press",
            "workout_days_per_week": 4,
        }
        user_ref.set(user_data)
        print("Seeded user profile: default_user")

        print("Firestore seeding complete!")
    except Exception as e:
        print(f"Error seeding Firestore: {e}", file=sys.stderr)
        raise e


if __name__ == "__main__":
    seed_database()
