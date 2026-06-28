from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from http import cookies
import hashlib
import json
import os
import secrets
import sqlite3
import time


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "placement_prep.db")
STATIC_DIR = os.path.abspath(os.path.join(BASE_DIR, "static"))
SESSIONS = {}


QUESTION_BANK = [
    {
        "category": "aptitude",
        "topic": "Percentages",
        "question": "A student scored 72 marks out of 90. What is the percentage?",
        "options": ["72%", "75%", "80%", "82%"],
        "answer": "80%",
        "explanation": "Percentage = (72 / 90) x 100 = 80%.",
    },
    {
        "category": "aptitude",
        "topic": "Profit and Loss",
        "question": "An item is bought for 500 and sold for 625. Find the profit percentage.",
        "options": ["20%", "22%", "25%", "30%"],
        "answer": "25%",
        "explanation": "Profit = 125. Profit percentage = (125 / 500) x 100 = 25%.",
    },
    {
        "category": "reasoning",
        "topic": "Series",
        "question": "Find the next number: 2, 6, 12, 20, 30, ?",
        "options": ["36", "40", "42", "44"],
        "answer": "42",
        "explanation": "The differences are 4, 6, 8, 10, so the next difference is 12. 30 + 12 = 42.",
    },
    {
        "category": "reasoning",
        "topic": "Coding-Decoding",
        "question": "If CAT is coded as DBU, how is DOG coded?",
        "options": ["EPH", "EPI", "FQH", "COF"],
        "answer": "EPH",
        "explanation": "Each letter is shifted by one: D->E, O->P, G->H.",
    },
    {
        "category": "technical",
        "topic": "Data Structures",
        "question": "Which data structure follows LIFO order?",
        "options": ["Queue", "Stack", "Graph", "Tree"],
        "answer": "Stack",
        "explanation": "A stack follows Last In, First Out order.",
    },
    {
        "category": "technical",
        "topic": "Databases",
        "question": "Which SQL command is used to remove rows from a table while keeping the table?",
        "options": ["DROP", "DELETE", "ALTER", "CREATE"],
        "answer": "DELETE",
        "explanation": "DELETE removes records. DROP removes the table itself.",
    },
    {
        "category": "coding",
        "topic": "Complexity",
        "question": "What is the time complexity of binary search on a sorted array?",
        "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
        "answer": "O(log n)",
        "explanation": "Binary search halves the search space at every step, giving O(log n).",
    },
    {
        "category": "coding",
        "topic": "Python",
        "question": "Which keyword is used to define a function in Python?",
        "options": ["func", "define", "def", "lambda"],
        "answer": "def",
        "explanation": "Python uses the def keyword for named function definitions.",
    },
]

QUESTION_BANK.extend(
    [
        {
            "category": "aptitude",
            "topic": "Ratio and Proportion",
            "question": "If A:B = 2:3 and B:C = 6:7, what is A:C?",
            "options": ["2:7", "4:7", "3:7", "7:4"],
            "answer": "4:7",
            "explanation": "Make B equal in both ratios. A:B = 4:6 and B:C = 6:7, so A:C = 4:7.",
        },
        {
            "category": "aptitude",
            "topic": "Time and Work",
            "question": "A can finish a task in 10 days and B in 15 days. Together, how many days do they need?",
            "options": ["5", "6", "8", "12"],
            "answer": "6",
            "explanation": "Together they complete 1/10 + 1/15 = 1/6 of the work per day, so they need 6 days.",
        },
        {
            "category": "aptitude",
            "topic": "Simple Interest",
            "question": "Find the simple interest on 4000 at 10% per annum for 2 years.",
            "options": ["400", "600", "800", "1000"],
            "answer": "800",
            "explanation": "SI = PRT/100 = 4000 x 10 x 2 / 100 = 800.",
        },
        {
            "category": "reasoning",
            "topic": "Blood Relations",
            "question": "Pointing to a woman, Ravi says, 'She is my mother's only daughter.' Who is she?",
            "options": ["Ravi's sister", "Ravi's mother", "Ravi's aunt", "Ravi's cousin"],
            "answer": "Ravi's sister",
            "explanation": "Mother's only daughter means Ravi's sister, unless Ravi is the daughter. Here Ravi is male.",
        },
        {
            "category": "reasoning",
            "topic": "Direction Sense",
            "question": "A person walks 5 km north, turns right and walks 3 km. Which direction is he facing?",
            "options": ["North", "South", "East", "West"],
            "answer": "East",
            "explanation": "Turning right from north points toward east.",
        },
        {
            "category": "reasoning",
            "topic": "Syllogisms",
            "question": "All engineers are graduates. Some graduates are coders. Which conclusion is definitely true?",
            "options": ["All coders are engineers", "Some engineers are coders", "All engineers are graduates", "No graduate is coder"],
            "answer": "All engineers are graduates",
            "explanation": "Only the statement 'All engineers are graduates' is directly guaranteed.",
        },
        {
            "category": "technical",
            "topic": "Operating Systems",
            "question": "Which scheduling algorithm gives CPU to the process with the smallest burst time first?",
            "options": ["FCFS", "SJF", "Round Robin", "Priority only"],
            "answer": "SJF",
            "explanation": "Shortest Job First chooses the process with the smallest execution time.",
        },
        {
            "category": "technical",
            "topic": "Computer Networks",
            "question": "Which protocol is commonly used to load web pages securely?",
            "options": ["HTTP", "HTTPS", "FTP", "SMTP"],
            "answer": "HTTPS",
            "explanation": "HTTPS is HTTP with encryption using TLS, commonly used for secure web pages.",
        },
        {
            "category": "coding",
            "topic": "Loops",
            "question": "Which loop is best when the number of iterations is known?",
            "options": ["for loop", "while loop", "do while loop", "recursive loop"],
            "answer": "for loop",
            "explanation": "A for loop is usually preferred when iteration count or collection traversal is known.",
        },
        {
            "category": "coding",
            "topic": "Arrays",
            "question": "What is the index of the first element in most programming arrays?",
            "options": ["0", "1", "-1", "Depends only on RAM"],
            "answer": "0",
            "explanation": "Most languages such as C, Java, JavaScript, and Python use zero-based indexing.",
        },
        {
            "category": "coding",
            "topic": "Functions",
            "question": "Why are functions used in programming?",
            "options": ["To avoid code reuse", "To organize reusable logic", "To slow programs", "To delete variables"],
            "answer": "To organize reusable logic",
            "explanation": "Functions help split code into reusable, testable blocks.",
        },
    ]
)

