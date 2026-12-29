# AI-Based Placement Training App - Logical Reasoning & Verbal Ability Seed Data (14 Topics)

LOGICAL_TOPICS = [
    {
        "slug": "number-series",
        "title": "Number Series",
        "category": "Logical Reasoning",
        "description": "Arithmetic, geometric, square/cube, alternating, and difference-of-difference sequence patterns.",
        "difficulty_level": "Easy",
        "estimated_minutes": 20,
        "order_index": 1,
        "overview": (
            "Number series questions ask you to spot the hidden mathematical rule linking consecutive terms. "
            "Taking first differences (and second differences if needed) instantly reveals almost every common "
            "placement exam pattern."
        ),
        "key_concepts": [
            "Constant difference (AP) and constant ratio (GP)",
            "Perfect squares, cubes, and n^2 ± 1 / n^3 ± 1 patterns",
            "Prime number sequences",
            "Two interleaved (alternating) series",
            "Second-level difference checks and wrong-number detection",
        ],
        "formulas": [
            {"label": "Pronic pattern", "expression": "n(n + 1)", "note": "2, 6, 12, 20, 30, 42..."},
            {"label": "Triangular differences", "expression": "+1, +2, +3, +4...", "note": "Constant second difference of 1"},
            {"label": "Multiplicative step", "expression": "a(n+1) = a(n) × k ± c", "note": "Watch for rapid growth"},
        ],
        "worked_examples": [
            {
                "problem": "Find the next number: 2, 6, 12, 20, 30, ?",
                "steps": [
                    "Differences between terms: +4, +6, +8, +10.",
                    "Next difference should be +12.",
                    "30 + 12 = 42 (also matches n(n+1) for n=6).",
                ],
                "answer": "42",
            },
            {
                "problem": "Find the missing term: 3, 7, 15, 31, 63, ?",
                "steps": [
                    "Check multiplicative rule: 3×2+1=7, 7×2+1=15, 15×2+1=31, 31×2+1=63.",
                    "Apply next: 63 × 2 + 1 = 127.",
                ],
                "answer": "127",
            },
        ],
        "tips": [
            "If terms grow slowly, check differences; if terms explode rapidly, check multiplication or cubes.",
            "If numbers go up and down repeatedly, split the series into odd-position and even-position terms.",
            "Memorize squares up to 30 and cubes up to 15 to recognize near-square/near-cube series instantly.",
        ],
        "questions": [
            {
                "question": "Find the next number in the series: 5, 11, 19, 29, 41, ?",
                "option_a": "53",
                "option_b": "55",
                "option_c": "57",
                "option_d": "59",
                "correct_answer": "B",
                "explanation": "Differences are +6, +8, +10, +12. Next difference is +14: 41 + 14 = 55.",
                "difficulty_level": "Easy",
            },
            {
                "question": "What comes next: 1, 8, 27, 64, 125, ?",
                "option_a": "196",
                "option_b": "216",
                "option_c": "225",
                "option_d": "256",
                "correct_answer": "B",
                "explanation": "These are consecutive cubes: 1^3, 2^3, 3^3, 4^3, 5^3, so next is 6^3 = 216.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Find the next term: 10, 20, 15, 30, 25, 50, ?",
                "option_a": "40",
                "option_b": "45",
                "option_c": "55",
                "option_d": "60",
                "correct_answer": "B",
                "explanation": "Pattern alternates ×2 and −5: 10×2=20, 20−5=15, 15×2=30, 30−5=25, 25×2=50, 50−5=45.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Find the wrong number in the series: 2, 5, 10, 17, 26, 38, 50.",
                "option_a": "17",
                "option_b": "26",
                "option_c": "38",
                "option_d": "50",
                "correct_answer": "C",
                "explanation": "Pattern is n^2 + 1: 2, 5, 10, 17, 26, 37, 50. So 38 is wrong (should be 37).",
                "difficulty_level": "Hard",
            },
        ],
    },
    {
        "slug": "coding-decoding",
        "title": "Coding & Decoding",
        "category": "Logical Reasoning",
        "description": "Letter shifting, EJOTY positions, reverse alphabet pairing, substitution, and number coding.",
        "difficulty_level": "Easy",
        "estimated_minutes": 20,
        "order_index": 2,
        "overview": (
            "Coding & Decoding puzzles disguise words or numbers with systematic transformation rules—letter shifts, "
            "reversals, opposite pairs (A↔Z, B↔Y), or digit sums. Knowing alphabet positions (EJOTY) lets you crack "
            "patterns in seconds."
        ),
        "key_concepts": [
            "EJOTY anchor positions: E=5, J=10, O=15, T=20, Y=25",
            "Opposite letter pairs sum to 27 (A=1 + Z=26 = 27)",
            "Uniform shifts (+k / −k) and progressive shifts (+1, +2, +3...)",
            "Word reversal and pairwise letter swapping",
            "Direct symbol/word substitution decoding",
        ],
        "formulas": [
            {"label": "Opposite letter position", "expression": "27 − pos(letter)", "note": "e.g., C(3) ↔ X(24)"},
            {"label": "Wrap-around shift", "expression": "mod 26", "note": "Z + 1 wraps back to A"},
        ],
        "worked_examples": [
            {
                "problem": "If 'CODE' is coded as 'DPEF', how is 'JAVA' coded?",
                "steps": [
                    "Check shift: C→D (+1), O→P (+1), D→E (+1), E→F (+1).",
                    "Apply +1 to each letter of JAVA: J→K, A→B, V→W, A→B.",
                ],
                "answer": "KBWB",
            },
            {
                "problem": "If CAT = 24 and DOG = 26, what is BAT?",
                "steps": [
                    "CAT = 3 + 1 + 20 = 24; DOG = 4 + 15 + 7 = 26.",
                    "BAT = 2 + 1 + 20 = 23.",
                ],
                "answer": "23",
            },
        ],
        "tips": [
            "Write A–Z with positions 1–26 (and opposite letters) on your scratch sheet at the start of any exam.",
            "Compare the first and last letters first—if they match in reverse, it's a reversal cipher.",
            "Check letter-count mismatches; that often signals each letter maps to a 2-digit number.",
        ],
        "questions": [
            {
                "question": "In a code, 'APPLE' is written as 'BQQMF'. How is 'MANGO' written?",
                "option_a": "NBOHP",
                "option_b": "NBOIP",
                "option_c": "NBOGP",
                "option_d": "MBOHP",
                "correct_answer": "A",
                "explanation": "Each letter shifts forward by +1: M→N, A→B, N→O, G→H, O→P.",
                "difficulty_level": "Easy",
            },
            {
                "question": "If A=1, B=2, ..., Z=26 and 'CAB' = 6, what is 'BED'?",
                "option_a": "10",
                "option_b": "11",
                "option_c": "12",
                "option_d": "13",
                "correct_answer": "B",
                "explanation": "Sum of letter values: B(2) + E(5) + D(4) = 11.",
                "difficulty_level": "Easy",
            },
            {
                "question": "If 'SKY' is coded as 'HJB' using opposite alphabet pairs, how is 'CAT' coded?",
                "option_a": "XZG",
                "option_b": "XZF",
                "option_c": "YZG",
                "option_d": "XAG",
                "correct_answer": "A",
                "explanation": "Using position + opposite = 27: C(3)→X(24), A(1)→Z(26), T(20)→G(7) ⇒ XZG.",
                "difficulty_level": "Medium",
            },
            {
                "question": "If 'blue' is called 'green', 'green' is called 'white', and 'white' is called 'yellow', what is the color of milk?",
                "option_a": "White",
                "option_b": "Green",
                "option_c": "Yellow",
                "option_d": "Blue",
                "correct_answer": "C",
                "explanation": "Milk is actually white, and in this code 'white' is called 'yellow'.",
                "difficulty_level": "Medium",
            },
        ],
    },
    {
        "slug": "blood-relations",
        "title": "Blood Relations",
        "category": "Logical Reasoning",
        "description": "Family tree diagramming, generation levels, coded relationships, and pointing-to puzzles.",
        "difficulty_level": "Medium",
        "estimated_minutes": 20,
        "order_index": 3,
        "overview": (
            "Blood Relations become completely transparent once you draw a quick vertical family tree. Use "
            "horizontal lines for siblings, double lines for spouses, vertical arrows for parent→child, and +/− "
            "markers for gender."
        ),
        "key_concepts": [
            "Generation levels: Grandparents (+2), Parents/Uncles/Aunts (+1), Self/Siblings/Cousins (0), Children (−1)",
            "Breaking 'pointing to a person' statements backwards from 'my'",
            "Decoding symbol-based relations (e.g., A + B means A is father of B)",
            "Never assume gender from a name unless explicitly stated",
        ],
        "formulas": [
            {"label": "Only son of my father", "expression": "Myself (if male) / My brother (if female)", "note": "Check speaker's gender!"},
            {"label": "Only daughter of my mother", "expression": "Myself (if female) / My sister (if male)", "note": "Watch phrasing closely"},
        ],
        "worked_examples": [
            {
                "problem": "Pointing to a photo, Rohan says, 'She is the daughter of my grandfather's only son.' How is she related to Rohan?",
                "steps": [
                    "Start at 'my grandfather's only son' → Rohan's father.",
                    "Daughter of Rohan's father → Rohan's sister.",
                ],
                "answer": "Sister",
            },
            {
                "problem": "A is B's brother. C is A's mother. D is C's father. How is D related to B?",
                "steps": [
                    "A and B are siblings, so C is B's mother too.",
                    "D is C's father → B's maternal grandfather.",
                ],
                "answer": "Maternal grandfather",
            },
        ],
        "tips": [
            "In 'pointing to' questions, ALWAYS start translating from the word 'my' and move outward.",
            "Double-check the exact direction of the question: 'How is A related to B?' is different from 'How is B related to A?'.",
            "Do not guess gender if the statement only says 'A is the child of B'.",
        ],
        "questions": [
            {
                "question": "Pointing to a man, a woman said, 'His mother is the only daughter of my mother.' How is the woman related to the man?",
                "option_a": "Aunt",
                "option_b": "Sister",
                "option_c": "Mother",
                "option_d": "Grandmother",
                "correct_answer": "C",
                "explanation": "'Only daughter of my mother' is the woman herself. So she is the man's mother.",
                "difficulty_level": "Easy",
            },
            {
                "question": "A is the father of B, but B is not the son of A. What is the relationship of B to A?",
                "option_a": "Nephew",
                "option_b": "Daughter",
                "option_c": "Brother",
                "option_d": "Cousin",
                "correct_answer": "B",
                "explanation": "If B is A's child and not a son, B must be A's daughter.",
                "difficulty_level": "Easy",
            },
            {
                "question": "If 'P + Q' means P is the brother of Q, and 'P × Q' means P is the father of Q, what does 'A + B × C' imply about A's relation to C?",
                "option_a": "Father",
                "option_b": "Brother",
                "option_c": "Uncle",
                "option_d": "Grandfather",
                "correct_answer": "C",
                "explanation": "A is the brother of B, and B is the father of C. Therefore A is C's paternal uncle.",
                "difficulty_level": "Medium",
            },
            {
                "question": "K is the sister of L. L is married to M. M is the father of N. How is K related to N?",
                "option_a": "Mother",
                "option_b": "Aunt",
                "option_c": "Sister",
                "option_d": "Cousin",
                "correct_answer": "B",
                "explanation": "L is N's mother (married to father M). K is L's sister, so K is N's maternal aunt.",
                "difficulty_level": "Medium",
            },
        ],
    },
    {
        "slug": "direction-sense",
        "title": "Direction Sense",
        "category": "Logical Reasoning",
        "description": "Cardinal directions, turns, shortest Pythagorean distances, and morning/evening shadow problems.",
        "difficulty_level": "Easy",
        "estimated_minutes": 18,
        "order_index": 4,
        "overview": (
            "Direction Sense questions track movement across a 2D plane using North/South/East/West coordinates. "
            "Combine all North−South and East−West displacements separately to compute the final direction and "
            "shortest straight-line distance via the Pythagorean theorem."
        ),
        "key_concepts": [
            "8 directions: N, S, E, W, NE, NW, SE, SW",
            "Left turn = 90° anti-clockwise; Right turn = 90° clockwise",
            "Net coordinates: x = East − West, y = North − South",
            "Shadows: Morning sun is in the East (shadow falls West); Evening sun is in the West (shadow falls East)",
        ],
        "formulas": [
            {"label": "Shortest distance", "expression": "√(Δx^2 + Δy^2)", "note": "Watch for 3-4-5, 5-12-13, 8-15-17 triples"},
            {"label": "Opposite turns cancel", "expression": "1 Left + 1 Right = 0°", "note": "Two lefts or two rights = 180° reversal"},
        ],
        "worked_examples": [
            {
                "problem": "A person walks 6 km North, then turns right and walks 8 km East. How far is he from the start?",
                "steps": [
                    "Δy = +6 km (North), Δx = +8 km (East).",
                    "Shortest distance = √(6^2 + 8^2) = √100 = 10 km.",
                ],
                "answer": "10 km (North-East)",
            },
            {
                "problem": "A person facing East turns right, walks 5 m, turns right again, walks 5 m. Which direction is he facing now?",
                "steps": [
                    "Facing East → Right turn faces South.",
                    "Facing South → Right turn faces West.",
                ],
                "answer": "West",
            },
        ],
        "tips": [
            "Check common Pythagorean triples (3-4-5, 6-8-10, 5-12-13) to avoid square-root arithmetic.",
            "Remember the final question might ask 'from starting point' OR 'from ending point'—read carefully!",
            "At sunrise, if a person's shadow falls directly behind him, he is facing East.",
        ],
        "questions": [
            {
                "question": "Riya walks 3 km North, then turns East and walks 4 km. What is the shortest distance from her starting point?",
                "option_a": "5 km",
                "option_b": "6 km",
                "option_c": "7 km",
                "option_d": "8 km",
                "correct_answer": "A",
                "explanation": "√(3^2 + 4^2) = √25 = 5 km.",
                "difficulty_level": "Easy",
            },
            {
                "question": "If you are facing South and turn 90° clockwise, which direction are you facing?",
                "option_a": "North",
                "option_b": "East",
                "option_c": "West",
                "option_d": "South-East",
                "correct_answer": "C",
                "explanation": "Clockwise sequence is N → E → S → W. Turning 90° clockwise from South faces West.",
                "difficulty_level": "Easy",
            },
            {
                "question": "One morning after sunrise, Amit was facing a pole. The shadow of the pole fell exactly to his right. Which direction was Amit facing?",
                "option_a": "North",
                "option_b": "South",
                "option_c": "East",
                "option_d": "West",
                "correct_answer": "B",
                "explanation": "In the morning, sun is in the East so shadows fall West. If West is to Amit's right, he is facing South.",
                "difficulty_level": "Medium",
            },
            {
                "question": "A man travels 12 km West, then 5 km South, then 12 km East. How far and in what direction is he from the start?",
                "option_a": "5 km North",
                "option_b": "5 km South",
                "option_c": "12 km East",
                "option_d": "17 km South",
                "correct_answer": "B",
                "explanation": "West 12 km and East 12 km cancel out, leaving 5 km South of the start.",
                "difficulty_level": "Easy",
            },
        ],
    },
    {
        "slug": "seating-arrangement",
        "title": "Seating Arrangement",
        "category": "Logical Reasoning",
        "description": "Linear rows, facing North vs South, circular seating (center-facing), and constraint deduction.",
        "difficulty_level": "Hard",
        "estimated_minutes": 30,
        "order_index": 5,
        "overview": (
            "Seating Arrangement puzzles test structured logical deduction. Always anchor the most definite clue "
            "first (like 'A sits at an extreme end' or 'B sits second to the right of C'), mark left/right relative "
            "to the direction each person faces, and split into two mini-cases if a clue has two possibilities."
        ),
        "key_concepts": [
            "Linear rows: facing North means your left is their left; facing South flips left and right",
            "Circular facing center: clockwise = left, anti-clockwise = right",
            "Direct clues ('immediate left', 'opposite') vs negative clues ('not adjacent')",
            "Handling 'between' and 'second to the right' phrasing accurately",
        ],
        "formulas": [
            {"label": "Person opposite in even circle of n", "expression": "n / 2 positions away", "note": "e.g., in a circle of 6, seat 1 faces seat 4"},
            {"label": "Total people in a row", "expression": "Left rank + Right rank − 1", "note": "Order & ranking staple"},
        ],
        "worked_examples": [
            {
                "problem": "In a row of students, Aman is 12th from the left and 18th from the right. How many students are in the row?",
                "steps": [
                    "Total = Left rank + Right rank − 1.",
                    "Total = 12 + 18 − 1 = 29 students.",
                ],
                "answer": "29",
            },
            {
                "problem": "Five friends A, B, C, D, E sit in a line facing North. A is left of B. C is between B and D. E is at the far right. Order them left to right.",
                "steps": [
                    "Anchor E at position 5: _ _ _ _ E.",
                    "B–C–D must stay adjacent with A left of B: A B C D E.",
                ],
                "answer": "A, B, C, D, E",
            },
        ],
        "tips": [
            "Draw empty slots clearly before placing names—never try to track more than 4 seats purely in your head.",
            "Distinguish 'immediate neighbor' from 'somewhere to the left/right'.",
            "Always verify every clue against your final diagram once complete.",
        ],
        "questions": [
            {
                "question": "In a queue, Priya is 9th from the front and 15th from the back. How many people are in the queue?",
                "option_a": "22",
                "option_b": "23",
                "option_c": "24",
                "option_d": "25",
                "correct_answer": "B",
                "explanation": "Total = 9 + 15 − 1 = 23.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Six people sit around a circular table facing the center. A sits opposite D, and B sits immediately left of A. Who sits immediately right of D?",
                "option_a": "B",
                "option_b": "The person opposite B",
                "option_c": "The person immediately left of B",
                "option_d": "Cannot be determined from these clues alone",
                "correct_answer": "D",
                "explanation": "Place seats 1–6 clockwise (facing center, clockwise = left): A=1, B=2 (left of A), D=4 (opposite A). Immediate right of D is seat 3 (anti-clockwise from D), which is between B and D and opposite seat 6—neither named by these clues, so it cannot be determined.",
                "difficulty_level": "Hard",
            },
            {
                "question": "Five friends P, Q, R, S, T sit facing North. Q sits at one extreme end. P sits immediately next to Q. R sits in the middle. Who sits at the center?",
                "option_a": "P",
                "option_b": "Q",
                "option_c": "R",
                "option_d": "S",
                "correct_answer": "C",
                "explanation": "The clue directly states R sits in the middle (position 3).",
                "difficulty_level": "Easy",
            },
            {
                "question": "In a line of 5 facing North: A is to the right of B; C is to the right of A; D is to the left of B; E is to the right of C. Who sits exactly in the middle?",
                "option_a": "B",
                "option_b": "A",
                "option_c": "C",
                "option_d": "D",
                "correct_answer": "B",
                "explanation": "Order left to right is D, B, A, C, E. The middle person (3rd) is A.",
                "difficulty_level": "Medium",
            },
        ],
    },
    {
        "slug": "syllogism",
        "title": "Syllogism",
        "category": "Logical Reasoning",
        "description": "All/Some/No/Some-not statements, Venn diagram validation, complementary pairs, and definite conclusions.",
        "difficulty_level": "Medium",
        "estimated_minutes": 25,
        "order_index": 6,
        "overview": (
            "Syllogisms test deductive logic strictly based on given statements—even if they contradict real-world "
            "facts (like 'All cats are birds'). A conclusion definitely follows ONLY if it holds true in EVERY "
            "valid Venn diagram you can draw."
        ),
        "key_concepts": [
            "Four statement types: All A are B, Some A are B, No A is B, Some A are not B",
            "Drawing minimal-overlap Venn diagrams first, then testing alternative overlaps",
            "Valid immediate conversions (e.g., Some A are B ⇔ Some B are A)",
            "Either/Or complementary pairs (Some + No, Some + Some not)",
            "Ignoring real-world knowledge; trusting only the premises",
        ],
        "formulas": [
            {"label": "All A are B ⇒", "expression": "Some B are A (and Some A are B)", "note": "Does NOT imply All B are A"},
            {"label": "No A is B ⇒", "expression": "No B is A (and Some A are not B)", "note": "Mutually disjoint sets"},
            {"label": "Transitive chain", "expression": "All A are B + All B are C ⇒ All A are C", "note": "Guaranteed definite conclusion"},
        ],
        "worked_examples": [
            {
                "problem": "Statements: All engineers are problem solvers. Some problem solvers are designers. Conclusion: Some designers are problem solvers.",
                "steps": [
                    "Convert statement 2: 'Some problem solvers are designers'.",
                    "Its direct converse is 'Some designers are problem solvers'.",
                    "So the conclusion definitely follows.",
                ],
                "answer": "Definitely follows",
            },
            {
                "problem": "Statements: No pen is a pencil. Some pencils are erasers. Does 'No pen is an eraser' follow?",
                "steps": [
                    "Pens and pencils cannot overlap, and erasers overlap pencils.",
                    "However, erasers could still overlap pens without violating either statement.",
                    "So 'No pen is an eraser' is NOT definitely true.",
                ],
                "answer": "Does not follow",
            },
        ],
        "tips": [
            "Treat every statement as absolute truth, even if it sounds absurd.",
            "Remember 'Some A are B' does NOT forbid 'All A are B' in standard placement logic.",
            "If you can draw even ONE valid Venn diagram where a conclusion fails, reject that conclusion.",
        ],
        "questions": [
            {
                "question": "Statements: All roses are flowers. All flowers are plants. Which conclusion definitely follows?",
                "option_a": "All plants are roses.",
                "option_b": "All roses are plants.",
                "option_c": "Some roses are not plants.",
                "option_d": "No plant is a rose.",
                "correct_answer": "B",
                "explanation": "By transitivity: Rose ⊂ Flower ⊂ Plant, so all roses are definitely plants.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Statements: All engineers are problem solvers. Some problem solvers are designers. Which conclusion definitely follows?",
                "option_a": "All engineers are designers.",
                "option_b": "Some engineers are designers.",
                "option_c": "Some designers are problem solvers.",
                "option_d": "No engineer is a designer.",
                "correct_answer": "C",
                "explanation": "'Some problem solvers are designers' directly implies its converse: 'Some designers are problem solvers'.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Statements: No cat is a dog. All dogs are mammals. Which conclusion definitely follows?",
                "option_a": "No cat is a mammal.",
                "option_b": "All mammals are dogs.",
                "option_c": "Some mammals are not cats.",
                "option_d": "Some cats are dogs.",
                "correct_answer": "C",
                "explanation": "All dogs are mammals and no dog is a cat, so those mammals that are dogs cannot be cats.",
                "difficulty_level": "Hard",
            },
            {
                "question": "Statements: Some books are pens. No pen is a paper. Which conclusion definitely follows?",
                "option_a": "Some books are papers.",
                "option_b": "No book is a paper.",
                "option_c": "Some books are not papers.",
                "option_d": "All papers are books.",
                "correct_answer": "C",
                "explanation": "The books that are pens cannot be papers, so at least some books are definitely not papers.",
                "difficulty_level": "Hard",
            },
        ],
    },
    {
        "slug": "logical-puzzles",
        "title": "Logical Puzzles",
        "category": "Logical Reasoning",
        "description": "Grid deduction, truth-teller/liar logic, clocks & calendars, and scheduling puzzles.",
        "difficulty_level": "Hard",
        "estimated_minutes": 25,
        "order_index": 7,
        "overview": (
            "Logical Puzzles combine multi-clue deduction with classic brain-teasers such as clock angles, odd-days "
            "calendar arithmetic, truth-tellers/liars, and attribute-matching grids. Systematic elimination keeps "
            "you accurate under exam pressure."
        ),
        "key_concepts": [
            "Matrix / grid elimination tables (✓ and × marks)",
            "Clock hand angle calculations",
            "Calendar odd-day counting (365 mod 7 = 1; leap year = 2)",
            "Assuming a hypothesis and checking for contradictions in liar puzzles",
        ],
        "formulas": [
            {"label": "Clock hand angle", "expression": "|30H − 5.5M|", "note": "Take min(θ, 360 − θ) for smaller angle"},
            {"label": "Leap year rule", "expression": "Divisible by 4 (except century unless divisible by 400)", "note": "1900 is not leap; 2000 is leap"},
        ],
        "worked_examples": [
            {
                "problem": "At what angle are the hour and minute hands of a clock inclined at 3:30?",
                "steps": [
                    "Use Angle = |30H − 5.5M| with H = 3, M = 30.",
                    "= |30(3) − 5.5(30)| = |90 − 165| = 75°.",
                ],
                "answer": "75°",
            },
            {
                "problem": "If January 1, 2024 (a leap year) is a Monday, what day is January 1, 2025?",
                "steps": [
                    "A leap year adds 2 odd days (366 mod 7 = 2).",
                    "Monday + 2 days = Wednesday.",
                ],
                "answer": "Wednesday",
            },
        ],
        "tips": [
            "For calendar questions, check whether Feb 29 falls inside the date span before adding an extra odd day.",
            "For clock puzzles, if |30H − 5.5M| exceeds 180°, subtract it from 360° to get the interior angle.",
            "In matching puzzles, build a quick table instead of scribbling scattered notes.",
        ],
        "questions": [
            {
                "question": "At what smaller angle are the hands of a clock inclined at 3:30?",
                "option_a": "60°",
                "option_b": "75°",
                "option_c": "80°",
                "option_d": "90°",
                "correct_answer": "B",
                "explanation": "|30(3) − 5.5(30)| = |90 − 165| = 75°.",
                "difficulty_level": "Medium",
            },
            {
                "question": "If today is Tuesday, what day of the week will it be after 62 days?",
                "option_a": "Saturday",
                "option_b": "Sunday",
                "option_c": "Monday",
                "option_d": "Wednesday",
                "correct_answer": "C",
                "explanation": "62 mod 7 = 6 odd days. Tuesday + 6 days (same as −1 day) = Monday.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Which of the following is NOT a leap year?",
                "option_a": "1600",
                "option_b": "1900",
                "option_c": "2000",
                "option_d": "2024",
                "correct_answer": "B",
                "explanation": "Century years must be divisible by 400 to be leap years. 1900 is not divisible by 400.",
                "difficulty_level": "Easy",
            },
            {
                "question": "A says 'B is lying.' B says 'Exactly one of us is telling the truth.' Who tells the truth?",
                "option_a": "Both tell the truth",
                "option_b": "Both lie",
                "option_c": "A lies, B tells the truth",
                "option_d": "A tells the truth, B lies",
                "correct_answer": "C",
                "explanation": "If A were truthful, B would be lying—meaning 'exactly one of us is truthful' would be false, contradicting A being truthful. If A lies and B tells the truth: B's claim 'exactly one tells the truth' is true, and A falsely calls B a liar—completely consistent!",
                "difficulty_level": "Hard",
            },
        ],
    },
    {
        "slug": "statement-conclusion",
        "title": "Statement & Conclusion",
        "category": "Logical Reasoning",
        "description": "Evaluating implicit conclusions, avoiding assumptions, extreme qualifiers, and cause-effect links.",
        "difficulty_level": "Medium",
        "estimated_minutes": 18,
        "order_index": 8,
        "overview": (
            "Statement & Conclusion questions ask which conclusions logically and directly follow from a short "
            "statement—without importing outside opinions, stereotypes, or unstated assumptions. Watch carefully "
            "for extreme words like 'always', 'only', 'never', and 'all'."
        ),
        "key_concepts": [
            "Direct implication vs personal opinion or speculation",
            "Extreme words (only, always, never, everyone) usually invalidate conclusions unless stated",
            "Scope check: conclusion must stay within the subject & timeframe of the statement",
            "Distinguishing implicit necessity from mere possibility",
        ],
        "formulas": [
            {"label": "Validity test", "expression": "If statement is TRUE, must conclusion be TRUE?", "note": "If 'maybe', reject it"},
        ],
        "worked_examples": [
            {
                "problem": "Statement: 'Regular exercise improves cardiovascular health.' Conclusion I: 'People who exercise never get sick.' Conclusion II: 'Exercise has a positive effect on heart health.'",
                "steps": [
                    "Conclusion I uses the extreme word 'never'—too broad and unsupported.",
                    "Conclusion II directly paraphrases the statement.",
                ],
                "answer": "Only Conclusion II follows",
            },
            {
                "problem": "Statement: 'Company X increased remote-work flexibility and saw a 15% rise in employee retention.' Conclusion: 'Remote work can help Company X retain employees.'",
                "steps": [
                    "The cautious word 'can' matches the evidence without overgeneralizing to all companies.",
                ],
                "answer": "Follows",
            },
        ],
        "tips": [
            "Never assume a statement is talking about 'all' industries/people when it mentions only one.",
            "Compare adjectives: 'improves' does not mean 'eliminates all problems'.",
            "Read strictly as a judge evaluating evidence—stick to what is explicitly given.",
        ],
        "questions": [
            {
                "question": "Statement: 'Using solar panels reduces monthly electricity bills.' Which conclusion follows?",
                "option_a": "Solar panels eliminate electricity bills completely.",
                "option_b": "Every household has solar panels installed.",
                "option_c": "Solar panels can lower energy expenses.",
                "option_d": "Coal power plants will close next year.",
                "correct_answer": "C",
                "explanation": "Only option C stays faithfully within the claim 'reduces monthly electricity bills'.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Statement: 'Only students scoring above 85% are eligible for the scholarship.' Maya scored 82%. Which conclusion definitely follows?",
                "option_a": "Maya will drop out of college.",
                "option_b": "Maya is not eligible for this scholarship.",
                "option_c": "Maya failed her exams.",
                "option_d": "No student scored above 85%.",
                "correct_answer": "B",
                "explanation": "Because 82% is not above 85%, Maya does not meet the eligibility criterion.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Statement: 'City traffic increased sharply after the metro rail construction began.' Which conclusion is valid?",
                "option_a": "Metro rail should be permanently cancelled.",
                "option_b": "Metro construction is associated with increased city traffic.",
                "option_c": "Traffic will never improve again.",
                "option_d": "Buses are faster than metro trains.",
                "correct_answer": "B",
                "explanation": "Option B captures the stated link without adding unstated recommendations or extremes.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Statement: 'All candidates who cleared the coding round were invited for the HR interview.' Rahul was invited for the HR interview. What can we definitely conclude?",
                "option_a": "Rahul definitely cleared the coding round.",
                "option_b": "Rahul will definitely get the job offer.",
                "option_c": "Clearing the coding round is NOT stated as the only way to get an HR invite.",
                "option_d": "Rahul skipped the coding round.",
                "correct_answer": "C",
                "explanation": "All A→B does NOT guarantee B→A (converse error). Others might also receive HR invites.",
                "difficulty_level": "Hard",
            },
        ],
    },
]

