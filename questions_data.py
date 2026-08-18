"""
questions_data.py
------------------
Seed data for the interview question bank. Each question carries a list of
`keywords` (the concepts a strong answer should mention) and a `sample_answer`
(a short model answer) — both are used by nlp_engine.py to score the user's
response. This keeps scoring fully offline and explainable, with no external
AI API required.
"""

QUESTIONS = [
    # --- Software Engineering -------------------------------------------------
    {
        "category": "Software Engineering",
        "question_text": "What is the difference between a process and a thread?",
        "difficulty": "Medium",
        "keywords": ["process", "thread", "memory", "independent", "lightweight", "shared", "context switch"],
        "sample_answer": "A process is an independent program in execution with its own memory space, "
                          "while a thread is a lightweight unit of execution within a process that shares "
                          "memory with other threads of the same process. Context switching between threads "
                          "is generally faster than between processes."
    },
    {
        "category": "Software Engineering",
        "question_text": "Explain the concept of time complexity and why it matters.",
        "difficulty": "Easy",
        "keywords": ["time complexity", "algorithm", "input size", "big o", "efficiency", "scalability"],
        "sample_answer": "Time complexity describes how the runtime of an algorithm grows relative to the "
                          "size of its input, usually expressed in Big O notation. It matters because it lets "
                          "us predict how an algorithm will scale and compare the efficiency of different "
                          "approaches before implementation."
    },
    {
        "category": "Software Engineering",
        "question_text": "What is the difference between SQL and NoSQL databases?",
        "difficulty": "Medium",
        "keywords": ["sql", "nosql", "schema", "relational", "scalability", "structured", "flexible"],
        "sample_answer": "SQL databases are relational, use structured schemas with tables, and enforce "
                          "strict relationships via foreign keys. NoSQL databases are non-relational, store "
                          "data in flexible formats like documents or key-value pairs, and are often chosen "
                          "for horizontal scalability and unstructured data."
    },
    {
        "category": "Software Engineering",
        "question_text": "What is REST and what makes an API RESTful?",
        "difficulty": "Medium",
        "keywords": ["rest", "stateless", "http", "resource", "client-server", "uniform interface", "endpoint"],
        "sample_answer": "REST is an architectural style for designing networked applications. A RESTful API "
                          "is stateless, uses standard HTTP methods to operate on resources identified by "
                          "URLs, and follows a uniform interface between client and server."
    },
    {
        "category": "Software Engineering",
        "question_text": "Describe the difference between unit testing and integration testing.",
        "difficulty": "Easy",
        "keywords": ["unit testing", "integration testing", "isolated", "components", "combined", "modules"],
        "sample_answer": "Unit testing verifies individual components or functions in isolation, usually with "
                          "mocked dependencies. Integration testing checks that multiple modules or components "
                          "work correctly together as a combined system."
    },

    # --- Data Science ------------------------------------------------------
    {
        "category": "Data Science",
        "question_text": "What is overfitting and how can it be prevented?",
        "difficulty": "Medium",
        "keywords": ["overfitting", "training data", "generalize", "regularization", "cross-validation", "noise"],
        "sample_answer": "Overfitting happens when a model learns the noise and specific patterns of the "
                          "training data too closely, causing it to generalize poorly to new data. It can be "
                          "prevented using techniques like regularization, cross-validation, pruning, or "
                          "gathering more training data."
    },
    {
        "category": "Data Science",
        "question_text": "Explain the difference between supervised and unsupervised learning.",
        "difficulty": "Easy",
        "keywords": ["supervised", "unsupervised", "labeled", "unlabeled", "output", "clustering", "prediction"],
        "sample_answer": "Supervised learning trains a model on labeled data where the correct output is "
                          "known, aiming to predict outcomes for new data. Unsupervised learning works with "
                          "unlabeled data to discover hidden patterns or groupings, such as clustering."
    },
    {
        "category": "Data Science",
        "question_text": "What is the purpose of a confusion matrix?",
        "difficulty": "Medium",
        "keywords": ["confusion matrix", "true positive", "false positive", "precision", "recall", "classification"],
        "sample_answer": "A confusion matrix summarizes the performance of a classification model by showing "
                          "counts of true positives, true negatives, false positives, and false negatives. It "
                          "is used to compute metrics like precision, recall, and F1-score."
    },
    {
        "category": "Data Science",
        "question_text": "What is feature engineering and why is it important?",
        "difficulty": "Medium",
        "keywords": ["feature engineering", "raw data", "model performance", "transform", "domain knowledge"],
        "sample_answer": "Feature engineering is the process of transforming raw data into meaningful input "
                          "variables that better represent the underlying problem to a model, often using "
                          "domain knowledge. Good features can significantly improve model performance."
    },

    # --- HR / Behavioral -----------------------------------------------------
    {
        "category": "HR / Behavioral",
        "question_text": "Tell me about a time you worked in a team to solve a difficult problem.",
        "difficulty": "Easy",
        "keywords": ["team", "problem", "collaborate", "communication", "outcome", "role", "challenge"],
        "sample_answer": "I would describe the situation, my specific role in the team, the challenge we "
                          "faced, the actions I took to collaborate and communicate with teammates, and the "
                          "final outcome we achieved together."
    },
    {
        "category": "HR / Behavioral",
        "question_text": "How do you handle conflict with a coworker?",
        "difficulty": "Easy",
        "keywords": ["conflict", "communication", "listen", "resolve", "respect", "compromise"],
        "sample_answer": "I try to address conflict directly and respectfully, listening to the other "
                          "person's perspective first, communicating my own concerns clearly, and working "
                          "together toward a compromise that resolves the underlying issue."
    },
    {
        "category": "HR / Behavioral",
        "question_text": "Why do you want to work for this company?",
        "difficulty": "Easy",
        "keywords": ["company", "values", "growth", "role", "skills", "mission", "contribute"],
        "sample_answer": "A strong answer connects the company's mission and values to your own goals, "
                          "highlights specific things about the role or company culture that excite you, and "
                          "explains how your skills let you contribute meaningfully."
    },
    {
        "category": "HR / Behavioral",
        "question_text": "Describe a time you failed at something and what you learned.",
        "difficulty": "Medium",
        "keywords": ["failure", "learn", "mistake", "responsibility", "improve", "growth"],
        "sample_answer": "A good answer honestly describes a real failure, takes responsibility rather than "
                          "blaming others, and focuses on the concrete lesson learned and how it changed your "
                          "approach afterward."
    },
]


def category_list():
    seen = []
    for q in QUESTIONS:
        if q["category"] not in seen:
            seen.append(q["category"])
    return seen


def slugify(category: str) -> str:
    """Turn a category name into a URL-safe slug (e.g. 'HR / Behavioral' -> 'hr-behavioral')."""
    return category.lower().replace(" / ", "-").replace(" ", "-")


def category_from_slug(slug: str):
    """Reverse lookup: find the real category name for a given slug, or None if unknown."""
    for category in category_list():
        if slugify(category) == slug:
            return category
    return None
