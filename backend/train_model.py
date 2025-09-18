import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler, OneHotEncoder
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import classification_report, confusion_matrix
import joblib
import os

# Create directories for models and data
os.makedirs('models', exist_ok=True)
os.makedirs('data', exist_ok=True)

# Enhanced sample data generation with more realistic patterns
def generate_sample_data(n_samples=2000):
    np.random.seed(42)

    # Define majors and their mappings
    majors = ['Computer Science', 'Engineering', 'Business', 'Arts', 'Science', 'Mathematics', 'Psychology', 'Medicine', 'Law', 'Education']
    major_weights = [0.15, 0.12, 0.15, 0.08, 0.10, 0.08, 0.07, 0.08, 0.07, 0.10]

    # Generate more realistic data distributions
    data = {
        'percentage': np.random.beta(7, 2, n_samples) * 30 + 70,  # More realistic percentage distribution (70-100%)
        'openness': np.random.beta(2, 2, n_samples),
        'conscientiousness': np.random.beta(3, 2, n_samples),
        'extraversion': np.random.beta(2, 2, n_samples),
        'agreeableness': np.random.beta(3, 2, n_samples),
        'neuroticism': np.random.beta(2, 3, n_samples),
        'major': np.random.choice(majors, n_samples, p=major_weights),
        'graduation_year': np.random.choice(range(2020, 2026), n_samples),
        'internship_experience': np.random.choice([0, 1, 2, 3], n_samples, p=[0.3, 0.4, 0.2, 0.1]),
        'leadership_experience': np.random.beta(2, 5, n_samples),
        'technical_skills_score': np.random.beta(2, 2, n_samples),
        'communication_skills_score': np.random.beta(3, 2, n_samples)
    }

    df = pd.DataFrame(data)

    # Enhanced career path assignment with more sophisticated rules
    career_paths = []

    for _, row in df.iterrows():
        career = assign_career_path(row)
        career_paths.append(career)

    df['career_path'] = career_paths
    return df

def assign_career_path(row):
    """Assign career path based on sophisticated rules"""
    percentage = row['percentage']
    major = row['major']
    openness = row['openness']
    conscientiousness = row['conscientiousness']
    extraversion = row['extraversion']
    agreeableness = row['agreeableness']
    neuroticism = row['neuroticism']
    internships = row['internship_experience']
    leadership = row['leadership_experience']
    technical = row['technical_skills_score']
    communication = row['communication_skills_score']

    # Calculate composite scores
    tech_aptitude = (technical * 0.4 + conscientiousness * 0.3 + (1-neuroticism) * 0.3)
    business_aptitude = (communication * 0.4 + extraversion * 0.3 + leadership * 0.3)
    creative_aptitude = (openness * 0.5 + technical * 0.3 + (1-conscientiousness) * 0.2)
    analytical_aptitude = (conscientiousness * 0.4 + technical * 0.4 + openness * 0.2)

    # Career assignment logic
    if major == 'Computer Science':
        if tech_aptitude >= 0.7 and percentage >= 87.5:  # 3.5 GPA equivalent
            return 'Senior Software Engineer'
        elif tech_aptitude >= 0.6 and analytical_aptitude >= 0.6:
            return 'Data Scientist'
        elif tech_aptitude >= 0.5:
            return 'Software Developer'
        else:
            return 'IT Support Specialist'

    elif major == 'Engineering':
        if analytical_aptitude >= 0.7 and percentage >= 85.0:  # 3.4 GPA equivalent
            return 'Research Engineer'
        elif tech_aptitude >= 0.6 and conscientiousness >= 0.7:
            return 'Project Engineer'
        else:
            return 'Mechanical Engineer'

    elif major == 'Business':
        if business_aptitude >= 0.7 and leadership >= 0.6:
            return 'Management Consultant'
        elif analytical_aptitude >= 0.6 and tech_aptitude >= 0.5:
            return 'Business Analyst'
        elif extraversion >= 0.7:
            return 'Sales Manager'
        else:
            return 'Marketing Specialist'

    elif major == 'Arts':
        if creative_aptitude >= 0.7:
            return 'Creative Director'
        elif tech_aptitude >= 0.6 and creative_aptitude >= 0.6:
            return 'UX Designer'
        else:
            return 'Graphic Designer'

    elif major == 'Science':
        if analytical_aptitude >= 0.7 and percentage >= 87.5:  # 3.5 GPA equivalent
            return 'Research Scientist'
        elif tech_aptitude >= 0.6:
            return 'Data Scientist'
        else:
            return 'Laboratory Technician'

    elif major == 'Mathematics':
        if analytical_aptitude >= 0.8:
            return 'Data Scientist'
        elif tech_aptitude >= 0.6:
            return 'Quantitative Analyst'
        else:
            return 'Statistician'

    elif major == 'Psychology':
        if agreeableness >= 0.7 and communication >= 0.7:
            return 'Clinical Psychologist'
        elif business_aptitude >= 0.6:
            return 'HR Specialist'
        else:
            return 'Counselor'

    elif major == 'Medicine':
        if conscientiousness >= 0.8 and percentage >= 92.5:  # 3.7 GPA equivalent
            return 'Physician'
        elif agreeableness >= 0.7:
            return 'Nurse'
        else:
            return 'Medical Technician'

    elif major == 'Law':
        if analytical_aptitude >= 0.7 and communication >= 0.7:
            return 'Corporate Lawyer'
        elif agreeableness >= 0.7:
            return 'Public Defender'
        else:
            return 'Legal Assistant'

    elif major == 'Education':
        if agreeableness >= 0.7 and communication >= 0.6:
            return 'Teacher'
        elif leadership >= 0.7:
            return 'Education Administrator'
        else:
            return 'Teaching Assistant'

    return 'General Professional'