VERBAL_TOPICS = [
    {
        "slug": "synonyms-antonyms",
        "title": "Synonyms & Antonyms",
        "category": "Verbal Ability",
        "description": "High-frequency placement vocabulary, root words, prefixes/suffixes, and tone elimination.",
        "difficulty_level": "Easy",
        "estimated_minutes": 20,
        "order_index": 1,
        "overview": (
            "Synonyms and Antonyms test vocabulary depth and contextual reasoning. Even when you encounter an "
            "unfamiliar word, you can narrow down the correct choice using word roots (bene-, mal-, chron-, luc-), "
            "part of speech, and positive/negative tone."
        ),
        "key_concepts": [
            "Common Greek/Latin roots: bene (good), mal (bad), omni (all), lucid (clear), brev (short)",
            "Matching part of speech between prompt word and answer",
            "Positive / neutral / negative connotation elimination",
            "Double-checking whether the prompt asks for SAME or OPPOSITE meaning",
        ],
        "formulas": [
            {"label": "Root clue: bene- vs mal-", "expression": "benevolent ↔ malevolent", "note": "Good-willed vs ill-willed"},
            {"label": "Root clue: a- / in- / un-", "expression": "Often negates meaning", "note": "e.g., coherent ↔ incoherent"},
        ],
        "worked_examples": [
            {
                "problem": "Choose the antonym of 'PRAGMATIC'.",
                "steps": [
                    "Pragmatic means practical and grounded in reality.",
                    "Among options like practical, idealistic, logical, efficient → opposite is 'idealistic'.",
                ],
                "answer": "Idealistic",
            },
            {
                "problem": "Choose the synonym of 'METICULOUS'.",
                "steps": [
                    "Meticulous describes extreme care and attention to detail.",
                    "Closest match is 'thorough'.",
                ],
                "answer": "Thorough",
            },
        ],
        "tips": [
            "Watch the bold instruction word—many errors come from picking a synonym when an antonym was requested.",
            "Eliminate options that are synonyms of EACH OTHER (if two choices mean the same thing, neither can be the unique answer).",
            "Group new vocabulary by root families instead of memorizing isolated lists.",
        ],
        "questions": [
            {
                "question": "Choose the word CLOSEST in meaning to 'CANDID':",
                "option_a": "Secretive",
                "option_b": "Frank",
                "option_c": "Harsh",
                "option_d": "Hesitant",
                "correct_answer": "B",
                "explanation": "'Candid' means truthful, honest, and straightforward; 'frank' is its closest synonym.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Choose the word OPPOSITE in meaning to 'EPHEMERAL':",
                "option_a": "Brief",
                "option_b": "Permanent",
                "option_c": "Fragile",
                "option_d": "Fading",
                "correct_answer": "B",
                "explanation": "'Ephemeral' means lasting for a very short time; its antonym is 'permanent'.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Choose the word CLOSEST in meaning to 'AMBIGUOUS':",
                "option_a": "Clear",
                "option_b": "Uncertain",
                "option_c": "Rigid",
                "option_d": "Prompt",
                "correct_answer": "B",
                "explanation": "'Ambiguous' means open to multiple interpretations or unclear; 'uncertain' is closest.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Choose the word OPPOSITE in meaning to 'BENEVOLENT':",
                "option_a": "Generous",
                "option_b": "Kind",
                "option_c": "Malevolent",
                "option_d": "Sympathetic",
                "correct_answer": "C",
                "explanation": "'Benevolent' (bene = good) means kind/well-meaning; 'malevolent' (mal = bad) means wishing harm.",
                "difficulty_level": "Medium",
            },
        ],
    },
    {
        "slug": "sentence-correction",
        "title": "Sentence Correction",
        "category": "Verbal Ability",
        "description": "Subject-verb agreement, modifier placement, parallelism, verb tenses, and conciseness.",
        "difficulty_level": "Medium",
        "estimated_minutes": 22,
        "order_index": 2,
        "overview": (
            "Sentence Correction evaluates your command of standard written English. Rather than relying purely on "
            "'what sounds right', systematically check five pillars: Subject-Verb Agreement, Tense consistency, "
            "Pronoun clarity, Parallelism, and Modifiers."
        ),
        "key_concepts": [
            "Subject-verb agreement with 'neither...nor', 'each', 'everyone', and prepositional phrases",
            "Parallel structure in lists and comparisons",
            "Dangling and misplaced modifiers",
            "Correct idiomatic prepositions and concise phrasing",
        ],
        "formulas": [
            {"label": "Neither...nor / Either...or", "expression": "Verb agrees with nearest subject", "note": "Neither the manager nor the employees were..."},
            {"label": "Parallelism rule", "expression": "Match grammatical form", "note": "reading, writing, and coding (all -ing)"},
        ],
        "worked_examples": [
            {
                "problem": "Correct the sentence: 'She enjoys to swim, hiking, and to cycle.'",
                "steps": [
                    "Items in a list must use the same grammatical form.",
                    "Change all three to gerunds (-ing): swimming, hiking, and cycling.",
                ],
                "answer": "She enjoys swimming, hiking, and cycling.",
            },
            {
                "problem": "Correct: 'The quality of these products are excellent.'",
                "steps": [
                    "Main subject is 'quality' (singular), NOT 'products'.",
                    "Use singular verb 'is'.",
                ],
                "answer": "The quality of these products is excellent.",
            },
        ],
        "tips": [
            "Mentally cross out prepositional phrases ('of the students', 'along with his friends') to find the true subject.",
            "When two choices are both grammatically correct, prefer the more concise, direct one.",
            "Check tense markers like 'since', 'by next year', and 'yesterday'.",
        ],
        "questions": [
            {
                "question": "Choose the grammatically correct sentence:",
                "option_a": "Neither the manager nor the employees was informed.",
                "option_b": "Neither the manager nor the employees were informed.",
                "option_c": "Neither the manager or the employees were informed.",
                "option_d": "Neither the manager nor the employees has informed.",
                "correct_answer": "B",
                "explanation": "With 'neither...nor', the verb agrees with the closer subject ('employees' → 'were').",
                "difficulty_level": "Easy",
            },
            {
                "question": "Select the best version: 'He is senior than me by two years.'",
                "option_a": "He is senior than me by two years.",
                "option_b": "He is more senior than I by two years.",
                "option_c": "He is senior to me by two years.",
                "option_d": "He is senior from me by two years.",
                "correct_answer": "C",
                "explanation": "Latin comparatives (senior, junior, superior, inferior, prior) take 'to', not 'than'.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Choose the sentence with correct parallelism:",
                "option_a": "The role requires coding, testing, and to document APIs.",
                "option_b": "The role requires coding, testing, and documenting APIs.",
                "option_c": "The role requires to code, testing, and API documentation.",
                "option_d": "The role requires coding, to test, and documenting APIs.",
                "correct_answer": "B",
                "explanation": "All three items use matching -ing gerund forms: coding, testing, and documenting.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Choose the correct sentence:",
                "option_a": "Hardly had the train left when it started raining.",
                "option_b": "Hardly had the train left than it started raining.",
                "option_c": "Hardly the train had left when it started raining.",
                "option_d": "Hardly had the train left then it started raining.",
                "correct_answer": "A",
                "explanation": "'Hardly/scarcely' pairs with 'when' and triggers subject-auxiliary inversion ('had the train left').",
                "difficulty_level": "Hard",
            },
        ],
    },
    {
        "slug": "error-spotting",
        "title": "Error Spotting",
        "category": "Verbal Ability",
        "description": "Identifying subtle grammar, article, preposition, tense, and pronoun errors in split sentences.",
        "difficulty_level": "Medium",
        "estimated_minutes": 20,
        "order_index": 3,
        "overview": (
            "Error Spotting splits a sentence into parts and asks which segment breaks a rule of standard English. "
            "Scanning systematically for verb forms, singular/plural nouns, prepositions, and articles spots errors "
            "much faster than re-reading passively."
        ),
        "key_concepts": [
            "Singular indefinite pronouns: each, every, everyone, somebody, neither",
            "Countable vs uncountable nouns (fewer vs less; many vs much; information/advice have no plural -s)",
            "Conditional clauses (If I were..., If he had studied...)",
            "Redundancy traps ('return back', 'repeat again', 'discuss about')",
        ],
        "formulas": [
            {"label": "Few vs Little", "expression": "fewer/many → countable | less/much → uncountable", "note": "fewer mistakes, less time"},
            {"label": "Preposition trap", "expression": "discuss / enter / comprise take NO extra preposition", "note": "Avoid 'discuss about'"},
        ],
        "worked_examples": [
            {
                "problem": "Spot the error: 'Each of the candidates / have submitted / their resume / on time.'",
                "steps": [
                    "Subject is 'Each' (singular), despite plural 'candidates'.",
                    "Verb must be singular 'has submitted'.",
                ],
                "answer": "have submitted → has submitted",
            },
            {
                "problem": "Spot the error: 'She gave me / many useful / advices / before the interview.'",
                "steps": [
                    "'Advice' is an uncountable noun in English—never pluralized.",
                    "Replace with 'pieces of advice' or 'much useful advice'.",
                ],
                "answer": "advices → advice",
            },
        ],
        "tips": [
            "Check verbs right after 'one of the...', 'each of the...', and 'the number of...'.",
            "Spot 'return back', 'repeat again', 'revert back', and 'discuss about' immediately as redundancies.",
            "Remember 'a number of' takes a plural verb, while 'the number of' takes a singular verb.",
        ],
        "questions": [
            {
                "question": "Find the part with an error: 'Each of the candidates / have submitted / the form / before the deadline.'",
                "option_a": "Each of the candidates",
                "option_b": "have submitted",
                "option_c": "the form",
                "option_d": "before the deadline",
                "correct_answer": "B",
                "explanation": "'Each' is singular, so it requires 'has submitted' rather than 'have submitted'.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Find the error: 'We discussed about / the new architecture / during our morning / stand-up meeting.'",
                "option_a": "We discussed about",
                "option_b": "the new architecture",
                "option_c": "during our morning",
                "option_d": "stand-up meeting",
                "correct_answer": "A",
                "explanation": "'Discuss' is transitive and does not take 'about'. It should be 'We discussed the new architecture'.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Find the error: 'The number of applicants / for the role / have doubled / this year.'",
                "option_a": "The number of applicants",
                "option_b": "for the role",
                "option_c": "have doubled",
                "option_d": "this year",
                "correct_answer": "C",
                "explanation": "'The number of...' takes a singular verb ('has doubled'), unlike 'A number of...'.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Find the error: 'There are / less errors / in the second release / than the first.'",
                "option_a": "There are",
                "option_b": "less errors",
                "option_c": "in the second release",
                "option_d": "than the first",
                "correct_answer": "B",
                "explanation": "'Errors' is countable, so use 'fewer errors' instead of 'less errors'.",
                "difficulty_level": "Medium",
            },
        ],
    },
    {
        "slug": "reading-comprehension",
        "title": "Reading Comprehension",
        "category": "Verbal Ability",
        "description": "Main idea identification, author's tone, inference rules, and detail retrieval strategies.",
        "difficulty_level": "Medium",
        "estimated_minutes": 25,
        "order_index": 4,
        "overview": (
            "Reading Comprehension (RC) rewards structured reading over speed-skimming blindly. Map the main "
            "claim of each paragraph as you read, notice pivot words ('however', 'although', 'therefore'), and "
            "eliminate choices that are too extreme or unsupported by the passage."
        ),
        "key_concepts": [
            "Identifying main idea vs supporting examples",
            "Author's tone: neutral/analytical, supportive, critical, cautious, nostalgic",
            "Valid inference (must be backed by text) vs outside extrapolation",
            "Transition signposts: 'however', 'nevertheless', 'consequently', 'moreover'",
        ],
        "formulas": [
            {"label": "Passage map rule", "expression": "First sentence + pivot words + concluding line", "note": "Captures ~80% of structure"},
        ],
        "worked_examples": [
            {
                "problem": "Passage: 'Remote work cuts commute stress, yet teams report weaker spontaneous mentoring. Many firms therefore adopt hybrid schedules.' What is the main idea?",
                "steps": [
                    "Sentence 1 gives a benefit and a drawback of remote work.",
                    "Sentence 2 gives the resulting compromise (hybrid schedules).",
                ],
                "answer": "Firms adopt hybrid schedules to balance remote-work benefits and mentoring needs.",
            },
            {
                "problem": "What tone does the author use in the passage above?",
                "steps": [
                    "Both pros and cons are presented calmly without emotional adjectives.",
                ],
                "answer": "Balanced and analytical",
            },
        ],
        "tips": [
            "Preview the questions first (without reading all 4 options) to know what details to hunt for.",
            "Avoid answers with 'always', 'only', or 'prove' unless the passage states them directly.",
            "Never pick an answer just because it repeats a buzzword from the passage—check the whole sentence meaning.",
        ],
        "questions": [
            {
                "question": "Passage: 'Automated code reviews catch style and common bug patterns quickly, allowing engineers to focus on architecture and design trade-offs rather than repetitive checks.' What does the author suggest?",
                "option_a": "Automated tools should replace software engineers entirely.",
                "option_b": "Automation frees engineers for higher-level engineering decisions.",
                "option_c": "Design trade-offs are less important than style checks.",
                "option_d": "Manual reviews never find any bugs.",
                "correct_answer": "B",
                "explanation": "The passage states automated checks let engineers focus on architecture and design trade-offs.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Passage: 'Although electric buses carry higher upfront costs, their lower fuel and maintenance expenses often make them cheaper over a decade.' Which tone best describes the author?",
                "option_a": "Sarcastic",
                "option_b": "Objective and pragmatic",
                "option_c": "Hostile",
                "option_d": "Alarmist",
                "correct_answer": "B",
                "explanation": "The author weighs upfront cost against long-term savings neutrally and practically.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Passage: 'While open-source libraries accelerate product development, teams must actively monitor dependencies for security vulnerabilities and licensing terms.' What is a valid inference?",
                "option_a": "Open-source software is unsafe and should be banned.",
                "option_b": "Speed gains from open-source code come with maintenance responsibilities.",
                "option_c": "Proprietary code has zero vulnerabilities.",
                "option_d": "Developers should never update dependencies.",
                "correct_answer": "B",
                "explanation": "The passage highlights both the benefit (faster development) and the ongoing obligation (monitoring security/licenses).",
                "difficulty_level": "Medium",
            },
            {
                "question": "Which transition word signals a direct contrast to the previous idea in a passage?",
                "option_a": "Furthermore",
                "option_b": "Consequently",
                "option_c": "Nevertheless",
                "option_d": "Similarly",
                "correct_answer": "C",
                "explanation": "'Nevertheless' introduces a contrasting point; the others show addition, result, or similarity.",
                "difficulty_level": "Easy",
            },
        ],
    },
    {
        "slug": "fill-in-the-blanks",
        "title": "Fill in the Blanks",
        "category": "Verbal Ability",
        "description": "Contextual vocabulary, collocations, prepositions, and logical contrast/support clues.",
        "difficulty_level": "Easy",
        "estimated_minutes": 18,
        "order_index": 5,
        "overview": (
            "Fill in the Blanks items test both grammar and contextual logic. Look for signal words before and "
            "after the blank: contrast words ('but', 'despite', 'although') flip the tone, while support words "
            "('and', 'because', 'thus') keep the same tone."
        ),
        "key_concepts": [
            "Tone prediction: positive vs negative word needed before reading choices",
            "Contrast triggers vs cause-effect triggers",
            "Common verb + preposition collocations (comply with, keen on, abstain from)",
            "Double-blank elimination (solve the easier blank first)",
        ],
        "formulas": [
            {"label": "Collocation examples", "expression": "comply WITH | rely ON | fond OF | immune TO", "note": "Memorize frequent pairs"},
        ],
        "worked_examples": [
            {
                "problem": "Although the task looked daunting at first, her ___ approach helped the team finish early.",
                "steps": [
                    "'Although' signals contrast with 'daunting'.",
                    "The team finished early → positive adjective like 'methodical' or 'systematic' fits best.",
                ],
                "answer": "methodical",
            },
            {
                "problem": "All employees must comply ___ the company's data protection policy.",
                "steps": [
                    "Standard collocation for 'comply' is 'with'.",
                ],
                "answer": "with",
            },
        ],
        "tips": [
            "Predict your own word for the blank BEFORE looking at the four options to avoid distractors.",
            "Check grammar fit immediately (noun vs adjective vs adverb).",
            "For double-blank items, eliminate any option where even one word fails.",
        ],
        "questions": [
            {
                "question": "Despite the sudden outage, the engineering team remained ___ and restored service in 20 minutes.",
                "option_a": "panicked",
                "option_b": "composed",
                "option_c": "indifferent",
                "option_d": "reckless",
                "correct_answer": "B",
                "explanation": "'Despite' signals a contrast to crisis; restoring service quickly matches 'composed' (calm and focused).",
                "difficulty_level": "Easy",
            },
            {
                "question": "She insisted ___ reviewing every test case before the final deployment.",
                "option_a": "at",
                "option_b": "on",
                "option_c": "for",
                "option_d": "with",
                "correct_answer": "B",
                "explanation": "The correct collocation is 'insist on + gerund/noun'.",
                "difficulty_level": "Easy",
            },
            {
                "question": "The speaker's explanation was so ___ that even beginners understood the algorithm immediately.",
                "option_a": "convoluted",
                "option_b": "lucid",
                "option_c": "cryptic",
                "option_d": "vague",
                "correct_answer": "B",
                "explanation": "Since even beginners understood immediately, the explanation was clear—i.e., 'lucid'.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Because the evidence was ___, the panel decided to ___ the hearing until more data arrived.",
                "option_a": "conclusive ... cancel",
                "option_b": "insufficient ... adjourn",
                "option_c": "abundant ... postpone",
                "option_d": "missing ... approve",
                "correct_answer": "B",
                "explanation": "Needing more data means evidence was 'insufficient', so the panel would 'adjourn' (temporarily suspend) the hearing.",
                "difficulty_level": "Hard",
            },
        ],
    },
    {
        "slug": "para-jumbles",
        "title": "Para Jumbles",
        "category": "Verbal Ability",
        "description": "Ordering shuffled sentences using opening clues, pronouns, chronological flow, and mandatory pairs.",
        "difficulty_level": "Hard",
        "estimated_minutes": 25,
        "order_index": 6,
        "overview": (
            "Para Jumbles ask you to reconstruct a coherent paragraph from jumbled sentences. Rather than trying "
            "all 24 permutations blindly, locate the independent opening sentence, link mandatory pairs using "
            "pronouns and demonstratives ('this', 'these', 'such', 'they'), and confirm the concluding wrap-up."
        ),
        "key_concepts": [
            "Opening sentences introduce a topic independently (no starting pronouns like 'he', 'they', 'however')",
            "Noun → Pronoun linkage (full name first, 'she/he/it' later)",
            "Chronological and cause-effect progression",
            "Acronym expansion (full form before abbreviation)",
            "Eliminating options using guaranteed mandatory pairs",
        ],
        "formulas": [
            {"label": "Link test", "expression": "Intro (Noun) → Detail (Pronoun/This) → Contrast (However) → Conclusion (Thus)", "note": "Classic 4-sentence flow"},
        ],
        "worked_examples": [
            {
                "problem": "Order: (P) Thus, teams ship faster with fewer bugs. (Q) Automated testing verifies code after every commit. (R) It catches regressions before they reach users.",
                "steps": [
                    "Q introduces 'Automated testing' independently.",
                    "R uses 'It' referring directly back to 'Automated testing'.",
                    "P starts with 'Thus', concluding the paragraph.",
                ],
                "answer": "Q - R - P",
            },
            {
                "problem": "Order: (A) She later founded a robotics lab. (B) Dr. Rao earned her PhD in 2016. (C) Today the lab mentors 40 students.",
                "steps": [
                    "B introduces full name 'Dr. Rao' and earliest date (2016).",
                    "A uses pronoun 'She' and 'later'.",
                    "C shifts to 'Today' and 'the lab'.",
                ],
                "answer": "B - A - C",
            },
        ],
        "tips": [
            "Spot ONE undeniable mandatory pair (e.g., R→P) and immediately cross out every option that breaks it.",
            "Watch articles: 'a problem' introduces it for the first time; 'the problem' refers back to it.",
            "Read your chosen final order aloud in your head—smooth transitions confirm your answer.",
        ],
        "questions": [
            {
                "question": "Arrange into a coherent paragraph:\n(P) As a result, customers experienced fewer delays.\n(Q) The company upgraded its sorting centers with sensors.\n(R) These devices detected misrouted packages instantly.",
                "option_a": "P - Q - R",
                "option_b": "Q - R - P",
                "option_c": "R - Q - P",
                "option_d": "Q - P - R",
                "correct_answer": "B",
                "explanation": "Q introduces 'sensors'; R refers to 'These devices'; P concludes with 'As a result'. Order: Q-R-P.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Arrange into a coherent paragraph:\n(P) However, over-reliance on them without understanding fundamentals hurts problem solving.\n(Q) Modern AI coding assistants boost developer productivity.\n(R) Therefore, learners should balance tool usage with core practice.",
                "option_a": "Q - P - R",
                "option_b": "P - Q - R",
                "option_c": "Q - R - P",
                "option_d": "R - Q - P",
                "correct_answer": "A",
                "explanation": "Q introduces the topic; P contrasts with 'However'; R concludes with 'Therefore'. Order: Q-P-R.",
                "difficulty_level": "Easy",
            },
            {
                "question": "Arrange into a coherent paragraph:\n(P) He applied that principle to design lightweight bridges.\n(Q) In 1950, the engineer studied triangular truss strength.\n(R) Those bridges remain structurally sound even today.\n(S) His findings challenged older rectangular designs.",
                "option_a": "Q - S - P - R",
                "option_b": "S - Q - P - R",
                "option_c": "Q - P - R - S",
                "option_d": "P - Q - S - R",
                "correct_answer": "A",
                "explanation": "Q sets the 1950 start; S refers to 'His findings'; P applies 'that principle' to bridges; R closes with 'Those bridges'.",
                "difficulty_level": "Medium",
            },
            {
                "question": "Which sentence is LEAST likely to be the opening sentence of a paragraph?",
                "option_a": "Solar microgrids are transforming rural electrification.",
                "option_b": "Therefore, governments should fund grid storage research.",
                "option_c": "Clean energy adoption accelerated sharply over the past decade.",
                "option_d": "Many coastal towns face frequent power disruptions during storms.",
                "correct_answer": "B",
                "explanation": "'Therefore' signals a conclusion that depends on prior premises, making it unsuitable as an opening line.",
                "difficulty_level": "Medium",
            },
        ],
    },
]