LEARNING_MODULES = {
    "aptitude": [
        {
            "id": "apt_percentages",
            "title": "Percentages",
            "level": "Module 1",
            "duration": "20 min",
            "explanation": [
                "Percentage means a value out of 100. It is used in marks, discounts, profit, loss, interest, and placement aptitude questions.",
                "Use: Percentage = (part / whole) x 100. To find a value from a percentage, use Value = (percentage / 100) x total.",
                "Common conversions: 1/2 = 50%, 1/4 = 25%, 3/4 = 75%, 1/5 = 20%, 1/10 = 10%.",
            ],
            "example": "If a student gets 36 out of 45, percentage = 36/45 x 100 = 80%.",
            "practice": [
                {
                    "question": "What is 30% of 250?",
                    "options": ["65", "70", "75", "80"],
                    "answer": "75",
                    "explanation": "30% of 250 = 30/100 x 250 = 75.",
                },
                {
                    "question": "A price increases from 400 to 500. What is the percentage increase?",
                    "options": ["20%", "25%", "30%", "40%"],
                    "answer": "25%",
                    "explanation": "Increase = 100. Percentage increase = 100/400 x 100 = 25%.",
                },
                {
                    "question": "45 is what percentage of 60?",
                    "options": ["60%", "65%", "70%", "75%"],
                    "answer": "75%",
                    "explanation": "45/60 x 100 = 75%.",
                },
            ],
        },
        {
            "id": "apt_ratio",
            "title": "Ratio and Proportion",
            "level": "Module 2",
            "duration": "25 min",
            "explanation": [
                "A ratio compares two quantities. If boys:girls = 2:3, total parts = 5.",
                "In proportion questions, make the common term equal before comparing the outer values.",
                "Ratio questions are common in placement tests because they check simplification and comparison speed.",
            ],
            "example": "If A:B = 2:3 and total is 50, A = 2/5 x 50 = 20 and B = 30.",
            "practice": [
                {
                    "question": "Divide 120 in the ratio 2:3.",
                    "options": ["48 and 72", "40 and 80", "60 and 60", "50 and 70"],
                    "answer": "48 and 72",
                    "explanation": "Total parts = 5. First share = 2/5 x 120 = 48, second = 72.",
                },
                {
                    "question": "If 5 pens cost 100, what is the cost of 8 pens?",
                    "options": ["120", "140", "160", "180"],
                    "answer": "160",
                    "explanation": "One pen costs 20, so 8 pens cost 160.",
                },
                {
                    "question": "Simplify the ratio 18:24.",
                    "options": ["2:3", "3:4", "4:3", "6:8"],
                    "answer": "3:4",
                    "explanation": "Divide both terms by 6. 18:24 = 3:4.",
                },
            ],
        },
        {
            "id": "apt_time_work",
            "title": "Time and Work",
            "level": "Module 3",
            "duration": "25 min",
            "explanation": [
                "Time and work questions use the idea of work done per day.",
                "If A completes work in 10 days, A's one-day work is 1/10.",
                "When people work together, add their one-day work values.",
            ],
            "example": "A takes 6 days and B takes 12 days. Together: 1/6 + 1/12 = 1/4, so they need 4 days.",
            "practice": [
                {
                    "question": "A can do work in 8 days. What is A's one-day work?",
                    "options": ["1/4", "1/6", "1/8", "8"],
                    "answer": "1/8",
                    "explanation": "One-day work is reciprocal of total days: 1/8.",
                },
                {
                    "question": "A takes 12 days and B takes 12 days. Together they need:",
                    "options": ["4 days", "6 days", "8 days", "12 days"],
                    "answer": "6 days",
                    "explanation": "1/12 + 1/12 = 1/6, so they need 6 days.",
                },
                {
                    "question": "If 4 workers finish a job in 5 days, how many worker-days are needed?",
                    "options": ["9", "20", "25", "45"],
                    "answer": "20",
                    "explanation": "Worker-days = workers x days = 4 x 5 = 20.",
                },
            ],
        },
        {
            "id": "apt_interest",
            "title": "Simple Interest",
            "level": "Module 4",
            "duration": "20 min",
            "explanation": [
                "Simple interest is calculated only on the original principal amount.",
                "Formula: SI = P x R x T / 100, where P is principal, R is rate, and T is time.",
                "Amount = Principal + Simple Interest.",
            ],
            "example": "For P = 5000, R = 8%, T = 2 years, SI = 5000 x 8 x 2 / 100 = 800.",
            "practice": [
                {
                    "question": "Find SI on 2000 at 5% for 3 years.",
                    "options": ["100", "200", "300", "500"],
                    "answer": "300",
                    "explanation": "SI = 2000 x 5 x 3 / 100 = 300.",
                },
                {
                    "question": "If principal is 1000 and SI is 100, amount is:",
                    "options": ["900", "1000", "1100", "1200"],
                    "answer": "1100",
                    "explanation": "Amount = Principal + SI = 1000 + 100 = 1100.",
                },
                {
                    "question": "In SI formula, R stands for:",
                    "options": ["Ratio", "Rate", "Result", "Rupees"],
                    "answer": "Rate",
                    "explanation": "R means rate of interest per annum.",
                },
            ],
        },
    ],
    "reasoning": [
        {
            "id": "rea_series",
            "title": "Number Series",
            "level": "Module 1",
            "duration": "20 min",
            "explanation": [
                "Series questions ask you to find the hidden pattern between numbers.",
                "Check differences, multiplication, squares, cubes, alternate patterns, and prime numbers.",
                "Write the gap between terms first. Most placement series become easy after that.",
            ],
            "example": "3, 6, 11, 18, 27 has differences 3, 5, 7, 9, so next difference is 11 and answer is 38.",
            "practice": [
                {
                    "question": "Find next: 5, 10, 20, 40, ?",
                    "options": ["45", "60", "80", "100"],
                    "answer": "80",
                    "explanation": "Each number is multiplied by 2.",
                },
                {
                    "question": "Find next: 1, 4, 9, 16, ?",
                    "options": ["20", "24", "25", "36"],
                    "answer": "25",
                    "explanation": "These are squares: 1, 2^2, 3^2, 4^2, so next is 5^2 = 25.",
                },
                {
                    "question": "Find next: 2, 5, 10, 17, ?",
                    "options": ["24", "25", "26", "28"],
                    "answer": "26",
                    "explanation": "Differences are 3, 5, 7, so next difference is 9. Answer = 26.",
                },
            ],
        },
        {
            "id": "rea_directions",
            "title": "Direction Sense",
            "level": "Module 2",
            "duration": "20 min",
            "explanation": [
                "Direction questions test your ability to track movement on north, south, east, and west.",
                "Draw a small compass before solving. Up is north, down is south, right is east, left is west.",
                "After every turn, update the facing direction first, then apply the distance.",
            ],
            "example": "Facing north and turning right means facing east. Facing east and turning right means facing south.",
            "practice": [
                {
                    "question": "If you face east and turn left, which direction do you face?",
                    "options": ["North", "South", "East", "West"],
                    "answer": "North",
                    "explanation": "Left from east is north.",
                },
                {
                    "question": "A person walks 4 km south, then 3 km east. Which direction is he from the starting point?",
                    "options": ["North-East", "South-East", "South-West", "North-West"],
                    "answer": "South-East",
                    "explanation": "He moved down and right from the start, so he is south-east.",
                },
                {
                    "question": "Opposite of west is:",
                    "options": ["North", "South", "East", "West"],
                    "answer": "East",
                    "explanation": "East and west are opposite directions.",
                },
            ],
        },
        {
            "id": "rea_coding",
            "title": "Coding and Decoding",
            "level": "Module 3",
            "duration": "25 min",
            "explanation": [
                "Coding-decoding questions replace letters or numbers using a hidden rule.",
                "Common rules include shifting letters, reversing words, adding positions, or replacing vowels.",
                "Write alphabet positions A=1, B=2, C=3 when the pattern is not obvious.",
            ],
            "example": "If CAT becomes DBU, each letter is shifted by +1.",
            "practice": [
                {
                    "question": "If BAT = CBU, then HEN = ?",
                    "options": ["IFO", "IDM", "GDM", "JFO"],
                    "answer": "IFO",
                    "explanation": "Each letter is shifted by +1: H->I, E->F, N->O.",
                },
                {
                    "question": "If CODE is written as EDOC, what is JAVA?",
                    "options": ["AVAJ", "WXYZ", "KBWB", "AJAV"],
                    "answer": "AVAJ",
                    "explanation": "The word is reversed.",
                },
                {
                    "question": "Alphabet position of D is:",
                    "options": ["2", "3", "4", "5"],
                    "answer": "4",
                    "explanation": "A=1, B=2, C=3, D=4.",
                },
            ],
        },
        {
            "id": "rea_syllogism",
            "title": "Syllogisms",
            "level": "Module 4",
            "duration": "25 min",
            "explanation": [
                "Syllogisms test logical conclusions from given statements.",
                "Do not use outside knowledge. Accept only what follows from the statements.",
                "Use circles or simple diagrams for all, some, and no relations.",
            ],
            "example": "All cats are animals. Some animals are pets. You cannot conclude that some cats are pets.",
            "practice": [
                {
                    "question": "All roses are flowers. Some flowers fade. What is definitely true?",
                    "options": ["All roses fade", "All roses are flowers", "No flower fades", "Some roses fade"],
                    "answer": "All roses are flowers",
                    "explanation": "That is directly given. Other options are not guaranteed.",
                },
                {
                    "question": "No pens are pencils. Some pencils are erasers. Which is certain?",
                    "options": ["Some pens are erasers", "No pens are pencils", "All erasers are pencils", "All pens are erasers"],
                    "answer": "No pens are pencils",
                    "explanation": "Only the original no-relation is guaranteed.",
                },
                {
                    "question": "In syllogism, outside real-world knowledge should be:",
                    "options": ["Used always", "Ignored", "Mixed with facts", "Preferred"],
                    "answer": "Ignored",
                    "explanation": "Only the given statements matter.",
                },
            ],
        },
    ],
    "technical": [
        {
            "id": "tec_ds",
            "title": "Data Structures",
            "level": "Module 1",
            "duration": "30 min",
            "explanation": [
                "Data structures organize data so programs can access and modify it efficiently.",
                "Arrays are useful for indexed access, stacks follow LIFO, queues follow FIFO, and trees represent hierarchy.",
                "Placement interviews often ask when to use each structure and the time complexity of basic operations.",
            ],
            "example": "Undo operations use a stack because the last action is reversed first.",
            "practice": [
                {
                    "question": "Queue follows:",
                    "options": ["LIFO", "FIFO", "Random order", "Tree order"],
                    "answer": "FIFO",
                    "explanation": "Queue means First In, First Out.",
                },
                {
                    "question": "Which structure is best for recursion call tracking?",
                    "options": ["Stack", "Queue", "Graph", "Table"],
                    "answer": "Stack",
                    "explanation": "Function calls are managed through a call stack.",
                },
                {
                    "question": "Array access by index is usually:",
                    "options": ["O(1)", "O(n)", "O(log n)", "O(n^2)"],
                    "answer": "O(1)",
                    "explanation": "Index access is constant time in arrays.",
                },
            ],
        },
        {
            "id": "tec_dbms",
            "title": "DBMS and SQL",
            "level": "Module 2",
            "duration": "30 min",
            "explanation": [
                "A DBMS stores and manages structured data. SQL is used to query relational databases.",
                "Important SQL commands include SELECT, INSERT, UPDATE, DELETE, CREATE, and JOIN.",
                "Normalization reduces duplicate data and improves consistency.",
            ],
            "example": "SELECT name FROM students WHERE branch = 'CSE'; retrieves CSE student names.",
            "practice": [
                {
                    "question": "Which SQL command reads data?",
                    "options": ["SELECT", "DELETE", "DROP", "ALTER"],
                    "answer": "SELECT",
                    "explanation": "SELECT is used to retrieve data.",
                },
                {
                    "question": "A primary key must be:",
                    "options": ["Duplicate", "Null", "Unique", "Only text"],
                    "answer": "Unique",
                    "explanation": "Primary keys uniquely identify rows.",
                },
                {
                    "question": "JOIN is used to:",
                    "options": ["Delete a table", "Combine related tables", "Create passwords", "Format text"],
                    "answer": "Combine related tables",
                    "explanation": "JOIN combines rows from related tables.",
                },
            ],
        },
        {
            "id": "tec_os_networks",
            "title": "OS and Networks",
            "level": "Module 3",
            "duration": "30 min",
            "explanation": [
                "Operating systems manage processes, memory, files, and devices.",
                "Computer networks allow systems to communicate using protocols such as TCP/IP, HTTP, HTTPS, and DNS.",
                "Placement technical rounds commonly ask about process vs thread, deadlock, IP address, and HTTP vs HTTPS.",
            ],
            "example": "DNS converts a domain name such as example.com into an IP address.",
            "practice": [
                {
                    "question": "Which system manages CPU and memory?",
                    "options": ["Compiler", "Operating System", "Browser", "Router"],
                    "answer": "Operating System",
                    "explanation": "The operating system manages core computer resources.",
                },
                {
                    "question": "DNS is used for:",
                    "options": ["Name to IP conversion", "Image editing", "Code compiling", "Password hashing only"],
                    "answer": "Name to IP conversion",
                    "explanation": "DNS maps domain names to IP addresses.",
                },
                {
                    "question": "HTTPS is more secure than HTTP because it uses:",
                    "options": ["TLS encryption", "More pixels", "Only SQL", "No server"],
                    "answer": "TLS encryption",
                    "explanation": "HTTPS uses TLS to encrypt communication.",
                },
            ],
        },
    ],
    "coding": [
        {
            "id": "cod_basics",
            "title": "Programming Basics",
            "level": "Module 1",
            "duration": "25 min",
            "explanation": [
                "If you are new to coding, start with variables, input, output, conditions, loops, and functions.",
                "A variable stores data. A condition chooses a path. A loop repeats steps. A function groups logic.",
                "Placement coding becomes easier when you can break a problem into small steps.",
            ],
            "example": "To check even number: if number % 2 == 0, it is even.",
            "practice": [
                {
                    "question": "Which symbol usually checks remainder?",
                    "options": ["%", "+", "=", "*"],
                    "answer": "%",
                    "explanation": "The modulo operator % gives the remainder.",
                },
                {
                    "question": "Which block is used for decision making?",
                    "options": ["if", "print", "input", "import"],
                    "answer": "if",
                    "explanation": "if checks a condition and controls program flow.",
                },
                {
                    "question": "A variable is used to:",
                    "options": ["Store data", "Delete code", "Open browser only", "Stop logic"],
                    "answer": "Store data",
                    "explanation": "Variables hold values used by a program.",
                },
            ],
        },
        {
            "id": "cod_loops",
            "title": "Loops and Patterns",
            "level": "Module 2",
            "duration": "30 min",
            "explanation": [
                "Loops repeat instructions. for loops are useful when the count is known; while loops are useful when repetition depends on a condition.",
                "Pattern problems train nested loops and are common for beginners.",
                "Always identify rows first, then columns, then what to print.",
            ],
            "example": "To print numbers 1 to 5, loop from 1 through 5 and print each number.",
            "practice": [
                {
                    "question": "A loop inside another loop is called:",
                    "options": ["Nested loop", "Broken loop", "SQL loop", "Final loop"],
                    "answer": "Nested loop",
                    "explanation": "Nested loop means one loop runs inside another loop.",
                },
                {
                    "question": "while loop runs until:",
                    "options": ["Condition becomes false", "Keyboard breaks", "File opens", "Always once only"],
                    "answer": "Condition becomes false",
                    "explanation": "A while loop continues while its condition is true.",
                },
                {
                    "question": "Pattern printing mainly improves:",
                    "options": ["Loop logic", "Resume design", "Networking cables", "Database storage"],
                    "answer": "Loop logic",
                    "explanation": "Pattern questions help understand nested loop control.",
                },
            ],
        },
        {
            "id": "cod_arrays",
            "title": "Arrays and Strings",
            "level": "Module 3",
            "duration": "35 min",
            "explanation": [
                "Arrays store multiple values in order. Strings store characters.",
                "Common placement tasks include finding maximum, reversing, counting frequency, checking palindrome, and removing duplicates.",
                "Use indexes carefully. Most programming languages start indexes from 0.",
            ],
            "example": "In [10, 20, 30], index 0 has 10 and index 2 has 30.",
            "practice": [
                {
                    "question": "In array [4, 8, 9], value at index 1 is:",
                    "options": ["4", "8", "9", "1"],
                    "answer": "8",
                    "explanation": "Index starts from 0, so index 1 is the second item.",
                },
                {
                    "question": "A palindrome string reads:",
                    "options": ["Same forward and backward", "Only uppercase", "Only numbers", "Never reversed"],
                    "answer": "Same forward and backward",
                    "explanation": "madam is a palindrome because it reads the same both ways.",
                },
                {
                    "question": "Finding the largest item in an unsorted array usually needs:",
                    "options": ["One scan", "No scan", "Only HTML", "Deleting values"],
                    "answer": "One scan",
                    "explanation": "Compare each item once with current maximum.",
                },
            ],
        },
        {
            "id": "cod_algorithms",
            "title": "Basic Algorithms",
            "level": "Module 4",
            "duration": "35 min",
            "explanation": [
                "Algorithms are step-by-step methods to solve problems.",
                "Start with searching, sorting, frequency counting, two pointers, and basic recursion.",
                "In interviews, explain your approach before writing code, then discuss time complexity.",
            ],
            "example": "Binary search works on sorted data by repeatedly checking the middle element.",
            "practice": [
                {
                    "question": "Binary search requires data to be:",
                    "options": ["Sorted", "Encrypted", "Deleted", "Only text"],
                    "answer": "Sorted",
                    "explanation": "Binary search depends on sorted order to discard half the search space.",
                },
                {
                    "question": "Linear search checks:",
                    "options": ["Each element one by one", "Only middle", "Only first", "Only last"],
                    "answer": "Each element one by one",
                    "explanation": "Linear search scans elements sequentially.",
                },
                {
                    "question": "Time complexity describes:",
                    "options": ["How runtime grows", "Screen color", "Keyboard speed", "Only salary"],
                    "answer": "How runtime grows",
                    "explanation": "Time complexity estimates growth in operations as input size increases.",
                },
            ],
        },
    ],
}

