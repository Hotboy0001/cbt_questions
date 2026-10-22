import json

def apply_replacements():
    print("=== APPLYING QUESTION REPLACEMENTS AND REWRITES ===")
    
    with open('data/question_bank_ss2.json', 'r', encoding='utf-8') as f:
        bank_ss2 = json.load(f)
        
    with open('data/question_bank_ss3.json', 'r', encoding='utf-8') as f:
        bank_ss3 = json.load(f)

    # 1. SS2 General Math rewrite: Q_SS2_MTH_006
    new_ss2_mth_006 = {
        "id": "Q_SS2_MTH_006",
        "class": "SS2",
        "subject": "General Mathematics",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Use of Logarithm Tables and Calculators",
        "difficulty": "easy",
        "question_text": "If the common logarithm of a number is 2.4771, what is the value of the number, given that antilog(0.4771) = 3?",
        "options": {
            "A": "30",
            "B": "300",
            "C": "3000",
            "D": "0.03"
        },
        "correct_option": "B",
        "short_teacher_explanation": "The number 2.4771 has a characteristic of 2 and a mantissa of 0.4771. Since antilog(0.4771) = 3, the value of the number is 3 × 10² = 300."
    }

    # 2. SS2 Further Math rewrite: Q_SS2_FMTH_003
    new_ss2_fmth_003 = {
        "id": "Q_SS2_FMTH_003",
        "class": "SS2",
        "subject": "Further Mathematics",
        "term": "First Term",
        "source_week": 1,
        "exact_source_topic": "Solution to Quadratic Equation",
        "difficulty": "moderate",
        "question_text": "If α and β are the roots of the quadratic equation x² - 7x + 12 = 0, find the value of α² + β².",
        "options": {
            "A": "49",
            "B": "37",
            "C": "25",
            "D": "13"
        },
        "correct_option": "C",
        "short_teacher_explanation": "For x² - 7x + 12 = 0, α + β = 7 and αβ = 12. Using the algebraic identity α² + β² = (α + β)² - 2αβ, we have 7² - 2(12) = 49 - 24 = 25."
    }

    # 3. SS2 Digital Technologies: Q_SS2_DGT_001 to 004
    new_ss2_dgt = [
        {
            "id": "Q_SS2_DGT_001",
            "class": "SS2",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Advanced Word Processing",
            "difficulty": "easy",
            "question_text": "In advanced word processing, which feature enables a user to generate personalized letters, envelopes, or mailing labels for multiple recipients using a single template and a data source?",
            "options": {
                "A": "Track Changes utility",
                "B": "AutoCorrect dictionary",
                "C": "Document Formatting Inspector",
                "D": "Mail Merge wizard"
            },
            "correct_option": "D",
            "short_teacher_explanation": "Mail Merge is the advanced word processing feature that merges a master document template with a structured data source (e.g. an address list) to produce personalized documents for multiple recipients."
        },
        {
            "id": "Q_SS2_DGT_002",
            "class": "SS2",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Advanced Spreadsheet I",
            "difficulty": "easy",
            "question_text": "In spreadsheet analysis, which built-in tool is used to summarize, sort, group, and calculate large datasets dynamically without altering original source records?",
            "options": {
                "A": "Conditional Formatting rule",
                "B": "Text-to-Columns wizard",
                "C": "Goal Seek evaluator",
                "D": "Pivot Table report"
            },
            "correct_option": "D",
            "short_teacher_explanation": "A Pivot Table dynamically reorganizes, aggregates, and summarizes extensive spreadsheet data without modifying the underlying raw source records."
        },
        {
            "id": "Q_SS2_DGT_003",
            "class": "SS2",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 4,
            "exact_source_topic": "Advanced Spreadsheet II",
            "difficulty": "easy",
            "question_text": "Which feature of advanced spreadsheet software allows a financial analyst to test how varying interest rates and inflation percentages affect projected corporate profit by saving multiple sets of input values?",
            "options": {
                "A": "Scenario Manager",
                "B": "AutoSum formula",
                "C": "Data Validation filter",
                "D": "Freeze Panes command"
            },
            "correct_option": "A",
            "short_teacher_explanation": "Scenario Manager is a what-if analysis tool that stores multiple sets of input values (scenarios) and allows analysts to switch between them to compare projected outcomes."
        },
        {
            "id": "Q_SS2_DGT_004",
            "class": "SS2",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 6,
            "exact_source_topic": "Advanced Presentation Tools",
            "difficulty": "moderate",
            "question_text": "When preparing an interactive multimedia presentation, what is the primary function of inserting action buttons or hyperlinks on slides?",
            "options": {
                "A": "Automatically compress high-resolution graphic files to save local storage",
                "B": "Enable non-linear navigation between slides, external documents, or web pages",
                "C": "Convert audio voiceovers into synchronized closed captions during playback",
                "D": "Lock master slide designs against unauthorized formatting modifications"
            },
            "correct_option": "B",
            "short_teacher_explanation": "Action buttons and hyperlinks facilitate non-linear slide navigation, allowing the presenter or user to jump directly to specific slides, files, or external URLs."
        }
    ]

    # Apply SS2 replacements
    for i, q in enumerate(bank_ss2['General Mathematics']):
        if q['id'] == 'Q_SS2_MTH_006':
            bank_ss2['General Mathematics'][i] = new_ss2_mth_006
            print("Replaced Q_SS2_MTH_006")
            
    for i, q in enumerate(bank_ss2['Further Mathematics']):
        if q['id'] == 'Q_SS2_FMTH_003':
            bank_ss2['Further Mathematics'][i] = new_ss2_fmth_003
            print("Replaced Q_SS2_FMTH_003")

    for new_q in new_ss2_dgt:
        for i, q in enumerate(bank_ss2['Digital Technologies']):
            if q['id'] == new_q['id']:
                bank_ss2['Digital Technologies'][i] = new_q
                print(f"Replaced {new_q['id']}")

    # 4. SS3 English Language: Q_SS3_ENG_005 to 008 (Weeks 1 & 3)
    new_ss3_eng = [
        {
            "id": "Q_SS3_ENG_005",
            "class": "SS3",
            "subject": "English Language",
            "term": "First Term",
            "source_week": 1,
            "exact_source_topic": "Vocabulary Development (Culture, Institutions and Ceremonies)",
            "difficulty": "easy",
            "question_text": "In traditional Nigerian society, the formal ceremony during which a newly selected community leader is invested with royal insignia and authority is called an:",
            "options": {
                "A": "initiation",
                "B": "installation",
                "C": "adjudication",
                "D": "immolation"
            },
            "correct_option": "B",
            "short_teacher_explanation": "An installation is the formal ceremony of placing someone in an official position of authority, especially a traditional ruler or chieftain."
        },
        {
            "id": "Q_SS3_ENG_006",
            "class": "SS3",
            "subject": "English Language",
            "term": "First Term",
            "source_week": 1,
            "exact_source_topic": "Vocabulary Development (Culture, Institutions and Ceremonies)",
            "difficulty": "easy",
            "question_text": "Which term refers to the deeply ingrained cultural standards and shared expectations that guide acceptable behaviour within a social group or community?",
            "options": {
                "A": "Statutes",
                "B": "Social norms",
                "C": "Legal precedents",
                "D": "Bureaucratic rituals"
            },
            "correct_option": "B",
            "short_teacher_explanation": "Social norms are the unwritten rules, shared beliefs, and behavioural expectations accepted within a society or community."
        },
        {
            "id": "Q_SS3_ENG_007",
            "class": "SS3",
            "subject": "English Language",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Grammatical Structures - Nouns and Noun Phrases",
            "difficulty": "easy",
            "question_text": "Identify the grammatical function of the underlined noun phrase in the sentence: 'The principal awarded the most diligent student a prestigious scholarship.'",
            "options": {
                "A": "Subject of the verb 'awarded'",
                "B": "Direct object of the verb 'awarded'",
                "C": "Subject complement following 'awarded'",
                "D": "Indirect object of the verb 'awarded'"
            },
            "correct_option": "D",
            "short_teacher_explanation": "In the sentence, 'the principal' is the subject, 'awarded' is the transitive verb, 'the most diligent student' is the indirect object (recipient), and 'a prestigious scholarship' is the direct object."
        },
        {
            "id": "Q_SS3_ENG_008",
            "class": "SS3",
            "subject": "English Language",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Grammatical Structures - Nouns and Noun Phrases",
            "difficulty": "easy",
            "question_text": "Choose the sentence that correctly uses an irregular plural noun form:",
            "options": {
                "A": "The research committee examined the crises facing public secondary schools",
                "B": "The university library updated several encyclopaedia memorandums this term",
                "C": "All the laboratory technician apparatuses were cleaned after practicals",
                "D": "The village elders settled all recurring boundary hypothesises peacefully"
            },
            "correct_option": "A",
            "short_teacher_explanation": "'Crises' is the correct irregular plural form of 'crisis'. The incorrect plural forms in the other options are memorandums (memoranda), apparatuses (apparatus), and hypothesises (hypotheses)."
        }
    ]

    for new_q in new_ss3_eng:
        for i, q in enumerate(bank_ss3['English Language']):
            if q['id'] == new_q['id']:
                bank_ss3['English Language'][i] = new_q
                print(f"Replaced {new_q['id']}")

    # 5. SS3 General Math: Q_SS3_MTH_001 to 004 (Weeks 2 & 3)
    new_ss3_mth = [
        {
            "id": "Q_SS3_MTH_001",
            "class": "SS3",
            "subject": "General Mathematics",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Logic",
            "difficulty": "easy",
            "question_text": "What is the truth value of the compound statement (p ∧ q) → p when proposition p is true and proposition q is false?",
            "options": {
                "A": "True",
                "B": "False",
                "C": "Undetermined",
                "D": "Contradiction"
            },
            "correct_option": "A",
            "short_teacher_explanation": "When p is true and q is false, the conjunction (p ∧ q) is false. A conditional statement with a false antecedent (F → T) is always true. Thus, the truth value is True."
        },
        {
            "id": "Q_SS3_MTH_002",
            "class": "SS3",
            "subject": "General Mathematics",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Logic",
            "difficulty": "easy",
            "question_text": "Which of the following compound statements represents the contrapositive of the conditional proposition: 'If a triangle is equilateral, then it is equiangular'?",
            "options": {
                "A": "If a triangle is equiangular, then it is equilateral",
                "B": "If a triangle is not equilateral, then it is not equiangular",
                "C": "A triangle is equilateral if and only if it is equiangular",
                "D": "If a triangle is not equiangular, then it is not equilateral"
            },
            "correct_option": "D",
            "short_teacher_explanation": "The contrapositive of an implication 'If p, then q' (p → q) is 'If not q, then not p' (~q → ~p). Hence: 'If a triangle is not equiangular, then it is not equilateral'."
        },
        {
            "id": "Q_SS3_MTH_003",
            "class": "SS3",
            "subject": "General Mathematics",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Application of Surds to Trigonometry",
            "difficulty": "easy",
            "question_text": "Evaluate the exact trigonometric expression (sin 60°)/(cos 45°) in simplified surd form:",
            "options": {
                "A": "√6",
                "B": "√3/2",
                "C": "√6/2",
                "D": "√2/2"
            },
            "correct_option": "C",
            "short_teacher_explanation": "sin 60° = √3/2 and cos 45° = √2/2. Therefore, (sin 60°)/(cos 45°) = (√3/2) ÷ (√2/2) = √3/√2 = (√3 × √2)/(√2 × √2) = √6/2."
        },
        {
            "id": "Q_SS3_MTH_004",
            "class": "SS3",
            "subject": "General Mathematics",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Application of Surds to Trigonometry",
            "difficulty": "easy",
            "question_text": "Express tan 30° + tan 60° in simplest surd form:",
            "options": {
                "A": "2√3",
                "B": "3√3/2",
                "C": "4√3/3",
                "D": "5√3/3"
            },
            "correct_option": "C",
            "short_teacher_explanation": "tan 30° = 1/√3 = √3/3 and tan 60° = √3. Adding them: √3/3 + √3 = √3/3 + 3√3/3 = 4√3/3."
        }
    ]

    for new_q in new_ss3_mth:
        for i, q in enumerate(bank_ss3['General Mathematics']):
            if q['id'] == new_q['id']:
                bank_ss3['General Mathematics'][i] = new_q
                print(f"Replaced {new_q['id']}")

    # 6. SS3 Citizenship: Q_SS3_CHS_001 to 004 (Weeks 2 & 4)
    new_ss3_chs = [
        {
            "id": "Q_SS3_CHS_001",
            "class": "SS3",
            "subject": "Citizenship and Heritage Studies",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "National Identity & Citizenship",
            "difficulty": "easy",
            "question_text": "Which of the following is a primary tangible component of Nigerian national identity that visually signifies state sovereignty?",
            "options": {
                "A": "Traditional chieftaincy title",
                "B": "Commercial banking license",
                "C": "National flag and Coat of Arms",
                "D": "Communal agricultural cooperative"
            },
            "correct_option": "C",
            "short_teacher_explanation": "The National Flag and the Coat of Arms are official national symbols that visually project state sovereignty and unite citizens under a common national identity."
        },
        {
            "id": "Q_SS3_CHS_002",
            "class": "SS3",
            "subject": "Citizenship and Heritage Studies",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "National Identity & Citizenship",
            "difficulty": "easy",
            "question_text": "National identity fosters peaceful coexistence and national integration in a multi-ethnic country like Nigeria primarily by:",
            "options": {
                "A": "eliminating diverse indigenous ethnic languages from regional commerce",
                "B": "centralizing religious institutions under strict administrative oversight",
                "C": "restricting cross-border inter-state travel during general elections",
                "D": "instilling shared civic values, loyalty, and mutual respect among citizens"
            },
            "correct_option": "D",
            "short_teacher_explanation": "National identity builds cohesion by promoting shared civic values, patriotic loyalty to the nation, and mutual respect across diverse ethnic and religious groups."
        },
        {
            "id": "Q_SS3_CHS_003",
            "class": "SS3",
            "subject": "Citizenship and Heritage Studies",
            "term": "First Term",
            "source_week": 4,
            "exact_source_topic": "Justice & Fairness",
            "difficulty": "easy",
            "question_text": "The principle of distributive justice within a democratic nation is primarily concerned with:",
            "options": {
                "A": "enforcing mandatory corporal punishment for minor administrative infractions",
                "B": "grantating absolute legal immunity to all appointed executive public officials",
                "C": "regulating election campaign advertising costs across privately-owned media",
                "D": "fair and equitable allocation of public resources, opportunities, and benefits"
            },
            "correct_option": "D",
            "short_teacher_explanation": "Distributive justice focuses on the fair, equitable, and impartial distribution of resources, public goods, burdens, and opportunities across members of society."
        },
        {
            "id": "Q_SS3_CHS_004",
            "class": "SS3",
            "subject": "Citizenship and Heritage Studies",
            "term": "First Term",
            "source_week": 4,
            "exact_source_topic": "Justice & Fairness",
            "difficulty": "easy",
            "question_text": "The legal doctrine of 'equality before the law' implies that:",
            "options": {
                "A": "all individuals, regardless of social rank or wealth, are subject to the same ordinary laws",
                "B": "courts must reach unanimous verdicts before passing sentence in civil dispute proceedings",
                "C": "government officials are completely immune from prosecution during their tenure in office",
                "D": "wealthy citizens are entitled to expedited trial proceedings in appellate tribunals"
            },
            "correct_option": "A",
            "short_teacher_explanation": "Equality before the law, a cardinal tenet of the rule of law, means that all citizens regardless of position, wealth, or status are equally subject to the law of the land."
        }
    ]

    for new_q in new_ss3_chs:
        for i, q in enumerate(bank_ss3['Citizenship and Heritage Studies']):
            if q['id'] == new_q['id']:
                bank_ss3['Citizenship and Heritage Studies'][i] = new_q
                print(f"Replaced {new_q['id']}")

    # 7. SS3 Digital Tech: Q_SS3_DGT_001 to 004 (Weeks 2 & 3)
    new_ss3_dgt = [
        {
            "id": "Q_SS3_DGT_001",
            "class": "SS3",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Advanced Programming I",
            "difficulty": "easy",
            "question_text": "In computer programming, what is the fundamental advantage of modularizing code through user-defined functions?",
            "options": {
                "A": "It completely eliminates the need for dynamic data types and variables",
                "B": "It forces the operating system to allocate contiguous hardware memory blocks",
                "C": "It ensures that computer programs execute without requiring a compiler",
                "D": "It promotes code reusability, simplifies debugging, and enhances maintainability"
            },
            "correct_option": "D",
            "short_teacher_explanation": "Modularizing code into functions avoids redundant code (reusability), makes programs easier to read and maintain, and simplifies testing and debugging."
        },
        {
            "id": "Q_SS3_DGT_002",
            "class": "SS3",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Advanced Programming I",
            "difficulty": "easy",
            "question_text": "In programming, an array or list data structure is best described as:",
            "options": {
                "A": "an ordered collection of elements accessible by numerical indices",
                "B": "a permanent database file stored on an external magnetic drive",
                "C": "a network protocol designed for transmitting packets securely",
                "D": "an operating system service managing hardware peripheral drivers"
            },
            "correct_option": "A",
            "short_teacher_explanation": "An array (or list) is a linear data structure containing an ordered sequence of elements, each accessed by its integer index position."
        },
        {
            "id": "Q_SS3_DGT_003",
            "class": "SS3",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Advanced Programming II",
            "difficulty": "easy",
            "question_text": "In Object-Oriented Programming (OOP), what is the relationship between a class and an object?",
            "options": {
                "A": "A class is a blueprint or template, while an object is an instantiated instance of that class",
                "B": "An object is a blueprint or template, while a class is a variable declared within a procedure",
                "C": "A class represents private data storage, while an object represents the operating system compiler",
                "D": "An object is executed only during system reboot, while a class executes during network transfers"
            },
            "correct_option": "A",
            "short_teacher_explanation": "In OOP, a class defines attributes and methods as a template/blueprint, and an object is a concrete runtime instance created from that class."
        },
        {
            "id": "Q_SS3_DGT_004",
            "class": "SS3",
            "subject": "Digital Technologies",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Advanced Programming II",
            "difficulty": "easy",
            "question_text": "Which Object-Oriented Programming concept refers to bundling data fields and the methods that operate on them together within a class, while restricting direct outside access?",
            "options": {
                "A": "Polymorphism",
                "B": "Encapsulation",
                "C": "Inheritance",
                "D": "Abstraction"
            },
            "correct_option": "B",
            "short_teacher_explanation": "Encapsulation is the mechanism that binds data and code together, restricting direct modification of internal object states by providing public access methods (getters/setters)."
        }
    ]

    for new_q in new_ss3_dgt:
        for i, q in enumerate(bank_ss3['Digital Technologies']):
            if q['id'] == new_q['id']:
                bank_ss3['Digital Technologies'][i] = new_q
                print(f"Replaced {new_q['id']}")

    # 8. SS3 Chemistry: Q_SS3_CHM_021 to 032 (Weeks 1, 2, 3, 4, 6, 11)
    new_ss3_chm = [
        {
            "id": "Q_SS3_CHM_021",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 1,
            "exact_source_topic": "Food Chemistry",
            "difficulty": "easy",
            "question_text": "Which chemical test is used to detect the presence of reducing sugars like glucose in a food sample?",
            "options": {
                "A": "Biuret test",
                "B": "Iodine solution test",
                "C": "Benedict's test",
                "D": "Sudan III dye test"
            },
            "correct_option": "C",
            "short_teacher_explanation": "Benedict's test (or Fehling's test) is used to detect reducing sugars; heating with Benedict's reagent produces a brick-red precipitate of copper(I) oxide (Cu₂O)."
        },
        {
            "id": "Q_SS3_CHM_022",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 1,
            "exact_source_topic": "Food Chemistry",
            "difficulty": "easy",
            "question_text": "The alkaline hydrolysis of fats or oils with concentrated sodium hydroxide to produce soap and glycerol is termed:",
            "options": {
                "A": "esterification",
                "B": "hydrogenation",
                "C": "decarboxylation",
                "D": "saponification"
            },
            "correct_option": "D",
            "short_teacher_explanation": "Saponification is the alkaline hydrolysis of triglycerides (fats/oils) using strong bases (like NaOH or KOH) yielding glycerol and fatty acid salts (soap)."
        },
        {
            "id": "Q_SS3_CHM_023",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Drugs and Their Effects",
            "difficulty": "moderate",
            "question_text": "Which class of pharmaceutical drugs is specifically prescribed to alleviate pain without producing loss of consciousness?",
            "options": {
                "A": "Antiseptics",
                "B": "Antibiotics",
                "C": "Anaesthetics",
                "D": "Analgesics"
            },
            "correct_option": "D",
            "short_teacher_explanation": "Analgesics (such as paracetamol, aspirin, and ibuprofen) are drugs used specifically to relieve pain without causing unconsciousness."
        },
        {
            "id": "Q_SS3_CHM_024",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 2,
            "exact_source_topic": "Drugs and Their Effects",
            "difficulty": "challenging",
            "question_text": "What is the primary danger associated with the excessive and indiscriminate use of antibiotic drugs without professional medical prescription?",
            "options": {
                "A": "Immediate neutralization of normal gastric hydrochloric acid in the stomach",
                "B": "Permanent conversion of viral particles into dormant bacterial spores",
                "C": "Emergence of resistant bacterial strains that survive standard antimicrobial treatment",
                "D": "Rapid acceleration of bone calcification and joint ossification in youth"
            },
            "correct_option": "C",
            "short_teacher_explanation": "Overuse and misuse of antibiotics drive selective pressure that allows resistant bacterial pathogens to survive and propagate, causing antimicrobial resistance."
        },
        {
            "id": "Q_SS3_CHM_025",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Chemistry in Industry and Everyday Life",
            "difficulty": "easy",
            "question_text": "In industrial biotechnology and brewing, the biochemical conversion of glucose into ethanol and carbon dioxide is catalyzed by the enzyme:",
            "options": {
                "A": "pepsin",
                "B": "amylase",
                "C": "zymase",
                "D": "lipase"
            },
            "correct_option": "C",
            "short_teacher_explanation": "Zymase, an enzyme complex secreted by yeast cells, catalyzes the fermentation of simple sugars like glucose into ethanol and carbon dioxide gas: C₆H₁₂O₆ → 2C₂H₅OH + 2CO₂."
        },
        {
            "id": "Q_SS3_CHM_026",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 3,
            "exact_source_topic": "Chemistry in Industry and Everyday Life",
            "difficulty": "easy",
            "question_text": "Hard water that contains dissolved calcium hydrogen trioxocarbonate(IV), Ca(HCO₃)₂, can be softened simply by boiling because:",
            "options": {
                "A": "boiling evaporates all dissolved calcium ions as elemental metallic vapour",
                "B": "heat converts calcium ions into soluble calcium sulphate hydrates",
                "C": "heating decomposes the hydrogen trioxocarbonate into insoluble calcium trioxocarbonate precipitate",
                "D": "boiling oxidizes calcium hydrogen trioxocarbonate into soluble calcium chloride crystals"
            },
            "correct_option": "C",
            "short_teacher_explanation": "Temporary hardness is caused by Ca(HCO₃)₂. Heating causes thermal decomposition: Ca(HCO₃)₂(aq) → CaCO₃(s) + H₂O(l) + CO₂(g). The insoluble CaCO₃ precipitates out as scale."
        },
        {
            "id": "Q_SS3_CHM_027",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 4,
            "exact_source_topic": "Environmental Chemistry",
            "difficulty": "moderate",
            "question_text": "Which atmospheric pollutant is primarily responsible for the formation of acid rain that damages vegetation and architectural structures?",
            "options": {
                "A": "Sulphur(IV) oxide (SO₂)",
                "B": "Methane gas (CH₄)",
                "C": "Carbon(II) oxide gas (CO)",
                "D": "Argon atmospheric gas (Ar)"
            },
            "correct_option": "A",
            "short_teacher_explanation": "Sulphur(IV) oxide (SO₂) reacts with atmospheric moisture and oxygen to form trioxosulphate(IV) and tetraoxosulphate(VI) acids (H₂SO₃ and H₂SO₄), causing acid rain."
        },
        {
            "id": "Q_SS3_CHM_028",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 4,
            "exact_source_topic": "Environmental Chemistry",
            "difficulty": "moderate",
            "question_text": "The greenhouse effect, which contributes to global warming, is caused by atmospheric gases that:",
            "options": {
                "A": "reflect all incoming solar ultraviolet radiation back into space",
                "B": "react chemically with oxygen molecules to deplete tropospheric ozone",
                "C": "absorb outgoing infrared radiation re-emitted from the Earth's surface",
                "D": "condense moisture into permanent cloud layers preventing all precipitation"
            },
            "correct_option": "C",
            "short_teacher_explanation": "Greenhouse gases (such as CO₂, CH₄, and water vapour) allow shortwave solar radiation to pass through but absorb longwave thermal infrared radiation emitted by the Earth, trapping heat."
        },
        {
            "id": "Q_SS3_CHM_029",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 6,
            "exact_source_topic": "Industrial Chemistry",
            "difficulty": "easy",
            "question_text": "In the industrial manufacture of ammonia by the Haber-Bosch process, what finely divided substance is used as the catalyst?",
            "options": {
                "A": "Iron",
                "B": "Platinum",
                "C": "Vanadium(V) oxide",
                "D": "Copper"
            },
            "correct_option": "A",
            "short_teacher_explanation": "Finely divided iron (promoted with Al₂O₃ or K₂O) serves as the catalyst in the Haber process: N₂(g) + 3H₂(g) ⇌ 2NH₃(g) at ~450°C and 200 atm."
        },
        {
            "id": "Q_SS3_CHM_030",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 6,
            "exact_source_topic": "Industrial Chemistry",
            "difficulty": "easy",
            "question_text": "In the petroleum refining industry, the catalytic or thermal breakdown of high-molecular-weight heavy hydrocarbons into lighter, more valuable petrol fractions is called:",
            "options": {
                "A": "polymerization",
                "B": "cracking",
                "C": "reforming",
                "D": "halogenation"
            },
            "correct_option": "B",
            "short_teacher_explanation": "Cracking is the industrial process of breaking down long-chain heavy petroleum hydrocarbons into smaller, more volatile and commercially useful alkanes and alkenes."
        },
        {
            "id": "Q_SS3_CHM_031",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 11,
            "exact_source_topic": "Chemical Calculations Practice",
            "difficulty": "moderate",
            "question_text": "What volume of oxygen gas at standard temperature and pressure (s.t.p.) is required for the complete combustion of 2.0 moles of methane gas, CH₄? (Molar volume of gas at s.t.p. = 22.4 dm³ mol⁻¹)",
            "options": {
                "A": "44.8 dm³",
                "B": "89.6 dm³",
                "C": "22.4 dm³",
                "D": "112.0 dm³"
            },
            "correct_option": "B",
            "short_teacher_explanation": "From the combustion equation CH₄(g) + 2O₂(g) → CO₂(g) + 2H₂O(l), 1 mole of CH₄ reacts with 2 moles of O₂. Thus, 2.0 moles of CH₄ require 4.0 moles of O₂. Volume = 4.0 mol × 22.4 dm³/mol = 89.6 dm³."
        },
        {
            "id": "Q_SS3_CHM_032",
            "class": "SS3",
            "subject": "Chemistry",
            "term": "First Term",
            "source_week": 11,
            "exact_source_topic": "Chemical Calculations Practice",
            "difficulty": "moderate",
            "question_text": "What is the molar concentration of a hydrochloric acid solution if 25.0 cm³ of the acid completely neutralizes 20.0 cm³ of 0.10 mol dm⁻³ sodium hydroxide solution? (Reaction: HCl + NaOH → NaCl + H₂O)",
            "options": {
                "A": "0.080 mol dm⁻³",
                "B": "0.125 mol dm⁻³",
                "C": "0.050 mol dm⁻³",
                "D": "0.160 mol dm⁻³"
            },
            "correct_option": "A",
            "short_teacher_explanation": "Using CaVa / CbVb = na / nb: Ca × 25.0 / (0.10 × 20.0) = 1/1 => Ca = (0.10 × 20.0) / 25.0 = 2.0 / 25.0 = 0.080 mol dm⁻³."
        }
    ]

    for new_q in new_ss3_chm:
        for i, q in enumerate(bank_ss3['Chemistry']):
            if q['id'] == new_q['id']:
                bank_ss3['Chemistry'][i] = new_q
                print(f"Replaced {new_q['id']}")

    # 9. Update mixed rows metadata
    # SS3 Government Q_SS3_GOV_001 to 004: exact_source_topic -> "Military Rule in Nigeria"
    for q in bank_ss3['Government']:
        if q['id'] in ['Q_SS3_GOV_001', 'Q_SS3_GOV_002', 'Q_SS3_GOV_003', 'Q_SS3_GOV_004']:
            q['exact_source_topic'] = "Military Rule in Nigeria"
            q['source_week'] = "1-2"
            print(f"Updated metadata for {q['id']}")

    # SS3 Literature in English Q_SS3_LIT_001 to 004: exact_source_topic -> "Introduction to William Shakespeare's Antony and Cleopatra"
    for q in bank_ss3['Literature in English']:
        if q['id'] in ['Q_SS3_LIT_001', 'Q_SS3_LIT_002', 'Q_SS3_LIT_003', 'Q_SS3_LIT_004']:
            q['exact_source_topic'] = "Introduction to William Shakespeare's Antony and Cleopatra"
            print(f"Updated metadata for {q['id']}")

    # Save JSON files
    with open('data/question_bank_ss2.json', 'w', encoding='utf-8') as f:
        json.dump(bank_ss2, f, indent=2)
    print("Saved data/question_bank_ss2.json")

    with open('data/question_bank_ss3.json', 'w', encoding='utf-8') as f:
        json.dump(bank_ss3, f, indent=2)
    print("Saved data/question_bank_ss3.json")

    # Sync to JS files
    with open('js/question_bank_ss2.js', 'w', encoding='utf-8') as f:
        f.write("/**\n * Master Question Bank: SS2\n * Complete First Term Questions for 17 Subjects\n */\n")
        f.write("window.QUESTION_BANK_SS2 = ")
        json.dump(bank_ss2, f, indent=2)
        f.write(";\n")
    print("Saved js/question_bank_ss2.js")

    with open('js/question_bank_ss3.js', 'w', encoding='utf-8') as f:
        f.write("/**\n * Master Question Bank: SS3\n * Complete First Term Questions for 17 Subjects\n */\n")
        f.write("window.QUESTION_BANK_SS3 = ")
        json.dump(bank_ss3, f, indent=2)
        f.write(";\n")
    print("Saved js/question_bank_ss3.js")

if __name__ == '__main__':
    apply_replacements()
