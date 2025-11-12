#!/usr/bin/env python
"""
Retrain the ML model using real complaints from the database.
This allows the model to learn from actual student inputs and admin corrections.
"""

import os
import sys
import django

# Setup Django
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from complaints.models import Complaint, Category
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from joblib import dump
from collections import Counter


def get_training_data_from_database():
    """Extract training data from database complaints."""
    training_data = []
    
    # Get all complaints that have a category assigned
    # Priority: manual category > AI category
    complaints = Complaint.objects.all()
    
    for complaint in complaints:
        text = complaint.description
        
        # Determine the correct category
        if complaint.category:
            # Manual category (admin corrected) - highest priority
            category = complaint.category.name
        elif complaint.ai_category:
            # AI-predicted category
            category = complaint.ai_category
        else:
            # Skip if no category
            continue
        
        if text and category:
            training_data.append((text, category))
    
    return training_data


def load_base_training_data():
    """Load the base training data from the original training file."""
    from train_model import TRAINING_DATA
    return TRAINING_DATA


def retrain_model(use_db_data=True, use_base_data=True):
    """
    Retrain the model using database complaints and/or base training data.
    
    Args:
        use_db_data: Include real complaints from database
        use_base_data: Include original training examples
    """
    print("=" * 60)
    print("Retraining Model from Real Data")
    print("=" * 60)
    
    all_training_data = []
    
    # Load base training data
    if use_base_data:
        base_data = load_base_training_data()
        all_training_data.extend(base_data)
        print(f"\n✓ Loaded {len(base_data)} base training examples")
    
    # Load database data
    if use_db_data:
        db_data = get_training_data_from_database()
        all_training_data.extend(db_data)
        print(f"✓ Loaded {len(db_data)} real complaints from database")
    
    if len(all_training_data) < 50:
        print(f"\n⚠️  Warning: Only {len(all_training_data)} training examples.")
        print("   Need at least 50 examples for good model performance.")
        print("   Consider keeping base training data or collecting more complaints.")
        if len(all_training_data) < 20:
            print("\n❌ Not enough data to train. Aborting.")
            return False
    
    # Separate texts and labels
    texts = [item[0] for item in all_training_data]
    labels = [item[1] for item in all_training_data]
    
    print(f"\n✓ Total training examples: {len(texts)}")
    print(f"✓ Unique categories: {len(set(labels))}")
    
    # Count examples per category
    category_counts = Counter(labels)
    print("\nCategory distribution:")
    for cat, count in sorted(category_counts.items()):
        print(f"  - {cat}: {count} examples")
    
    # Check for imbalanced categories
    min_examples = min(category_counts.values())
    if min_examples < 5:
        print(f"\n⚠️  Warning: Some categories have very few examples (minimum: {min_examples})")
        print("   Model may not perform well for these categories.")
    
    # Split data for training and testing
    if len(texts) < 30:
        test_size = 0.2
    else:
        test_size = 0.2
    
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=test_size, random_state=42, stratify=labels
    )
    
    print(f"\n✓ Training set: {len(X_train)} examples")
    print(f"✓ Test set: {len(X_test)} examples")
    
    # Create TF-IDF vectorizer
    print("\n[1/3] Creating TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 3),
        analyzer='char',
        min_df=2,
        max_df=0.85,
        sublinear_tf=True,
        lowercase=True,
        strip_accents='unicode'
    )
    
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    print(f"✓ Vectorizer created with {len(vectorizer.vocabulary_)} features")
    
    # Train model
    print("\n[2/3] Training Logistic Regression classifier...")
    model = LogisticRegression(
        max_iter=2000,
        multi_class='multinomial',
        random_state=42,
        C=10.0,
        solver='lbfgs',
        class_weight='balanced'
    )
    model.fit(X_train_vec, y_train)
    print("✓ Model training completed")
    
    # Evaluate model
    print("\n[3/3] Evaluating model performance...")
    y_pred = model.predict(X_test_vec)
    accuracy = accuracy_score(y_test, y_pred)
    
    print(f"\n{'='*60}")
    print(f"MODEL ACCURACY: {accuracy:.2%}")
    print(f"{'='*60}\n")
    
    print("Detailed Classification Report:")
    print(classification_report(y_test, y_pred))
    
    # Save model files
    model_dir = os.path.join(os.path.dirname(__file__), "model")
    os.makedirs(model_dir, exist_ok=True)
    
    vec_path = os.path.join(model_dir, "category_vectorizer.joblib")
    model_path = os.path.join(model_dir, "category_model.joblib")
    
    print(f"\nSaving model files to: {model_dir}")
    dump(vectorizer, vec_path)
    print(f"✓ Saved vectorizer: {vec_path}")
    dump(model, model_path)
    print(f"✓ Saved model: {model_path}")
    
    # Test with examples
    print("\n" + "="*60)
    print("Testing with example predictions:")
    print("="*60)
    
    test_examples = [
        "WiFi not working in my hostel room",
        "Professor not responding to my emails",
        "Student fighting with me in campus",
        "Library closes too early",
        "Need transcript for job application"
    ]
    
    for example in test_examples:
        vec_example = vectorizer.transform([example])
        prediction = model.predict(vec_example)[0]
        probabilities = model.predict_proba(vec_example)[0]
        confidence = max(probabilities) * 100
        print(f"\nText: '{example}'")
        print(f"  → Predicted: {prediction} (confidence: {confidence:.1f}%)")
    
    print("\n" + "="*60)
    print("✅ Model retraining completed successfully!")
    print("="*60)
    print("\nThe model has learned from real student complaints!")
    print("Admin-corrected categories take priority over AI predictions.")
    print("\nNext steps:")
    print("1. Model files are updated in ai_module/model/")
    print("2. Restart the backend to load the improved model")
    print("3. The model will continue improving as more complaints are submitted")
    
    return True


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Retrain ML model from database')
    parser.add_argument('--db-only', action='store_true', 
                       help='Use only database complaints (no base training data)')
    parser.add_argument('--base-only', action='store_true',
                       help='Use only base training data (no database complaints)')
    
    args = parser.parse_args()
    
    use_db = not args.base_only
    use_base = not args.db_only
    
    retrain_model(use_db_data=use_db, use_base_data=use_base)