RESOURCE_LIBRARY = {
    "aptitude": [
        {"name": "CareerRide Aptitude Practice", "url": "https://www.careerride.com/"},
        {"name": "IndiaBIX Aptitude", "url": "https://www.indiabix.com/aptitude/questions-and-answers/"},
        {"name": "Freshersworld Aptitude", "url": "https://placement.freshersworld.com/aptitude-questions-and-answers"},
        {"name": "YouTube: CareerRide", "url": "https://www.youtube.com/@CareerRideInfo"},
    ],
    "reasoning": [
        {"name": "IndiaBIX Logical Reasoning", "url": "https://www.indiabix.com/logical-reasoning/questions-and-answers/"},
        {"name": "GeeksforGeeks Reasoning", "url": "https://www.geeksforgeeks.org/reasoning/"},
        {"name": "YouTube: Adda247 Reasoning", "url": "https://www.youtube.com/@Adda247"},
    ],
    "technical": [
        {"name": "GeeksforGeeks Computer Science", "url": "https://www.geeksforgeeks.org/computer-science-fundamentals/"},
        {"name": "W3Schools", "url": "https://www.w3schools.com/"},
        {"name": "freeCodeCamp", "url": "https://www.freecodecamp.org/learn/"},
        {"name": "YouTube: Jenny's Lectures CS IT", "url": "https://www.youtube.com/@JennyslecturesCSIT"},
    ],
    "coding": [
        {"name": "LeetCode", "url": "https://leetcode.com/"},
        {"name": "HackerRank", "url": "https://www.hackerrank.com/"},
        {"name": "Exercism", "url": "https://exercism.org/"},
        {"name": "YouTube: Apna College", "url": "https://www.youtube.com/@ApnaCollegeOfficial"},
    ],
}

