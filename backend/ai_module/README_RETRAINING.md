# ML Model Retraining from Student Data

## Overview

The system can now **learn from real student complaints** to improve accuracy over time!

---

## How It Works

### 1. **Students Submit Complaints**
```
Student writes: "a student fight with me"
   ↓
AI predicts: "Administrative Issues" (maybe wrong)
   ↓
Saved to database with ai_category
```

### 2. **Admin Reviews & Corrects**
```
Admin sees complaint in Admin Panel
   ↓
Notices AI predicted wrong category
   ↓
Changes category to "Harassment"
   ↓
Saved with manual category field
```

### 3. **Retrain Model**
```
Run retraining script
   ↓
Loads all complaints from database
   ↓
Prioritizes admin-corrected categories
   ↓
Combines with base training data
   ↓
Trains improved model
   ↓
Model now knows "fight" → Harassment
```

---

## Commands

### **Retrain with database + base data (RECOMMENDED)**
```bash
docker exec cms_backend python /app/ai_module/retrain_from_data.py
```

### **Retrain with database complaints only**
```bash
docker exec cms_backend python /app/ai_module/retrain_from_data.py --db-only
```

### **Retrain with base data only**
```bash
docker exec cms_backend python /app/ai_module/retrain_from_data.py --base-only
```

### **After retraining, restart backend**
```bash
docker restart cms_backend
```

---

## Data Priority

The retraining script prioritizes data in this order:

1. **Manual Category** (admin corrected) - **HIGHEST PRIORITY**
2. **AI Category** (if no manual correction)
3. Base training data (always included unless --db-only)

---

## When to Retrain

### **Retrain the model when:**
- ✅ You have 20+ new complaints in the database
- ✅ Admin has corrected several AI predictions
- ✅ You notice recurring misclassifications
- ✅ New patterns emerge (e.g., "fight" wasn't in training data)
- ✅ Weekly/Monthly as part of maintenance

### **Don't retrain if:**
- ❌ Less than 10 complaints in database
- ❌ No admin corrections made
- ❌ Model is already performing well

---

## Example Workflow

### **Scenario: AI doesn't understand "fight" means harassment**

**Step 1: Student submits**
```
Description: "a student in my campus fight with me"
AI predicts: Administrative Issues ❌ WRONG
```

**Step 2: Admin corrects**
```
Admin panel → Edit complaint → Change category to "Harassment" → Save
```

**Step 3: Retrain**
```bash
docker exec cms_backend python /app/ai_module/retrain_from_data.py
```

Output:
```
✓ Loaded 328 base training examples
✓ Loaded 5 real complaints from database  
✓ Total: 333 examples

Training...
MODEL ACCURACY: 72%  (improved!)

✓ Model saved
```

**Step 4: Restart**
```bash
docker restart cms_backend
```

**Step 5: Test**
```
New student writes: "student fighting me"
AI now predicts: Harassment ✅ CORRECT!
```

---

## Monitoring Model Performance

### **Check how many complaints you have:**
```bash
docker exec cms_backend python manage.py shell -c \
  "from complaints.models import Complaint; \
   print(f'Total complaints: {Complaint.objects.count()}'); \
   print(f'With category: {Complaint.objects.filter(category__isnull=False).count()}'); \
   print(f'With AI category only: {Complaint.objects.filter(category__isnull=True, ai_category__isnull=False).count()}')"
```

### **View category distribution:**
```bash
docker exec cms_backend python manage.py shell -c \
  "from complaints.models import Complaint; \
   from collections import Counter; \
   cats = [c.category.name if c.category else c.ai_category for c in Complaint.objects.all() if c.category or c.ai_category]; \
   print(Counter(cats))"
```

---

## Best Practices

### ✅ **DO:**
- Retrain regularly (weekly/monthly)
- Keep base training data included
- Correct obvious AI mistakes
- Wait until you have 20+ complaints

### ❌ **DON'T:**
- Retrain with less than 10 complaints
- Remove base training data unless you have 100+ real complaints
- Expect 100% accuracy immediately
- Retrain too frequently (wait for more data)

---

## Accuracy Expectations

| Database Complaints | Expected Accuracy | Recommendation |
|---------------------|-------------------|----------------|
| 0-10 | 65-70% | Use base model |
| 10-50 | 70-75% | Start retraining |
| 50-100 | 75-80% | Good improvement |
| 100-500 | 80-85% | Excellent |
| 500+ | 85-90% | Near-perfect |

---

## Troubleshooting

### **Problem: Accuracy decreased after retraining**
**Solution:** Not enough real data. Retrain with base data included:
```bash
docker exec cms_backend python /app/ai_module/retrain_from_data.py
```

### **Problem: Model not improving**
**Reasons:**
- Not enough variety in complaints
- Categories not being corrected by admin
- All complaints in one category

**Solution:** Collect more diverse complaints and ensure admin reviews them

### **Problem: "Not enough data to train" error**
**Solution:** You have less than 20 total examples. Wait for more complaints or keep base data:
```bash
docker exec cms_backend python /app/ai_module/retrain_from_data.py
# (default includes base data)
```

---

## Summary

🎓 **The system learns from student perspective!**
- Students write naturally
- Admin corrects mistakes  
- Model learns from corrections
- Accuracy improves over time

This creates a **self-improving system** that gets better the more it's used! 🚀