def preprocess_features(data):
    """Enhanced feature preprocessing with feature engineering"""
    df = data.copy()

    # Create interaction features
    df['percentage_conscientiousness'] = (df['percentage'] / 100.0) * df['conscientiousness']
    df['tech_analytical'] = df['technical_skills_score'] * df['conscientiousness']
    df['leadership_extraversion'] = df['leadership_experience'] * df['extraversion']
    df['communication_agreeableness'] = df['communication_skills_score'] * df['agreeableness']

    # Create composite scores
    df['academic_performance'] = (df['percentage'] / 100.0) * 0.7 + df['conscientiousness'] * 0.3
    df['social_skills'] = (df['extraversion'] + df['agreeableness'] + df['communication_skills_score']) / 3
    df['technical_aptitude'] = (df['technical_skills_score'] + df['conscientiousness'] + (1 - df['neuroticism'])) / 3
    df['creative_potential'] = (df['openness'] + df['technical_skills_score'] + (1 - df['conscientiousness'])) / 3

    # Encode categorical variables
    major_encoder = LabelEncoder()
    df['major_encoded'] = major_encoder.fit_transform(df['major'])

    # Drop original categorical column
    df = df.drop('major', axis=1)

    return df, major_encoder

def train_enhanced_model():
    """Train the enhanced Random Forest model with better parameters"""
    print("Generating enhanced training data...")
    data = generate_sample_data(n_samples=3000)
    data.to_csv('data/career_data.csv', index=False)

    print("Preprocessing features...")
    processed_data, major_encoder = preprocess_features(data)

    # Separate features and target
    X = processed_data.drop('career_path', axis=1)
    y = processed_data['career_path']

    print(f"Dataset shape: {X.shape}")
    print(f"Number of unique career paths: {len(y.unique())}")
    print(f"Career path distribution:\n{y.value_counts()}")

    # Encode labels
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Split data with stratification
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled, y_encoded, test_size=0.2, random_state=42, stratify=y_encoded
    )

    print("Training Random Forest model...")
    # Enhanced Random Forest with better parameters
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features='sqrt',
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    # Evaluate model
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)

    print(f"\nModel Performance:")
    print(f"Training Accuracy: {train_score:.4f}")
    print(f"Test Accuracy: {test_score:.4f}")

    # Feature importance analysis
    feature_names = X.columns.tolist()
    feature_importance = pd.DataFrame({
        'feature': feature_names,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    print(f"\nTop 10 Most Important Features:")
    print(feature_importance.head(10))

    # Cross-validation score
    cv_scores = cross_val_score(model, X_scaled, y_encoded, cv=5, scoring='accuracy')
    print(f"\nCross-validation scores: {cv_scores}")
    print(f"Mean CV accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")

    # Detailed classification report
    y_pred = model.predict(X_test)
    print(f"\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=label_encoder.classes_))

    # Save all components
    print("Saving model components...")
    joblib.dump(model, 'models/career_model.pkl')
    joblib.dump(scaler, 'models/scaler.pkl')
    joblib.dump(label_encoder, 'models/label_encoder.pkl')
    joblib.dump(major_encoder, 'models/major_encoder.pkl')

    # Save feature names for later use
    feature_importance.to_csv('models/feature_importance.csv', index=False)

    print("Enhanced model trained and saved successfully!")
    return model, scaler, label_encoder, major_encoder

if __name__ == "__main__":
    train_enhanced_model()