SKILL_COURSES = {
    "java": [
        {
            "id": "skill_java_basics",
            "title": "Java Complete Basics",
            "level": "Skill Module",
            "duration": "45 min",
            "explanation": [
                "Java is an object-oriented programming language used in enterprise apps, Android, backend services, and placement coding rounds.",
                "Start with variables, data types, input/output, operators, if-else, loops, arrays, strings, methods, classes, objects, inheritance, exception handling, collections, and basic multithreading.",
                "For placements, focus strongly on arrays, strings, OOP concepts, collections such as ArrayList and HashMap, and writing clean methods.",
            ],
            "example": "A class is like a blueprint. An object is a real item created from that blueprint, such as Student s1 = new Student();",
            "practice": [
                {
                    "question": "Which keyword creates an object in Java?",
                    "options": ["make", "new", "object", "class"],
                    "answer": "new",
                    "explanation": "Java uses the new keyword to create objects.",
                },
                {
                    "question": "Which Java collection stores key-value pairs?",
                    "options": ["ArrayList", "HashMap", "Stack", "Queue"],
                    "answer": "HashMap",
                    "explanation": "HashMap stores data as key-value pairs.",
                },
                {
                    "question": "OOP mainly helps with:",
                    "options": ["Organized reusable code", "Only image editing", "Deleting classes", "Avoiding methods"],
                    "answer": "Organized reusable code",
                    "explanation": "OOP structures code around objects, making it reusable and maintainable.",
                },
            ],
        }
    ],
    "python": [
        {
            "id": "skill_python_basics",
            "title": "Python for Placement Coding",
            "level": "Skill Module",
            "duration": "45 min",
            "explanation": [
                "Python is beginner-friendly and useful for coding rounds, automation, data work, and AI projects.",
                "Learn variables, lists, tuples, dictionaries, sets, loops, functions, file handling, modules, classes, and common built-in methods.",
                "For placements, practice list/string problems, dictionaries for frequency counting, sorting with key functions, and clean function-based solutions.",
            ],
            "example": "A dictionary can count frequency: counts[item] = counts.get(item, 0) + 1.",
            "practice": [
                {
                    "question": "Which Python type stores key-value pairs?",
                    "options": ["list", "tuple", "dict", "set"],
                    "answer": "dict",
                    "explanation": "dict stores data in key-value form.",
                },
                {
                    "question": "Which method adds an item to a list?",
                    "options": ["append", "pushOnly", "insertSQL", "join"],
                    "answer": "append",
                    "explanation": "append adds an item to the end of a list.",
                },
                {
                    "question": "Python functions are defined using:",
                    "options": ["func", "def", "method", "function"],
                    "answer": "def",
                    "explanation": "Python uses def to define functions.",
                },
            ],
        }
    ],
    "sql": [
        {
            "id": "skill_sql_queries",
            "title": "SQL for Campus Placements",
            "level": "Skill Module",
            "duration": "40 min",
            "explanation": [
                "SQL is used to retrieve and manage data from relational databases.",
                "Learn SELECT, WHERE, ORDER BY, GROUP BY, HAVING, joins, subqueries, primary key, foreign key, and normalization.",
                "For interviews, practice joins and aggregation because they appear often in analyst, developer, and data roles.",
            ],
            "example": "SELECT department, COUNT(*) FROM employees GROUP BY department; counts employees per department.",
            "practice": [
                {
                    "question": "Which clause filters grouped records?",
                    "options": ["WHERE", "HAVING", "ORDER BY", "INSERT"],
                    "answer": "HAVING",
                    "explanation": "HAVING filters after GROUP BY aggregation.",
                },
                {
                    "question": "INNER JOIN returns:",
                    "options": ["Only matching rows", "All rows always", "Only deleted rows", "Only table names"],
                    "answer": "Only matching rows",
                    "explanation": "INNER JOIN returns rows where the join condition matches.",
                },
                {
                    "question": "COUNT(*) is used to:",
                    "options": ["Count rows", "Delete rows", "Create rows", "Encrypt rows"],
                    "answer": "Count rows",
                    "explanation": "COUNT(*) returns the number of rows.",
                },
            ],
        }
    ],
    "javascript": [
        {
            "id": "skill_javascript_web",
            "title": "JavaScript Web Basics",
            "level": "Skill Module",
            "duration": "45 min",
            "explanation": [
                "JavaScript makes web pages interactive and is also used in backend development with Node.js.",
                "Learn variables, functions, arrays, objects, DOM selection, events, fetch API, promises, async/await, and basic debugging.",
                "For placements, be confident with array methods such as map, filter, reduce, and with asynchronous API calls.",
            ],
            "example": "fetch('/api/jobs').then(response => response.json()) gets backend data in a web app.",
            "practice": [
                {
                    "question": "Which method selects one element by CSS selector?",
                    "options": ["querySelector", "selectSQL", "findOneFile", "getPython"],
                    "answer": "querySelector",
                    "explanation": "document.querySelector selects the first matching DOM element.",
                },
                {
                    "question": "async/await helps with:",
                    "options": ["Asynchronous code", "Only colors", "Deleting HTML", "SQL joins"],
                    "answer": "Asynchronous code",
                    "explanation": "async/await makes promise-based asynchronous code easier to read.",
                },
                {
                    "question": "Array filter is used to:",
                    "options": ["Keep matching items", "Delete browser", "Create CSS only", "Open database"],
                    "answer": "Keep matching items",
                    "explanation": "filter returns items that satisfy a condition.",
                },
            ],
        }
    ],
}


