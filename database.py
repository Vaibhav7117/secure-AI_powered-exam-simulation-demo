# database.py

QUESTION_BANK = [
    # Topic: Python Basics | Difficulty: Easy | Weight: 5 points
    {"id": 1, "topic": "Python Basics", "difficulty": "Easy", "weight": 5, "question": "What is the output of print(2 ** 3)?", "options": ["6", "8", "9", "5"], "answer": "8"},
    {"id": 2, "topic": "Python Basics", "difficulty": "Easy", "weight": 5, "question": "Which keyword is used to define a function?", "options": ["func", "define", "def", "function"], "answer": "def"},
    {"id": 3, "topic": "Python Basics", "difficulty": "Easy", "weight": 5, "question": "How do you start a comment in Python?", "options": ["//", "/*", "#", "<!--"], "answer": "#"},
    
    # Topic: Data Structures | Difficulty: Medium | Weight: 10 points
    {"id": 4, "topic": "Data Structures", "difficulty": "Medium", "weight": 10, "question": "Which data structure is mutable?", "options": ["Tuple", "List", "String", "Integer"], "answer": "List"},
    {"id": 5, "topic": "Data Structures", "difficulty": "Medium", "weight": 10, "question": "What is the time complexity of searching a key in a Hash Map?", "options": ["O(1)", "O(n)", "O(log n)", "O(n^2)"], "answer": "O(1)"},
    {"id": 6, "topic": "Data Structures", "difficulty": "Medium", "weight": 10, "question": "Which structure works on a Last-In, First-Out (LIFO) basis?", "options": ["Queue", "Stack", "Tree", "Graph"], "answer": "Stack"}
]

EXAM_BLUEPRINT = [
    {"topic": "Python Basics", "difficulty": "Easy", "count": 2},       
    {"topic": "Data Structures", "difficulty": "Medium", "count": 1}   
]
