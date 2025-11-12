#!/usr/bin/env python
"""
Train a complaint category classifier using sample data.
This creates the ML model files needed for AI-based categorization.
"""

import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
from joblib import dump

# Sample training data: (complaint_text, category)
TRAINING_DATA = [
    # Academic Issues (40 examples)
    ("Professor not responding to emails for two weeks", "Academic Issues"),
    ("Exam schedule conflicts with another course exam", "Academic Issues"),
    ("Assignment deadline is too short only 2 days given", "Academic Issues"),
    ("Course material not uploaded on portal", "Academic Issues"),
    ("Need extra classes for difficult subject", "Academic Issues"),
    ("Grading seems unfair compared to other sections", "Academic Issues"),
    ("Professor absent frequently without notice", "Academic Issues"),
    ("Lab sessions not conducted regularly", "Academic Issues"),
    ("Cannot understand professor's teaching method", "Academic Issues"),
    ("Need clarification on course syllabus", "Academic Issues"),
    ("Midterm exam paper was too difficult", "Academic Issues"),
    ("Want to change my major but no guidance", "Academic Issues"),
    ("Academic advisor not available during office hours", "Academic Issues"),
    ("Need permission to take extra credits", "Academic Issues"),
    ("Course prerequisite requirements unclear", "Academic Issues"),
    ("Want to appeal my grade in mathematics", "Academic Issues"),
    ("Laboratory equipment not sufficient for practical", "Academic Issues"),
    ("Teaching assistant not helpful during doubt sessions", "Academic Issues"),
    ("Need extension for final project submission", "Academic Issues"),
    ("Lecture timings clash with another important course", "Academic Issues"),
    ("Professor does not answer questions in class", "Academic Issues"),
    ("Need study materials for upcoming examination", "Academic Issues"),
    ("Course load is too heavy this semester", "Academic Issues"),
    ("Want to drop a course after deadline", "Academic Issues"),
    ("Need recommendation letter for internship", "Academic Issues"),
    ("Practical marks not updated in system", "Academic Issues"),
    ("Want to register for summer courses", "Academic Issues"),
    ("Need help selecting elective subjects", "Academic Issues"),
    ("Assignment instructions are confusing and unclear", "Academic Issues"),
    ("Quiz was conducted without prior notice", "Academic Issues"),
    ("Need study group for preparing exams", "Academic Issues"),
    ("Professor uses outdated teaching materials", "Academic Issues"),
    ("Want academic transcript for scholarship application", "Academic Issues"),
    ("Need approval for research project topic", "Academic Issues"),
    ("Laboratory report submission guidelines not clear", "Academic Issues"),
    ("Attendance system showing wrong records", "Academic Issues"),
    ("Need makeup exam due to medical emergency", "Academic Issues"),
    ("Course content does not match syllabus given", "Academic Issues"),
    ("Want to audit a course from another department", "Academic Issues"),
    ("Need academic probation appeal hearing", "Academic Issues"),

    # Facility Problems (60 examples - improved with more distinctive keywords)
    ("Classroom AC not working it is too hot", "Facility Problems"),
    ("Broken chairs in lecture hall need replacement", "Facility Problems"),
    ("Projector in room 201 is not functioning", "Facility Problems"),
    ("Washroom facilities very dirty and unhygienic", "Facility Problems"),
    ("Water cooler on third floor not working", "Facility Problems"),
    ("Classroom projector display blurry", "Facility Problems"),
    ("Lecture hall microphone not working properly", "Facility Problems"),
    ("Classroom whiteboard damaged and cannot write", "Facility Problems"),
    ("Laboratory equipment broken needs immediate fixing", "Facility Problems"),
    ("Building infrastructure falling apart dangerous", "Facility Problems"),
    ("Campus road potholes causing accidents", "Facility Problems"),
    ("Auditorium seats broken uncomfortable", "Facility Problems"),
    ("Cafeteria tables wobbling need repair", "Facility Problems"),
    ("Gym equipment rusty and unsafe to use", "Facility Problems"),
    ("Parking lot barrier not working properly", "Facility Problems"),
    ("Campus street lights not illuminating properly", "Facility Problems"),
    ("Building paint peeling off walls look bad", "Facility Problems"),
    ("Classroom door handle broken cannot close", "Facility Problems"),
    ("Laboratory fume hood not functioning", "Facility Problems"),
    ("Sports field grass not maintained muddy", "Facility Problems"),
    ("Parking space insufficient for students", "Facility Problems"),
    ("Lights flickering in the library reading room", "Facility Problems"),
    ("Elevator frequently breaks down need maintenance", "Facility Problems"),
    ("Classroom windows broken letting rain inside", "Facility Problems"),
    ("No drinking water facility near sports ground", "Facility Problems"),
    ("Ceiling fan making loud noise disturbing class", "Facility Problems"),
    ("Classroom door lock is broken security issue", "Facility Problems"),
    ("Blackboard eraser and chalk not provided", "Facility Problems"),
    ("Benches in cafeteria need repair very old", "Facility Problems"),
    ("Air quality poor in basement classrooms", "Facility Problems"),
    ("Leaking pipe in second floor corridor", "Facility Problems"),
    ("Staircase railing loose and dangerous", "Facility Problems"),
    ("Campus roads full of potholes need fixing", "Facility Problems"),
    ("Broken glass in main entrance door", "Facility Problems"),
    ("Insufficient lighting in parking lot at night", "Facility Problems"),
    ("Auditorium sound system not working properly", "Facility Problems"),
    ("Classroom whiteboard markers dried up", "Facility Problems"),
    ("Dustbins overflowing in campus grounds", "Facility Problems"),
    ("Main gate opening hours inconvenient", "Facility Problems"),
    ("Building plaster falling off from walls", "Facility Problems"),
    ("Sports equipment in bad condition needs replacement", "Facility Problems"),
    ("Laboratory sinks clogged and drainage problem", "Facility Problems"),
    ("Campus garden not maintained properly", "Facility Problems"),
    ("Fire extinguishers expired need replacement", "Facility Problems"),
    ("No ramps for wheelchair accessibility", "Facility Problems"),
    ("Classroom ventilation very poor and stuffy", "Facility Problems"),
    ("Broken tiles in corridor pose safety risk", "Facility Problems"),
    ("Insufficient seating in waiting areas", "Facility Problems"),
    ("Water leakage from roof during rain", "Facility Problems"),
    ("Pest control needed in old building", "Facility Problems"),
    ("Electrical switches not working in lab", "Facility Problems"),
    ("No proper waste segregation bins", "Facility Problems"),
    ("Canteen seating area too small and crowded", "Facility Problems"),
    ("Playground equipment rusty and unsafe", "Facility Problems"),
    ("Building entrance door difficult to open", "Facility Problems"),

    # Harassment (35 examples)
    ("Being bullied by seniors constantly", "Harassment"),
    ("Classmate making inappropriate comments", "Harassment"),
    ("Experiencing gender discrimination in group", "Harassment"),
    ("Professor showing favoritism towards some students", "Harassment"),
    ("Facing racial remarks from classmates", "Harassment"),
    ("Senior students ragging freshers in hostel", "Harassment"),
    ("Colleague making me uncomfortable with behavior", "Harassment"),
    ("Receiving threatening messages from unknown person", "Harassment"),
    ("Being excluded from group activities intentionally", "Harassment"),
    ("Staff member using offensive language", "Harassment"),
    ("Experiencing cyberbullying on social media", "Harassment"),
    ("Classmate spreading false rumors about me", "Harassment"),
    ("Facing caste-based discrimination", "Harassment"),
    ("Someone stalking me on campus", "Harassment"),
    ("Peer pressuring me to do inappropriate things", "Harassment"),
    ("Being mocked for my appearance regularly", "Harassment"),
    ("Receiving unwanted attention making me uncomfortable", "Harassment"),
    ("Professor making inappropriate jokes in class", "Harassment"),
    ("Experiencing religious discrimination", "Harassment"),
    ("Group members not including me in project work", "Harassment"),
    ("Someone taking my photos without permission", "Harassment"),
    ("Facing constant criticism and humiliation", "Harassment"),
    ("Being threatened for reporting an incident", "Harassment"),
    ("Experiencing verbal abuse from seniors", "Harassment"),
    ("Colleague making unwelcome advances", "Harassment"),
    ("Being discriminated due to disability", "Harassment"),
    ("Facing retaliation for speaking up", "Harassment"),
    ("Someone sharing my private information", "Harassment"),
    ("Experiencing body shaming regularly", "Harassment"),
    ("Being isolated and ignored by entire group", "Harassment"),
    ("Receiving hate messages in group chat", "Harassment"),
    ("Professor making personal comments inappropriately", "Harassment"),
    ("Facing discrimination based on economic background", "Harassment"),
    ("Someone making false accusations against me", "Harassment"),
    ("Experiencing workplace harassment from supervisor", "Harassment"),
    ("Student fighting with me physically", "Harassment"),
    ("Someone keeps fighting me in campus", "Harassment"),
    ("Another student picked fight with me", "Harassment"),
    ("Physical fight between students need help", "Harassment"),
    ("Classmate started fight with me today", "Harassment"),
    ("Student attacked me in corridor", "Harassment"),
    ("Physical violence from another student", "Harassment"),
    ("Got into fight with senior student", "Harassment"),
    ("Someone pushing and fighting with me", "Harassment"),
    ("Aggressive behavior and fighting from peer", "Harassment"),

    # Administrative Issues (40 examples)
    ("Need transcript urgently for job application", "Administrative Issues"),
    ("Fee payment deadline extension request", "Administrative Issues"),
    ("ID card not issued even after one month", "Administrative Issues"),
    ("Certificate verification taking too long", "Administrative Issues"),
    ("Scholarship amount not credited to account", "Administrative Issues"),
    ("Need bonafide certificate for visa application", "Administrative Issues"),
    ("Enrollment number showing incorrect details", "Administrative Issues"),
    ("Admission office not responding to queries", "Administrative Issues"),
    ("Need migration certificate for transfer", "Administrative Issues"),
    ("Fee receipt not generated after payment", "Administrative Issues"),
    ("Name spelled wrong in official documents", "Administrative Issues"),
    ("Date of birth incorrect in university records", "Administrative Issues"),
    ("Previous semester marks not updated", "Administrative Issues"),
    ("Library card not activated after registration", "Administrative Issues"),
    ("Need no objection certificate for internship", "Administrative Issues"),
    ("Course registration portal not working", "Administrative Issues"),
    ("Degree certificate collection process unclear", "Administrative Issues"),
    ("Exam hall ticket not received before exam", "Administrative Issues"),
    ("Need duplicate copy of lost marksheet", "Administrative Issues"),
    ("Parents contact information needs updating", "Administrative Issues"),
    ("Transportation pass renewal delayed", "Administrative Issues"),
    ("Need character certificate for job", "Administrative Issues"),
    ("Address change request not processed", "Administrative Issues"),
    ("Duplicate fee charged in my account", "Administrative Issues"),
    ("Scholarship application status not updated", "Administrative Issues"),
    ("Need course completion certificate", "Administrative Issues"),
    ("Examination form submission issue", "Administrative Issues"),
    ("Hostel admission confirmation pending", "Administrative Issues"),
    ("Fee structure information not clear", "Administrative Issues"),
    ("Need provisional certificate immediately", "Administrative Issues"),
    ("Student portal login credentials not working", "Administrative Issues"),
    ("Refund process taking too much time", "Administrative Issues"),
    ("Need attendance certificate for bank loan", "Administrative Issues"),
    ("Document verification counter always closed", "Administrative Issues"),
    ("Online application form not submitting", "Administrative Issues"),
    ("Need consolidated marksheet of all semesters", "Administrative Issues"),
    ("Payment gateway failing during fee submission", "Administrative Issues"),
    ("Need verification letter for passport", "Administrative Issues"),
    ("Registration number not showing in system", "Administrative Issues"),
    ("Administrative office timings very inconvenient", "Administrative Issues"),

    # IT/Technical Problems (60 examples - improved with more tech keywords)
    ("WiFi not working in computer lab", "IT/Technical Problems"),
    ("Cannot login to student portal showing error", "IT/Technical Problems"),
    ("Lab computers very slow and hanging", "IT/Technical Problems"),
    ("Printer not working in library", "IT/Technical Problems"),
    ("Campus network keeps disconnecting", "IT/Technical Problems"),
    ("Cannot access online learning platform", "IT/Technical Problems"),
    ("Password reset link not working", "IT/Technical Problems"),
    ("Email not receiving important notifications", "IT/Technical Problems"),
    ("Software required for course not installed", "IT/Technical Problems"),
    ("Internet speed extremely slow cannot work", "IT/Technical Problems"),
    ("Computer laboratory AC not cooling systems overheating", "IT/Technical Problems"),
    ("Digital library access credentials not working", "IT/Technical Problems"),
    ("Antivirus not updated on lab computers", "IT/Technical Problems"),
    ("Cannot upload assignment file size limit issue", "IT/Technical Problems"),
    ("Projector not connecting to laptop in class", "IT/Technical Problems"),
    ("Online exam portal crashed during test", "IT/Technical Problems"),
    ("Campus app not working on my phone", "IT/Technical Problems"),
    ("Keyboard and mouse not working in lab", "IT/Technical Problems"),
    ("Cannot download course materials from portal", "IT/Technical Problems"),
    ("Video conferencing software not installed", "IT/Technical Problems"),
    ("Computer virus detected need IT support", "IT/Technical Problems"),
    ("Headphones not working in language lab", "IT/Technical Problems"),
    ("Scanner not functioning in admin office", "IT/Technical Problems"),
    ("Network printer showing offline status", "IT/Technical Problems"),
    ("Firewall blocking access to required websites", "IT/Technical Problems"),
    ("Biometric attendance system not working", "IT/Technical Problems"),
    ("Smart board in classroom not responding", "IT/Technical Problems"),
    ("Cannot access VPN for remote learning", "IT/Technical Problems"),
    ("Lab software license expired need renewal", "IT/Technical Problems"),
    ("Audio not working in computer lab", "IT/Technical Problems"),
    ("File sharing server down cannot access", "IT/Technical Problems"),
    ("Browser compatibility issue with portal", "IT/Technical Problems"),
    ("Need admin rights to install required software", "IT/Technical Problems"),
    ("USB ports not working on lab computers", "IT/Technical Problems"),
    ("WiFi password change notification not received", "IT/Technical Problems"),
    ("Computer screen display problem blur and lines", "IT/Technical Problems"),
    ("Operating system needs update on lab machines", "IT/Technical Problems"),
    ("Programming IDE not working properly", "IT/Technical Problems"),
    ("Cannot connect personal device to campus network", "IT/Technical Problems"),
    ("Technical support helpdesk not responding", "IT/Technical Problems"),
    ("Software crash losing my work frequently", "IT/Technical Problems"),
    ("Computer won't boot up showing blue screen", "IT/Technical Problems"),
    ("Network connection drops every few minutes", "IT/Technical Problems"),
    ("Email server down cannot send messages", "IT/Technical Problems"),
    ("Database access error in student portal", "IT/Technical Problems"),
    ("Mobile app crashes on opening", "IT/Technical Problems"),
    ("System error when uploading documents", "IT/Technical Problems"),
    ("Browser keeps freezing on portal pages", "IT/Technical Problems"),
    ("Cannot install required programming software", "IT/Technical Problems"),
    ("Server timeout when accessing resources", "IT/Technical Problems"),
    ("Login credentials expired need reset", "IT/Technical Problems"),
    ("Digital certificate not loading properly", "IT/Technical Problems"),
    ("Cloud storage sync not working", "IT/Technical Problems"),
    ("Video streaming buffering in online class", "IT/Technical Problems"),
    ("API integration failing in project", "IT/Technical Problems"),
    ("Code editor not highlighting syntax", "IT/Technical Problems"),
    ("Debugger not working in programming lab", "IT/Technical Problems"),
    ("Version control system not accessible", "IT/Technical Problems"),
    ("Compiler showing errors for correct code", "IT/Technical Problems"),

    # Hostel Issues (40 examples)
    ("Hostel room AC not working for three days", "Hostel Issues"),
    ("Roommate conflict need room change", "Hostel Issues"),
    ("Water supply problem in hostel morning time", "Hostel Issues"),
    ("Hostel food quality very poor and unhygienic", "Hostel Issues"),
    ("Room cleaning not done regularly by staff", "Hostel Issues"),
    ("Electricity frequent power cuts at night", "Hostel Issues"),
    ("Hostel warden not available for complaints", "Hostel Issues"),
    ("Noise from neighboring room disturbing sleep", "Hostel Issues"),
    ("Hot water not available in winter season", "Hostel Issues"),
    ("Hostel curfew timing too strict and early", "Hostel Issues"),
    ("Bedbugs problem in hostel room", "Hostel Issues"),
    ("Hostel fees too high compared to facilities", "Hostel Issues"),
    ("Security guard misbehaving with students", "Hostel Issues"),
    ("Laundry facility not working properly", "Hostel Issues"),
    ("Room door lock broken security concern", "Hostel Issues"),
    ("Mess food timing inconvenient for classes", "Hostel Issues"),
    ("WiFi not reaching my hostel room", "Hostel Issues"),
    ("Ceiling fan not working in room", "Hostel Issues"),
    ("Bathroom drainage blocked and smelly", "Hostel Issues"),
    ("Insufficient lighting in hostel corridors", "Hostel Issues"),
    ("Cupboard lock damaged need replacement", "Hostel Issues"),
    ("Common room TV not working for weeks", "Hostel Issues"),
    ("Study room always occupied cannot study", "Hostel Issues"),
    ("Hostel visitor policy too restrictive", "Hostel Issues"),
    ("Mattress very old and uncomfortable", "Hostel Issues"),
    ("Garbage disposal irregular and unhygienic", "Hostel Issues"),
    ("Hostel gate closes too early at night", "Hostel Issues"),
    ("Need guest room for parent visit", "Hostel Issues"),
    ("Window panes broken in my room", "Hostel Issues"),
    ("No proper ventilation in hostel room", "Hostel Issues"),
    ("Hostel kitchen not available for students", "Hostel Issues"),
    ("Drinking water filter not working", "Hostel Issues"),
    ("Hostel maintenance staff not responsive", "Hostel Issues"),
    ("Room allocation unfair process", "Hostel Issues"),
    ("Pest control required urgently in building", "Hostel Issues"),
    ("Switchboard not working multiple sockets dead", "Hostel Issues"),
    ("Hostel notice board information outdated", "Hostel Issues"),
    ("Need AC temperature control in my room", "Hostel Issues"),
    ("Bathroom fixtures broken need repair", "Hostel Issues"),
    ("Hostel readmission process very complicated", "Hostel Issues"),
    # Common misspellings for better typo tolerance
    ("Hostal room AC not working", "Hostel Issues"),
    ("Hostl wifi problem", "Hostel Issues"),
    ("Professer not responding emails", "Academic Issues"),
    ("Proffesor absent frequently", "Academic Issues"),
    ("Libarary closes early weekends", "Library Issues"),
    ("Libary book not available", "Library Issues"),
    ("Facillity broken needs repair", "Facility Problems"),
    ("Clasroom projector not working", "Facility Problems"),
    ("Admininstration office slow process", "Administrative Issues"),
    ("Administation not responding", "Administrative Issues"),
    ("Wifi not wrking in room", "IT/Technical Problems"),
    ("Compter lab systems slow", "IT/Technical Problems"),
    ("Harasment by senior students", "Harassment"),
    ("Bulying in class constantly", "Harassment"),

    # Library Issues (35 examples)
    ("Need more study space in library always full", "Library Issues"),
    ("Book not available need to order urgently", "Library Issues"),
    ("Library opening hours too short", "Library Issues"),
    ("Borrowed book lost need to resolve", "Library Issues"),
    ("Reference section books outdated old editions", "Library Issues"),
    ("Librarian rude and not helpful", "Library Issues"),
    ("Cannot renew book online system not working", "Library Issues"),
    ("Reading room too noisy cannot concentrate", "Library Issues"),
    ("Book return date penalty too high", "Library Issues"),
    ("Need digital access to international journals", "Library Issues"),
    ("Air conditioning not working in library", "Library Issues"),
    ("Photocopier machine not working since days", "Library Issues"),
    ("Library computer for catalog search not working", "Library Issues"),
    ("Insufficient power sockets for laptop charging", "Library Issues"),
    ("Book damaged but penalty charged to me", "Library Issues"),
    ("Library card activation taking too long", "Library Issues"),
    ("Group study room booking system not fair", "Library Issues"),
    ("Need more copies of popular textbooks", "Library Issues"),
    ("Library staff not helping in finding books", "Library Issues"),
    ("Database subscription expired cannot access papers", "Library Issues"),
    ("Lighting insufficient in reading area", "Library Issues"),
    ("Chairs very uncomfortable for long study", "Library Issues"),
    ("Library closes too early on weekends", "Library Issues"),
    ("Cannot reserve book online system broken", "Library Issues"),
    ("Lost book fine calculation seems wrong", "Library Issues"),
    ("Need access to thesis repository", "Library Issues"),
    ("Library temperature too cold in summer", "Library Issues"),
    ("Printer in library not working for printing", "Library Issues"),
    ("Book classification system confusing", "Library Issues"),
    ("Magazine section not updated regularly", "Library Issues"),
    ("Silent zone not maintained people talking", "Library Issues"),
    ("Need more e-books in library collection", "Library Issues"),
    ("Library bag checking process too strict", "Library Issues"),
    ("Water fountain near library not working", "Library Issues"),
    ("Book borrowing limit too low for research", "Library Issues"),
]