JOB_FEED = [
    {
        "company": "TCS",
        "role": "Graduate Trainee Engineer",
        "skills": "Java, SQL, Aptitude",
        "location": "India",
        "link": "https://www.tcs.com/careers",
    },
    {
        "company": "Amazon",
        "role": "Software Development Engineer Intern",
        "skills": "Data Structures, Algorithms, Python",
        "location": "India",
        "link": "https://www.amazon.jobs/",
    },
    {
        "company": "Cisco",
        "role": "Network Software Engineer",
        "skills": "Networking, Python, C",
        "location": "Bengaluru",
        "link": "https://jobs.cisco.com/",
    },
    {
        "company": "Deloitte",
        "role": "Analyst Trainee",
        "skills": "SQL, Communication, Problem Solving",
        "location": "Hyderabad",
        "link": "https://www.deloitte.com/global/en/careers.html",
    },
    {
        "company": "Google",
        "role": "Software Engineering University Graduate",
        "skills": "Algorithms, System Design, Java",
        "location": "India",
        "link": "https://www.google.com/about/careers/applications/",
    },
]


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    return salt, digest


def init_db():
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                skills TEXT DEFAULT '',
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                topic TEXT NOT NULL,
                question TEXT NOT NULL,
                options TEXT NOT NULL,
                answer TEXT NOT NULL,
                explanation TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                details TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS resume_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                missing TEXT NOT NULL,
                strengths TEXT NOT NULL,
                recommendations TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS interview_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                score INTEGER NOT NULL,
                feedback TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                skills TEXT NOT NULL,
                location TEXT NOT NULL,
                link TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS module_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                module_id TEXT NOT NULL,
                category TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                completed_at INTEGER NOT NULL,
                UNIQUE(user_id, module_id)
            );
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
        if count < len(QUESTION_BANK):
            conn.execute("DELETE FROM questions")
            conn.executemany(
                """
                INSERT INTO questions(category, topic, question, options, answer, explanation)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        q["category"],
                        q["topic"],
                        q["question"],
                        json.dumps(q["options"]),
                        q["answer"],
                        q["explanation"],
                    )
                    for q in QUESTION_BANK
                ],
            )
        job_count = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        if job_count == 0:
            conn.executemany(
                """
                INSERT INTO jobs(company, role, skills, location, link, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        job["company"],
                        job["role"],
                        job["skills"],
                        job["location"],
                        job["link"],
                        int(time.time()),
                    )
                    for job in JOB_FEED
                ],
            )


