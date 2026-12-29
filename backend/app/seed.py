# AI-Based Placement Training App - Database Seeder

import json
from sqlalchemy.orm import Session
from app.models import AptitudeQuestion, GDTopic, HRQuestion, ProgrammingQuestion
from app.syllabus_seed import seed_syllabus


APTITUDE_SEED = [
    {
        "question": "A train 150 m long passes a telegraph pole in 12 seconds. What is the speed of the train in km/h?",
        "option_a": "36 km/h",
        "option_b": "45 km/h",
        "option_c": "54 km/h",
        "option_d": "60 km/h",
        "correct_answer": "B",
        "explanation": "Speed = 150 / 12 = 12.5 m/s. Multiply by 18/5 to convert to km/h: 12.5 × 3.6 = 45 km/h.",
        "difficulty_level": "Easy",
        "topic": "Quantitative",
    },
    {
        "question": "If the price of a product increases by 25%, by what percentage must a consumer reduce consumption so that expenditure remains the same?",
        "option_a": "15%",
        "option_b": "20%",
        "option_c": "25%",
        "option_d": "30%",
        "correct_answer": "B",
        "explanation": "Reduction % = (25 / (100 + 25)) × 100 = (25 / 125) × 100 = 20%.",
        "difficulty_level": "Easy",
        "topic": "Quantitative",
    },
    {
        "question": "A and B can complete a task in 12 days and 18 days respectively. If they work together, in how many days will they finish the task?",
        "option_a": "6.5 days",
        "option_b": "7.2 days",
        "option_c": "8 days",
        "option_d": "9 days",
        "correct_answer": "B",
        "explanation": "Combined rate = 1/12 + 1/18 = 5/36 per day. Time = 36/5 = 7.2 days.",
        "difficulty_level": "Medium",
        "topic": "Quantitative",
    },
    {
        "question": "The average of 5 consecutive odd numbers is 27. What is the largest number among them?",
        "option_a": "29",
        "option_b": "31",
        "option_c": "33",
        "option_d": "35",
        "correct_answer": "B",
        "explanation": "The middle (3rd) number equals the average, 27. So the sequence is 23, 25, 27, 29, 31. Largest = 31.",
        "difficulty_level": "Easy",
        "topic": "Quantitative",
    },
    {
        "question": "A sum of money doubles itself in 8 years at simple interest. What is the annual rate of interest?",
        "option_a": "10%",
        "option_b": "12%",
        "option_c": "12.5%",
        "option_d": "15%",
        "correct_answer": "C",
        "explanation": "Interest = Principal (P). So P = (P × R × 8) / 100 ⇒ R = 100 / 8 = 12.5%.",
        "difficulty_level": "Medium",
        "topic": "Quantitative",
    },
    {
        "question": "Two dice are thrown simultaneously. What is the probability of getting a sum equal to 9?",
        "option_a": "1/6",
        "option_b": "1/9",
        "option_c": "1/12",
        "option_d": "5/36",
        "correct_answer": "B",
        "explanation": "Favorable pairs: (3,6), (4,5), (5,4), (6,3) → 4 out of 36 outcomes = 1/9.",
        "difficulty_level": "Medium",
        "topic": "Quantitative",
    },
    {
        "question": "Find the next number in the series: 2, 6, 12, 20, 30, ?",
        "option_a": "36",
        "option_b": "40",
        "option_c": "42",
        "option_d": "44",
        "correct_answer": "C",
        "explanation": "Pattern is n(n+1): 1×2, 2×3, 3×4, 4×5, 5×6, so next is 6×7 = 42.",
        "difficulty_level": "Easy",
        "topic": "Logical Reasoning",
    },
    {
        "question": "In a certain code language, 'CODE' is written as 'DPEF'. How is 'JAVA' written in that code?",
        "option_a": "KBWB",
        "option_b": "KBWA",
        "option_c": "JBWB",
        "option_d": "KCVB",
        "correct_answer": "A",
        "explanation": "Each letter is shifted forward by +1 in the alphabet: J→K, A→B, V→W, A→B.",
        "difficulty_level": "Easy",
        "topic": "Logical Reasoning",
    },
    {
        "question": "Pointing to a photograph, Rohan said, 'She is the daughter of my grandfather's only son.' How is the girl related to Rohan?",
        "option_a": "Cousin",
        "option_b": "Sister",
        "option_c": "Aunt",
        "option_d": "Niece",
        "correct_answer": "B",
        "explanation": "Grandfather's only son is Rohan's father. His daughter is Rohan's sister.",
        "difficulty_level": "Medium",
        "topic": "Logical Reasoning",
    },
    {
        "question": "Statements: All engineers are problem solvers. Some problem solvers are designers. Which conclusion definitely follows?",
        "option_a": "All engineers are designers.",
        "option_b": "Some engineers are designers.",
        "option_c": "Some designers are problem solvers.",
        "option_d": "No engineer is a designer.",
        "correct_answer": "C",
        "explanation": "'Some problem solvers are designers' directly implies its converse: 'Some designers are problem solvers.'",
        "difficulty_level": "Medium",
        "topic": "Logical Reasoning",
    },
    {
        "question": "At what angle are the hour hand and minute hand of a clock inclined at 3:30?",
        "option_a": "60°",
        "option_b": "75°",
        "option_c": "80°",
        "option_d": "90°",
        "correct_answer": "B",
        "explanation": "Angle = |30H − 5.5M| = |30(3) − 5.5(30)| = |90 − 165| = 75°.",
        "difficulty_level": "Hard",
        "topic": "Logical Reasoning",
    },
    {
        "question": "Choose the word most nearly OPPOSITE in meaning to 'PRAGMATIC':",
        "option_a": "Practical",
        "option_b": "Idealistic",
        "option_c": "Efficient",
        "option_d": "Logical",
        "correct_answer": "B",
        "explanation": "'Pragmatic' means realistic and practical; its antonym is 'idealistic'.",
        "difficulty_level": "Easy",
        "topic": "Verbal Ability",
    },
    {
        "question": "Choose the grammatically correct sentence:",
        "option_a": "Neither the manager nor the employees was informed.",
        "option_b": "Neither the manager nor the employees were informed.",
        "option_c": "Neither the manager or the employees were informed.",
        "option_d": "Neither the manager nor the employees has informed.",
        "correct_answer": "B",
        "explanation": "With 'neither...nor', the verb agrees with the nearest subject ('employees' → plural 'were').",
        "difficulty_level": "Medium",
        "topic": "Verbal Ability",
    },
    {
        "question": "Select the word closest in meaning to 'METICULOUS':",
        "option_a": "Careless",
        "option_b": "Thorough",
        "option_c": "Swift",
        "option_d": "Casual",
        "correct_answer": "B",
        "explanation": "'Meticulous' means showing great attention to detail; 'thorough' is the closest synonym.",
        "difficulty_level": "Easy",
        "topic": "Verbal Ability",
    },
    {
        "question": "Identify the part with an error: 'Each of the candidates / have submitted / their resume / on time.'",
        "option_a": "Each of the candidates",
        "option_b": "have submitted",
        "option_c": "their resume",
        "option_d": "on time",
        "correct_answer": "B",
        "explanation": "'Each' is singular, so the verb should be 'has submitted' instead of 'have submitted'.",
        "difficulty_level": "Medium",
        "topic": "Verbal Ability",
    },
]