def train_and_save_model():
    """Train the complaint classifier and save model files."""
    
    print("=" * 60)
    print("Training Complaint Category Classifier")
    print("=" * 60)
    
    # Separate texts and labels
    texts = [item[0] for item in TRAINING_DATA]
    labels = [item[1] for item in TRAINING_DATA]
    
    print(f"\n✓ Loaded {len(texts)} training examples")
    print(f"✓ Categories: {len(set(labels))}")
    
    # Count examples per category
    from collections import Counter
    category_counts = Counter(labels)
    print("\nCategory distribution:")
    for cat, count in sorted(category_counts.items()):
        print(f"  - {cat}: {count} examples")
    
    # Split data for training and testing
    X_train, X_test, y_train, y_test = train_test_split(
        texts, labels, test_size=0.2, random_state=42, stratify=labels
    )
    
    print(f"\n✓ Training set: {len(X_train)} examples")
    print(f"✓ Test set: {len(X_test)} examples")
    
    # Create TF-IDF vectorizer
    print("\n[1/3] Creating TF-IDF vectorizer...")
    vectorizer = TfidfVectorizer(
        max_features=8000,
        ngram_range=(1, 3),  # Use unigrams, bigrams, and trigrams
        analyzer='char',  # Character-level n-grams for typo tolerance
        min_df=2,
        max_df=0.85,  # Ignore terms that appear in >85% of documents
        sublinear_tf=True,  # Use logarithmic term frequency
        lowercase=True,
        strip_accents='unicode'
    )
    
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    print(f"✓ Vectorizer created with {len(vectorizer.vocabulary_)} features")
    
    # Train Logistic Regression model
    print("\n[2/3] Training Logistic Regression classifier...")
    model = LogisticRegression(
        max_iter=2000,
        multi_class='multinomial',
        random_state=42,
        C=10.0,  # Higher regularization strength for better generalization
        solver='lbfgs',
        class_weight='balanced'  # Handle class imbalance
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
    
    # Test with example predictions
    print("\n" + "="*60)
    print("Testing with example predictions:")
    print("="*60)
    
    test_examples = [
        "WiFi not working in my hostel room",
        "Professor not responding to my emails",
        "The classroom projector is broken",
        "Need my transcript urgently for job",
        "Someone is bullying me in class",
        "Library closes too early on weekends",
        "Cannot login to student portal"
    ]
    
    for example in test_examples:
        vec_example = vectorizer.transform([example])
        prediction = model.predict(vec_example)[0]
        probabilities = model.predict_proba(vec_example)[0]
        confidence = max(probabilities) * 100
        print(f"\nText: '{example}'")
        print(f"  → Predicted: {prediction} (confidence: {confidence:.1f}%)")
    
    print("\n" + "="*60)
    print("✅ Model training completed successfully!")
    print("="*60)
    print("\nNext steps:")
    print("1. Model files are saved in ai_module/model/")
    print("2. Restart the backend to load the new model")
    print("3. Test AI classification in the complaint form")
    

if __name__ == "__main__":
    train_and_save_model()