def tokenize(text):
    cleaned = "".join(ch.lower() if ch.isalnum() else " " for ch in text)
    return {word for word in cleaned.split() if len(word) > 1}


def richer_module(module, category):
    item = dict(module)
    item["deepNotes"] = item.get(
        "deepNotes",
        [
            "First understand the meaning of the topic in normal words before memorizing formulas or syntax.",
            "Write the given values separately, identify what the question asks, and solve one small step at a time.",
            "After solving, explain your answer in one sentence. If you can explain it simply, you have understood it.",
        ],
    )
    item["mistakes"] = item.get(
        "mistakes",
        [
            "Do not jump directly to the answer without identifying the topic.",
            "Do not skip units, signs, indexes, or keywords.",
            "Do not memorize examples only; practice changed versions of the same idea.",
        ],
    )
    item["studyPlan"] = item.get(
        "studyPlan",
        [
            "Read the explanation slowly once.",
            "Work through the example by writing each step.",
            "Answer the practice questions without looking at the solution.",
            "Review every wrong answer and repeat the module if needed.",
        ],
    )
    item["resources"] = item.get("resources", RESOURCE_LIBRARY.get(category, []))
    return item


def modules_for_user(user):
    modules = {category: [richer_module(module, category) for module in items] for category, items in LEARNING_MODULES.items()}
    skill_words = tokenize(user.get("skills", ""))
    for skill, skill_modules in SKILL_COURSES.items():
        if skill in skill_words:
            modules.setdefault("technical", []).extend(richer_module(module, "technical") for module in skill_modules)
    return modules