GD_TOPICS_SEED = [
    {
        "topic": "Artificial Intelligence in Education: Aid or Crutch?",
        "description": "Discuss how generative AI tools reshape student learning, assessment integrity, and critical thinking.",
        "category": "Technology",
        "difficulty_level": "Medium",
        "key_points": ["Personalized tutoring", "Academic integrity", "Critical thinking skills", "Teacher role evolution"],
    },
    {
        "topic": "Remote Work vs. Return to Office",
        "description": "Evaluate productivity, mentorship, collaboration, and work-life balance in hybrid versus in-office models.",
        "category": "Workplace",
        "difficulty_level": "Easy",
        "key_points": ["Junior mentorship", "Commute and flexibility", "Company culture", "Measured productivity"],
    },
    {
        "topic": "Data Privacy vs. Personalization in Digital Apps",
        "description": "Should users trade personal data for free, hyper-personalized services? Debate regulation and ethics.",
        "category": "Ethics & Policy",
        "difficulty_level": "Hard",
        "key_points": ["Informed consent", "Algorithmic profiling", "Global privacy laws", "Business sustainability"],
    },
    {
        "topic": "Startup Culture vs. Established Corporate Careers",
        "description": "Compare learning velocity, risk, compensation, stability, and career growth for fresh graduates.",
        "category": "Career",
        "difficulty_level": "Easy",
        "key_points": ["Ownership vs process", "Financial stability", "Mentorship & scale", "Career trajectory"],
    },
    {
        "topic": "Automation and the Future of Entry-Level Jobs",
        "description": "Will AI and automation eliminate fresher roles or create higher-value opportunities?",
        "category": "Technology",
        "difficulty_level": "Medium",
        "key_points": ["Reskilling & upskilling", "New job categories", "Productivity gains", "Economic inequality"],
    },
    {
        "topic": "Electric Vehicles: Ready for Mass Adoption?",
        "description": "Assess charging infrastructure, battery supply chains, cost parity, and environmental trade-offs.",
        "category": "Sustainability",
        "difficulty_level": "Medium",
        "key_points": ["Charging network", "Battery recycling", "Total cost of ownership", "Grid readiness"],
    },
    {
        "topic": "Social Media: Connecting Society or Polarizing It?",
        "description": "Examine the dual impact of social platforms on civic discourse, mental health, and small businesses.",
        "category": "Society",
        "difficulty_level": "Easy",
        "key_points": ["Information access", "Echo chambers", "Mental well-being", "Creator economy"],
    },
    {
        "topic": "Should Coding Be Mandatory in Every College Degree?",
        "description": "Debate whether computational literacy is as fundamental as math and writing across disciplines.",
        "category": "Education",
        "difficulty_level": "Hard",
        "key_points": ["Problem-solving mindset", "Domain relevance", "No-code tools", "Curriculum overload"],
    },
]