def analyze_resume(text, target_role, job_description=""):
    resume_words = tokenize(text)
    role_words = tokenize(target_role + " " + job_description)
    required = {
        "python",
        "java",
        "sql",
        "projects",
        "internship",
        "communication",
        "leadership",
        "algorithms",
        "database",
        "github",
        "problem",
        "team",
        "achieved",
        "developed",
        "implemented",
        "deployed",
        "api",
        "testing",
    } | role_words
    found = sorted(required & resume_words)
    missing = sorted(required - resume_words)
    jd_words = tokenize(job_description)
    jd_match = round((len(resume_words & jd_words) / max(len(jd_words), 1)) * 100) if jd_words else 0
    score = min(100, 30 + len(found) * 4 + min(len(text) // 120, 18) + round(jd_match * 0.25))
    strengths = found[:8] or ["basic profile information"]
    recommendations = [
        "Add measurable project outcomes and technologies used.",
        "Include GitHub, internship, certification, or deployment links where available.",
        "Match resume keywords with the target role before applying.",
    ]
    if missing:
        recommendations.insert(0, "Improve keyword coverage for: " + ", ".join(missing[:6]) + ".")
    rewritten_resume = build_resume_draft(text, target_role, found, missing)
    return {
        "score": score,
        "jdMatch": jd_match,
        "missing": missing[:10],
        "strengths": strengths,
        "recommendations": recommendations,
        "rewrittenResume": rewritten_resume,
    }


def build_resume_draft(text, target_role, strengths, missing):
    skills = ", ".join(strengths[:10]) if strengths else "programming, problem solving, communication"
    missing_line = ", ".join(missing[:5]) if missing else "role-specific keywords"
    return "\n".join(
        [
            f"Targeted Resume Summary for {target_role}",
            "",
            f"Motivated student with practical exposure to {skills}. Interested in solving real problems through clean code, teamwork, and continuous learning.",
            "",
            "Suggested Project Bullet Format:",
            "- Developed a project using <technology stack> to solve <problem>, improving <metric/result>.",
            "- Implemented <feature/module> with <database/API/tool>, tested using <method>, and documented the workflow.",
            "- Collaborated with team members, handled debugging, and presented outcomes clearly.",
            "",
            "Suggested Skills Section:",
            f"- Keep matched skills: {skills}.",
            f"- Add or improve missing role keywords where truthful: {missing_line}.",
            "",
            "Important: Replace placeholders with your real project, numbers, links, and achievements.",
        ]
    )


def answer_doubt(question, user_skills=""):
    words = tokenize(question + " " + user_skills)
    if not question.strip():
        return {"answer": "Ask a doubt about aptitude, reasoning, coding, resume, or jobs and I will explain it step by step.", "steps": []}
    if {"percentage", "percent"} & words:
        steps = [
            "Percentage means out of 100.",
            "Use Percentage = part / whole x 100.",
            "If you need a percentage value, use percentage / 100 x total.",
        ]
    elif {"ratio", "proportion"} & words:
        steps = [
            "Ratio compares quantities as parts.",
            "Add the ratio parts to get total parts.",
            "Multiply each share by its part / total parts.",
        ]
    elif {"java", "class", "object"} & words:
        steps = [
            "A class is a blueprint.",
            "An object is a real instance created from the class.",
            "In Java, use new to create objects and methods to define behavior.",
        ]
    elif {"resume", "ats", "job"} & words:
        steps = [
            "Compare your resume with the job description.",
            "Add truthful matching skills, project tools, impact numbers, and links.",
            "Use clear bullets: action + technology + result.",
        ]
    else:
        steps = [
            "Break the doubt into topic, given information, and what is being asked.",
            "Learn the core rule in simple words.",
            "Solve one example slowly, then attempt similar practice questions.",
        ]
    return {
        "answer": "Here is a simple explanation you can follow:",
        "steps": steps,
        "note": "This resolver is local and explainable. Connect an LLM API key later for deeper generated answers.",
    }


def evaluate_interview(role, answers):
    words = tokenize(" ".join(answers))
    signal_words = {
        "project",
        "challenge",
        "learned",
        "team",
        "data",
        "algorithm",
        "database",
        "testing",
        "impact",
        "communication",
        "debug",
        "design",
    }
    hits = sorted(words & signal_words)
    length_score = min(40, sum(len(a.split()) for a in answers) // 4)
    score = min(100, 35 + len(hits) * 5 + length_score)
    feedback = [
        "Use the STAR method: Situation, Task, Action, Result.",
        "Connect answers to the role: " + role + ".",
        "Add one technical example and one teamwork example.",
    ]
    if hits:
        feedback.insert(0, "Good interview signals found: " + ", ".join(hits[:8]) + ".")
    return score, feedback


def readiness_for(user_id):
    with get_db() as conn:
        attempts = conn.execute(
            "SELECT category, score, total FROM attempts WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        ).fetchall()
        resume = conn.execute(
            "SELECT score FROM resume_reports WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id,),
        ).fetchone()
        interview = conn.execute(
            "SELECT score FROM interview_reports WHERE user_id = ? ORDER BY created_at DESC LIMIT 1",
            (user_id,),
        ).fetchone()
        completed_modules = conn.execute(
            "SELECT COUNT(*) FROM module_progress WHERE user_id = ?",
            (user_id,),
        ).fetchone()[0]
    category_scores = {}
    for row in attempts:
        if row["category"] not in category_scores:
            category_scores[row["category"]] = round((row["score"] / row["total"]) * 100)
    assessment_avg = round(sum(category_scores.values()) / len(category_scores)) if category_scores else 0
    resume_score = resume["score"] if resume else 0
    interview_score = interview["score"] if interview else 0
    readiness = round((assessment_avg * 0.45) + (resume_score * 0.25) + (interview_score * 0.30))
    weak = [name for name, value in category_scores.items() if value < 70]
    total_modules = sum(len(items) for items in LEARNING_MODULES.values())
    learning_percent = round((completed_modules / total_modules) * 100) if total_modules else 0
    recommendations = []
    if not attempts:
        recommendations.append("Complete learning modules first, then take aptitude, reasoning, technical, and coding tests.")
    if completed_modules < total_modules:
        recommendations.append(f"Learning progress: {completed_modules}/{total_modules} modules completed. Continue the next unlocked topic.")
    if weak:
        recommendations.append("Revise weak assessment areas: " + ", ".join(weak) + ".")
    if resume_score < 70:
        recommendations.append("Improve resume keyword match and project descriptions.")
    if interview_score < 70:
        recommendations.append("Practice structured mock interview answers with examples.")
    if readiness >= 80:
        recommendations.append("You are close to placement-ready. Focus on company-specific practice.")
    return {
        "readiness": readiness,
        "assessmentAverage": assessment_avg,
        "resumeScore": resume_score,
        "interviewScore": interview_score,
        "learningProgress": learning_percent,
        "completedModules": completed_modules,
        "totalModules": total_modules,
        "categoryScores": category_scores,
        "recommendations": recommendations,
    }


def modules_for(user_id):
    with get_db() as conn:
        user_row = conn.execute("SELECT skills FROM users WHERE id = ?", (user_id,)).fetchone()
        rows = conn.execute(
            "SELECT module_id, score, total FROM module_progress WHERE user_id = ?",
            (user_id,),
        ).fetchall()
    completed = {row["module_id"]: {"score": row["score"], "total": row["total"]} for row in rows}
    payload = {}
    user = {"skills": user_row["skills"] if user_row else ""}
    for category, modules in modules_for_user(user).items():
        unlocked = True
        payload[category] = []
        for module in modules:
            is_completed = module["id"] in completed
            item = dict(module)
            item["completed"] = is_completed
            item["locked"] = not unlocked
            item["score"] = completed.get(module["id"], {}).get("score")
            item["total"] = completed.get(module["id"], {}).get("total")
            payload[category].append(item)
            if not is_completed:
                unlocked = False
    return payload


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self.handle_api_get(parsed.path)
            return
        self.serve_static(parsed.path)

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/"):
            self.handle_api_post(parsed.path)
            return
        self.send_error(404)

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        return json.loads(raw or "{}")

    def send_json(self, payload, status=200):
        data = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def current_user(self):
        header = self.headers.get("Cookie", "")
        jar = cookies.SimpleCookie(header)
        token = jar.get("session")
        if not token:
            return None
        return SESSIONS.get(token.value)

    def require_user(self):
        user = self.current_user()
        if not user:
            self.send_json({"error": "Please log in first."}, 401)
        return user

    def set_session(self, user):
        token = secrets.token_urlsafe(32)
        SESSIONS[token] = user
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Set-Cookie", f"session={token}; Path=/; HttpOnly; SameSite=Lax")
        payload = json.dumps({"user": user}).encode("utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def serve_static(self, path):
        if path == "/":
            path = "/index.html"
        file_path = os.path.abspath(os.path.join(STATIC_DIR, path.lstrip("/")))
        try:
            inside_static = os.path.commonpath([STATIC_DIR, file_path]) == STATIC_DIR
        except ValueError:
            inside_static = False
        if not inside_static or not os.path.exists(file_path):
            self.send_error(404)
            return
        content_type = "text/html"
        if file_path.endswith(".css"):
            content_type = "text/css"
        elif file_path.endswith(".js"):
            content_type = "application/javascript"
        with open(file_path, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def handle_api_get(self, path):
        if path == "/api/me":
            self.send_json({"user": self.current_user()})
            return
        user = self.require_user()
        if not user:
            return
        if path == "/api/questions":
            with get_db() as conn:
                rows = conn.execute("SELECT * FROM questions ORDER BY category, id").fetchall()
            self.send_json(
                {
                    "questions": [
                        {
                            "id": row["id"],
                            "category": row["category"],
                            "topic": row["topic"],
                            "question": row["question"],
                            "options": json.loads(row["options"]),
                            "explanation": row["explanation"],
                        }
                        for row in rows
                    ]
                }
            )
            return
        if path == "/api/modules":
            self.send_json({"modules": modules_for(user["id"])})
            return
        if path == "/api/readiness":
            self.send_json(readiness_for(user["id"]))
            return
        if path == "/api/jobs":
            self.send_json({"jobs": matching_jobs(user["skills"])})
            return
        self.send_error(404)

    def handle_api_post(self, path):
        if path == "/api/register":
            data = self.read_json()
            salt, digest = hash_password(data.get("password", ""))
            try:
                with get_db() as conn:
                    cur = conn.execute(
                        """
                        INSERT INTO users(name, email, skills, salt, password_hash, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            data.get("name", "").strip(),
                            data.get("email", "").strip().lower(),
                            data.get("skills", "").strip(),
                            salt,
                            digest,
                            int(time.time()),
                        ),
                    )
                    user = {
                        "id": cur.lastrowid,
                        "name": data.get("name", "").strip(),
                        "email": data.get("email", "").strip().lower(),
                        "skills": data.get("skills", "").strip(),
                    }
                self.set_session(user)
            except sqlite3.IntegrityError:
                self.send_json({"error": "Email already registered."}, 409)
            return
        if path == "/api/login":
            data = self.read_json()
            with get_db() as conn:
                row = conn.execute(
                    "SELECT * FROM users WHERE email = ?",
                    (data.get("email", "").strip().lower(),),
                ).fetchone()
            if not row:
                self.send_json({"error": "Invalid login."}, 401)
                return
            _, digest = hash_password(data.get("password", ""), row["salt"])
            if digest != row["password_hash"]:
                self.send_json({"error": "Invalid login."}, 401)
                return
            self.set_session({"id": row["id"], "name": row["name"], "email": row["email"], "skills": row["skills"]})
            return
        user = self.require_user()
        if not user:
            return
        if path == "/api/logout":
            self.send_response(204)
            self.send_header("Set-Cookie", "session=; Path=/; Max-Age=0")
            self.end_headers()
            return
        if path == "/api/assessment":
            data = self.read_json()
            answers = data.get("answers", {})
            category = data.get("category", "mixed")
            with get_db() as conn:
                rows = conn.execute("SELECT * FROM questions WHERE category = ?", (category,)).fetchall()
            details = []
            score = 0
            for row in rows:
                selected = answers.get(str(row["id"]), "")
                correct = selected == row["answer"]
                score += 1 if correct else 0
                details.append(
                    {
                        "question": row["question"],
                        "selected": selected,
                        "answer": row["answer"],
                        "correct": correct,
                        "explanation": row["explanation"],
                    }
                )
            with get_db() as conn:
                conn.execute(
                    """
                    INSERT INTO attempts(user_id, category, score, total, details, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (user["id"], category, score, len(rows), json.dumps(details), int(time.time())),
                )
            self.send_json({"score": score, "total": len(rows), "details": details, "readiness": readiness_for(user["id"])})
            return
        if path == "/api/module/complete":
            data = self.read_json()
            module_id = data.get("moduleId", "")
            answers = data.get("answers", {})
            found = None
            found_category = ""
            for category, modules in LEARNING_MODULES.items():
                for module in modules:
                    if module["id"] == module_id:
                        found = module
                        found_category = category
                        break
                if found:
                    break
            if not found:
                self.send_json({"error": "Module not found."}, 404)
                return
            details = []
            score = 0
            for index, item in enumerate(found["practice"]):
                selected = answers.get(str(index), "")
                correct = selected == item["answer"]
                score += 1 if correct else 0
                details.append(
                    {
                        "question": item["question"],
                        "selected": selected,
                        "answer": item["answer"],
                        "correct": correct,
                        "explanation": item["explanation"],
                    }
                )
            with get_db() as conn:
                conn.execute(
                    """
                    INSERT INTO module_progress(user_id, module_id, category, score, total, completed_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(user_id, module_id) DO UPDATE SET
                        score = excluded.score,
                        total = excluded.total,
                        completed_at = excluded.completed_at
                    """,
                    (user["id"], module_id, found_category, score, len(found["practice"]), int(time.time())),
                )
            self.send_json(
                {
                    "score": score,
                    "total": len(found["practice"]),
                    "details": details,
                    "modules": modules_for(user["id"]),
                    "readiness": readiness_for(user["id"]),
                }
            )
            return
        if path == "/api/resume":
            data = self.read_json()
            report = analyze_resume(data.get("resume", ""), data.get("role", "software engineer"))
            with get_db() as conn:
                conn.execute(
                    """
                    INSERT INTO resume_reports(user_id, score, missing, strengths, recommendations, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        user["id"],
                        report["score"],
                        json.dumps(report["missing"]),
                        json.dumps(report["strengths"]),
                        json.dumps(report["recommendations"]),
                        int(time.time()),
                    ),
                )
            self.send_json({**report, "readiness": readiness_for(user["id"])})
            return
        if path == "/api/interview":
            data = self.read_json()
            role = data.get("role", "software engineer")
            score, feedback = evaluate_interview(role, data.get("answers", []))
            with get_db() as conn:
                conn.execute(
                    """
                    INSERT INTO interview_reports(user_id, role, score, feedback, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (user["id"], role, score, json.dumps(feedback), int(time.time())),
                )
            self.send_json({"score": score, "feedback": feedback, "readiness": readiness_for(user["id"])})
            return
        if path == "/api/jobs/refresh":
            self.send_json({"jobs": matching_jobs(user["skills"]), "note": "Demo feed refreshed. Connect an official job API for true live alerts."})
            return
        self.send_error(404)


def matching_jobs(user_skills):
    user_tokens = tokenize(user_skills)
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM jobs ORDER BY created_at DESC").fetchall()
    jobs = []
    for row in rows:
        job_tokens = tokenize(row["skills"] + " " + row["role"])
        match_count = len(user_tokens & job_tokens)
        jobs.append(
            {
                "company": row["company"],
                "role": row["role"],
                "skills": row["skills"],
                "location": row["location"],
                "link": row["link"],
                "match": min(100, 45 + match_count * 15),
            }
        )
    return sorted(jobs, key=lambda job: job["match"], reverse=True)


if __name__ == "__main__":
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("AI Placement Prep System running at http://127.0.0.1:8000")
    server.serve_forever()