PROGRAMMING_SEED = [
    {
        "title": "Two Sum",
        "problem_statement": (
            "Given a list of integers `nums` and an integer `target`, return the indices `[i, j]` "
            "of the two distinct numbers such that they add up to `target`.\n\n"
            "Assume each input has exactly one solution, and return indices in ascending order."
        ),
        "difficulty_level": "Easy",
        "language": "python",
        "function_name": "two_sum",
        "starter_code": "def two_sum(nums, target):\n    # Write your solution here\n    seen = {}\n    for i, num in enumerate(nums):\n        pass\n",
        "test_cases": [
            {"label": "Basic pair", "input": [[2, 7, 11, 15], 9], "expected": [0, 1]},
            {"label": "Middle elements", "input": [[3, 2, 4], 6], "expected": [1, 2]},
            {"label": "Duplicates", "input": [[3, 3], 6], "expected": [0, 1]},
            {"label": "Negative numbers", "input": [[-3, 4, 3, 90], 0], "expected": [0, 2]},
        ],
        "hints": ["Use a dictionary to store each number's index as you iterate.", "For each num, check if (target - num) is already in the map."],
    },
    {
        "title": "Valid Palindrome",
        "problem_statement": (
            "Given a string `s`, return `True` if it is a palindrome after converting all uppercase "
            "letters into lowercase and removing all non-alphanumeric characters. Otherwise return `False`."
        ),
        "difficulty_level": "Easy",
        "language": "python",
        "function_name": "is_palindrome",
        "starter_code": "def is_palindrome(s):\n    # Write your solution here\n    pass\n",
        "test_cases": [
            {"label": "Classic phrase", "input": ["A man, a plan, a canal: Panama"], "expected": True},
            {"label": "Not a palindrome", "input": ["race a car"], "expected": False},
            {"label": "Empty/space", "input": [" "], "expected": True},
            {"label": "Digits included", "input": ["1a2b2a1"], "expected": True},
        ],
        "hints": ["Filter with `ch.isalnum()` and lowercase each character.", "Compare the cleaned string to its reverse or use two pointers."],
    },
    {
        "title": "Valid Parentheses",
        "problem_statement": (
            "Given a string `s` containing only `'('`, `')'`, `'{'`, `'}'`, `'['`, and `']'`, "
            "determine if the input string has validly matched and properly nested brackets."
        ),
        "difficulty_level": "Easy",
        "language": "python",
        "function_name": "is_valid",
        "starter_code": "def is_valid(s):\n    # Write your solution here\n    pass\n",
        "test_cases": [
            {"label": "Simple pair", "input": ["()"], "expected": True},
            {"label": "Multiple types", "input": ["()[]{}"], "expected": True},
            {"label": "Mismatched", "input": ["(]"], "expected": False},
            {"label": "Nested valid", "input": ["{[]}"], "expected": True},
            {"label": "Wrong order", "input": ["([)]"], "expected": False},
        ],
        "hints": ["Use a stack to track opening brackets.", "When seeing a closing bracket, confirm the top of the stack matches."],
    },
    {
        "title": "FizzBuzz",
        "problem_statement": (
            "Given an integer `n`, return a list of strings from 1 to `n` where:\n"
            "- multiples of 3 are `'Fizz'`\n"
            "- multiples of 5 are `'Buzz'`\n"
            "- multiples of both 3 and 5 are `'FizzBuzz'`\n"
            "- all other numbers are their string representation."
        ),
        "difficulty_level": "Easy",
        "language": "python",
        "function_name": "fizz_buzz",
        "starter_code": "def fizz_buzz(n):\n    # Write your solution here\n    pass\n",
        "test_cases": [
            {"label": "n = 3", "input": [3], "expected": ["1", "2", "Fizz"]},
            {"label": "n = 5", "input": [5], "expected": ["1", "2", "Fizz", "4", "Buzz"]},
            {"label": "n = 15", "input": [15], "expected": ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"]},
        ],
        "hints": ["Check divisibility by 15 (both 3 and 5) before checking 3 or 5 individually."],
    },
    {
        "title": "Maximum Subarray Sum",
        "problem_statement": (
            "Given a non-empty list of integers `nums`, find the contiguous subarray "
            "with the largest sum and return its sum."
        ),
        "difficulty_level": "Medium",
        "language": "python",
        "function_name": "max_subarray",
        "starter_code": "def max_subarray(nums):\n    # Use Kadane's Algorithm for O(n) time\n    pass\n",
        "test_cases": [
            {"label": "Mixed array", "input": [[-2, 1, -3, 4, -1, 2, 1, -5, 4]], "expected": 6},
            {"label": "Single element", "input": [[1]], "expected": 1},
            {"label": "All positive", "input": [[5, 4, -1, 7, 8]], "expected": 23},
            {"label": "All negative", "input": [[-5, -2, -8, -1]], "expected": -1},
        ],
        "hints": ["Track `current_sum = max(num, current_sum + num)` at each element.", "Initialize both `current_sum` and `best` to `nums[0]`."],
    },
    {
        "title": "First Non-Repeating Character",
        "problem_statement": (
            "Given a string `s`, return the index of the first character that does not repeat anywhere "
            "in the string. If every character repeats, return `-1`."
        ),
        "difficulty_level": "Medium",
        "language": "python",
        "function_name": "first_unique_char",
        "starter_code": "def first_unique_char(s):\n    # Write your solution here\n    pass\n",
        "test_cases": [
            {"label": "First char unique", "input": ["leetcode"], "expected": 0},
            {"label": "Middle char unique", "input": ["loveleetcode"], "expected": 2},
            {"label": "No unique char", "input": ["aabb"], "expected": -1},
            {"label": "Single char", "input": ["z"], "expected": 0},
        ],
        "hints": ["Count character frequencies first using a dict or `collections.Counter`.", "Iterate again to return the first index with count 1."],
    },
    {
        "title": "Fibonacci Number",
        "problem_statement": (
            "Given a non-negative integer `n`, return the `n`-th Fibonacci number where "
            "`F(0) = 0`, `F(1) = 1`, and `F(n) = F(n - 1) + F(n - 2)`."
        ),
        "difficulty_level": "Easy",
        "language": "python",
        "function_name": "fibonacci",
        "starter_code": "def fibonacci(n):\n    # Aim for O(n) time and O(1) space\n    pass\n",
        "test_cases": [
            {"label": "n = 0", "input": [0], "expected": 0},
            {"label": "n = 1", "input": [1], "expected": 1},
            {"label": "n = 7", "input": [7], "expected": 13},
            {"label": "n = 15", "input": [15], "expected": 610},
        ],
        "hints": ["Use two variables `a, b = 0, 1` and update iteratively instead of naive recursion."],
    },
    {
        "title": "Merge Two Sorted Lists",
        "problem_statement": (
            "Given two sorted lists of integers `a` and `b`, return a single sorted list containing "
            "all elements from both lists without calling `.sort()`."
        ),
        "difficulty_level": "Medium",
        "language": "python",
        "function_name": "merge_sorted",
        "starter_code": "def merge_sorted(a, b):\n    # Use two pointers\n    pass\n",
        "test_cases": [
            {"label": "Interleaved", "input": [[1, 3, 5], [2, 4, 6]], "expected": [1, 2, 3, 4, 5, 6]},
            {"label": "One empty", "input": [[], [1, 2]], "expected": [1, 2]},
            {"label": "Duplicates", "input": [[1, 2, 2], [2, 3]], "expected": [1, 2, 2, 2, 3]},
        ],
        "hints": ["Maintain pointers `i` and `j` for `a` and `b` and append the smaller value each step."],
    },
]

HR_SEED = [
    {
        "question": "Tell me about yourself and why you are interested in this role.",
        "category": "General",
        "difficulty_level": "Easy",
        "sample_tips": "Use Present–Past–Future: current role/degree, 1-2 key projects or achievements, and why this company fits next.",
    },
    {
        "question": "Describe a challenging technical or team project you worked on and how you resolved the biggest obstacle.",
        "category": "Behavioral",
        "difficulty_level": "Medium",
        "sample_tips": "Use STAR: explain the context, your specific responsibility, exact steps taken, and the measurable outcome.",
    },
    {
        "question": "What are your greatest strengths and one area you are actively improving?",
        "category": "General",
        "difficulty_level": "Easy",
        "sample_tips": "Back your strengths with a brief example. Frame your weakness as a real growth area with actions you're taking.",
    },
    {
        "question": "Tell me about a time you disagreed with a teammate or mentor. How did you handle it?",
        "category": "Behavioral",
        "difficulty_level": "Medium",
        "sample_tips": "Focus on objective data, active listening, and resolving the disagreement professionally for the team's benefit.",
    },
    {
        "question": "Describe a situation where you had to meet a tight deadline with limited resources.",
        "category": "Situational",
        "difficulty_level": "Medium",
        "sample_tips": "Highlight prioritization, cutting scope smartly, communication with stakeholders, and final delivery.",
    },
    {
        "question": "Tell me about a time you failed or made a mistake. What did you learn from it?",
        "category": "Behavioral",
        "difficulty_level": "Hard",
        "sample_tips": "Own the mistake directly without blaming others. Spend most of your answer on the fix and lasting lesson.",
    },
    {
        "question": "Why should we hire you over other qualified candidates?",
        "category": "General",
        "difficulty_level": "Medium",
        "sample_tips": "Connect 2-3 role requirements directly to proven outcomes from your projects, internships, or leadership roles.",
    },
    {
        "question": "Give an example of a time you took initiative or showed leadership without a formal title.",
        "category": "Leadership",
        "difficulty_level": "Medium",
        "sample_tips": "Show how you spotted a gap, rallied peers, organized execution, and delivered a concrete improvement.",
    },
    {
        "question": "How do you prioritize tasks when everything feels urgent?",
        "category": "Situational",
        "difficulty_level": "Easy",
        "sample_tips": "Mention a practical framework (impact vs urgency, dependencies) and give a quick real example.",
    },
    {
        "question": "Where do you see yourself in three to five years?",
        "category": "Career Goals",
        "difficulty_level": "Easy",
        "sample_tips": "Balance ambition with realism—focus on deep technical growth, ownership, and mentoring junior peers.",
    },
    {
        "question": "Tell me about a time you had to quickly learn a new technology or tool to complete a project.",
        "category": "Technical HR",
        "difficulty_level": "Medium",
        "sample_tips": "Explain your learning strategy (docs, small prototypes, feedback) and how fast you shipped results.",
    },
    {
        "question": "How would you handle receiving critical feedback on work you spent weeks building?",
        "category": "Situational",
        "difficulty_level": "Hard",
        "sample_tips": "Emphasize separating ego from code/work, asking clarifying questions, iterating quickly, and following up.",
    },
]


def seed_database(db: Session) -> None:
    if db.query(AptitudeQuestion).count() == 0:
        for item in APTITUDE_SEED:
            db.add(AptitudeQuestion(**item))

    if db.query(GDTopic).count() == 0:
        for item in GD_TOPICS_SEED:
            db.add(GDTopic(
                topic=item["topic"],
                description=item["description"],
                category=item["category"],
                difficulty_level=item["difficulty_level"],
                key_points=json.dumps(item["key_points"]),
            ))

    if db.query(ProgrammingQuestion).count() == 0:
        for item in PROGRAMMING_SEED:
            db.add(ProgrammingQuestion(
                title=item["title"],
                problem_statement=item["problem_statement"],
                difficulty_level=item["difficulty_level"],
                language=item["language"],
                function_name=item["function_name"],
                starter_code=item["starter_code"],
                test_cases=json.dumps(item["test_cases"]),
                hints=json.dumps(item["hints"]),
            ))

    if db.query(HRQuestion).count() == 0:
        for item in HR_SEED:
            db.add(HRQuestion(**item))

    db.commit()
    seed_syllabus(db)
