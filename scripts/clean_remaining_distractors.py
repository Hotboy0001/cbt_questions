import json

with open("data/question_bank_ss1.json", "r", encoding="utf-8") as f:
    ss1 = json.load(f)
with open("data/question_bank_ss2.json", "r", encoding="utf-8") as f:
    ss2 = json.load(f)
with open("data/question_bank_ss3.json", "r", encoding="utf-8") as f:
    ss3 = json.load(f)

banks = {"SS1": ss1, "SS2": ss2, "SS3": ss3}

def update_q(qid, text=None, options=None, correct=None, expl=None):
    cls = qid.split("_")[1]
    bank = banks[cls]
    for subj, qlist in bank.items():
        for q in qlist:
            if q["id"] == qid:
                if text is not None:
                    q["question_text"] = text
                if options is not None:
                    q["options"] = options
                if correct is not None:
                    q["correct_option"] = correct
                if expl is not None:
                    q["short_teacher_explanation"] = expl
                return True
    return False

# 1. Q_SS3_ECO_002: Distinct from SS2 Asian Tigers
update_q(
    "Q_SS3_ECO_002",
    text="Which composite index combines life expectancy, education, and per capita income to measure economic development?",
    options={
        "A": "Human Development Index (HDI)",
        "B": "Consumer Price Index (CPI)",
        "C": "Gross Domestic Product (GDP)",
        "D": "Gini Concentration Coefficient"
    },
    correct="A",
    expl="The HDI measures average achievement in key dimensions of human development: health, knowledge, and standard of living."
)

# 2. Q_SS2_MTH_030: Word problem dimensions
update_q(
    "Q_SS2_MTH_030",
    text="The perimeter of a rectangular garden is 28 m and its area is 48 m². Find its dimensions:",
    options={
        "A": "10 m by 4 m",
        "B": "8 m by 6 m",
        "C": "12 m by 4 m",
        "D": "14 m by 2 m"
    },
    correct="B",
    expl="2(L + W) = 28 gives L + W = 14. L × W = 48 gives roots of x² - 14x + 48 = 0, which are 8 m and 6 m."
)

# 3. Clean remaining long distractors:

# Q_SS2_CHS_014
update_q(
    "Q_SS2_CHS_014",
    options={
        "A": "Implement lawful policies of any elected government impartially",
        "B": "Refuse to execute directives from opposing political parties",
        "C": "Draft partisan campaign manifestos for the ruling party",
        "D": "Actively campaign for parliamentary election candidates"
    },
    correct="A"
)

# Q_SS2_GOV_002
update_q(
    "Q_SS2_GOV_002",
    options={
        "A": "An existing centralized emirate system with organized taxation",
        "B": "The complete absence of traditional monarchies",
        "C": "The widespread conversion to British administrative customs",
        "D": "The direct supervision of villages by European warrant chiefs"
    },
    correct="A"
)

# Q_SS2_GOV_003
update_q(
    "Q_SS2_GOV_003",
    options={
        "A": "Appointment of artificial warrant chiefs without traditional authority",
        "B": "Exemption of local farmers from all community taxes",
        "C": "Absence of British district colonial officers",
        "D": "Opposition of educated urban lawyers and journalists"
    },
    correct="A"
)

# Q_SS2_GOV_008
update_q(
    "Q_SS2_GOV_008",
    options={
        "A": "Return of ex-servicemen after the Second World War",
        "B": "Abolition of secondary schools in the southern provinces",
        "C": "Discovery of gold deposits along the River Niger",
        "D": "Closure of British commercial trading firms"
    },
    correct="A"
)

# Q_SS2_GOV_011
update_q(
    "Q_SS2_GOV_011",
    options={
        "A": "Extensive consultation through village, provincial, and regional conferences",
        "B": "Creation of an executive prime minister position",
        "C": "Establishment of a single national unicameral legislature",
        "D": "Abolition of regional houses of assembly"
    },
    correct="A"
)

# Q_SS2_GOV_012
update_q(
    "Q_SS2_GOV_012",
    options={
        "A": "It was introduced without prior consultation with the Nigerian people",
        "B": "It unified the Northern and Southern legislative councils",
        "C": "It granted full regional financial autonomy",
        "D": "It created a democratic universal adult franchise"
    },
    correct="A"
)

# Q_SS2_GOV_015
update_q(
    "Q_SS2_GOV_015",
    options={
        "A": "Replacing the British monarch with an indigenous ceremonial President",
        "B": "Dissolving the autonomous regional governments",
        "C": "Abolishing the Supreme Court as final appellate court",
        "D": "Banning all political parties across Nigeria"
    },
    correct="A"
)

# Q_SS2_GEO_003
update_q(
    "Q_SS2_GEO_003",
    options={
        "A": "Limestone raw material is bulky and loses weight during processing",
        "B": "Limestone deposits occur exclusively near seaport terminals",
        "C": "Finished cement cannot be transported across state borders",
        "D": "Interstate tariffs prohibit moving unrefined raw stone"
    },
    correct="A"
)

# Q_SS2_ACC_001
update_q(
    "Q_SS2_ACC_001",
    options={
        "A": "Determine the net profit or loss for an accounting period",
        "B": "Record daily cash payments and bank deposits",
        "C": "Calculate personal income tax liabilities for staff",
        "D": "List non-current assets and liabilities at year-end"
    },
    correct="A"
)

# Q_SS2_ACC_006
update_q(
    "Q_SS2_ACC_006",
    options={
        "A": "All drawings, profits, and interest adjust directly in Capital Account",
        "B": "Capital remains fixed while adjustments go to Current Account",
        "C": "Profits are credited to a separate reserve fund",
        "D": "Drawings are written off directly as trade expenses"
    },
    correct="A"
)

# Q_SS2_ACC_010
update_q(
    "Q_SS2_ACC_010",
    options={
        "A": "Original capital investment remains clearly visible and intact",
        "B": "Partners are legally exempt from personal business debts",
        "C": "Annual trading profit calculations are completely unnecessary",
        "D": "Audit examination by statutory tax authorities is waived"
    },
    correct="A"
)

# Q_SS2_ACC_016
update_q(
    "Q_SS2_ACC_016",
    options={
        "A": "Capital and Current account balances are shown separately",
        "B": "Capital and Current accounts are permanently merged into one",
        "C": "Current account balances are omitted from the balance sheet",
        "D": "Partner capital balances are recorded as current liabilities"
    },
    correct="A"
)

# Q_SS2_COM_004
update_q(
    "Q_SS2_COM_004",
    options={
        "A": "It can be misleading and adds to the final product cost",
        "B": "It conceals product specifications from buyers",
        "C": "It prevents consumers from making informed choices",
        "D": "It eliminates competition among rival manufacturers"
    },
    correct="A"
)

# Q_SS2_COM_011
update_q(
    "Q_SS2_COM_011",
    options={
        "A": "Generating foreign exchange earnings and employment",
        "B": "Eliminating the need for domestic food production",
        "C": "Lowering domestic consumer commodity price inflation",
        "D": "Exempting foreign visitors from immigration checks"
    },
    correct="A"
)

# Q_SS2_COM_013
update_q(
    "Q_SS2_COM_013",
    options={
        "A": "Restoring the insured to their prior financial position without profit",
        "B": "Allowing the insured to make a substantial cash profit",
        "C": "Confiscating all undamaged property of the insured",
        "D": "Paying claims before any verifiable loss takes place"
    },
    correct="A"
)

# Q_SS2_COM_014
update_q(
    "Q_SS2_COM_014",
    options={
        "A": "Both parties must disclose all material facts honestly",
        "B": "The underwriter guarantees profit on every policy",
        "C": "The insured can conceal previous accident claims",
        "D": "The insurer can cancel policies without any notice"
    },
    correct="A"
)

# Q_SS2_MKT_013
update_q(
    "Q_SS2_MKT_013",
    options={
        "A": "Firms helping to distribute, promote, and sell goods to buyers",
        "B": "Government revenue tax inspection agents",
        "C": "Factory workers assembling raw industrial materials",
        "D": "Bank directors issuing commercial trading bonds"
    },
    correct="A"
)

# Q_SS2_DGT_010
update_q(
    "Q_SS2_DGT_010",
    options={
        "A": "Search for a value in the first column of a table array",
        "B": "Calculate mathematical averages of a row of numbers",
        "C": "Format font styles and cell background colors",
        "D": "Delete duplicate text entries across a worksheet"
    },
    correct="A"
)

# Q_SS3_PHY_013
update_q(
    "Q_SS3_PHY_013",
    options={
        "A": "Reduce friction and minimize mechanical wear",
        "B": "Increase thermal heat conduction between parts",
        "C": "Magnify the mechanical velocity ratio",
        "D": "Prevent electrical current leaking to the metal casing"
    },
    correct="A"
)

# Q_SS3_ENG_008
update_q(
    "Q_SS3_ENG_008",
    options={
        "A": "Rising tune on non-final items and falling tune on the last item",
        "B": "Falling tune on all items without variation",
        "C": "Rising tune exclusively on the final item",
        "D": "Monotone flat intonation across all listed words"
    },
    correct="A"
)

# Q_SS3_CRS_002
update_q(
    "Q_SS3_CRS_002",
    options={
        "A": "'Render to Caesar the things that are Caesar's, and to God the things that are God's'",
        "B": "'Refuse civil taxation because God owns all earthly wealth'",
        "C": "'Pay taxes only to Jewish religious authorities'",
        "D": "'Offer armed resistance against Roman tax collectors'"
    },
    correct="A"
)

# Q_SS3_ECO_005
update_q(
    "Q_SS3_ECO_005",
    options={
        "A": "Investment in human capital and infrastructure drives industrial growth",
        "B": "Relying solely on crude oil export windfalls",
        "C": "Banning foreign capital investments completely",
        "D": "Neglecting technological education in schools"
    },
    correct="A"
)

# Q_SS3_ECO_009
update_q(
    "Q_SS3_ECO_009",
    options={
        "A": "Acquisition of skills, knowledge, and health that enhance productivity",
        "B": "Purchase of heavy industrial factory machinery",
        "C": "Printing paper currency to increase the money supply",
        "D": "Construction of interstate toll expressways"
    },
    correct="A"
)

# Q_SS3_ECO_012
update_q(
    "Q_SS3_ECO_012",
    options={
        "A": "Physical capital depreciates with wear while human capital embodies knowledge",
        "B": "Physical capital appreciates with wear while skills fade immediately",
        "C": "Physical capital is intangible while human capital is tangible",
        "D": "Human capital cannot improve through formal vocational training"
    },
    correct="A"
)

# Q_SS3_ACC_005
update_q(
    "Q_SS3_ACC_005",
    options={
        "A": "Ownership remains with consignor until consignee sells the goods",
        "B": "Ownership transfers to consignee immediately upon dispatch",
        "C": "Consignee becomes personally liable to purchase all unsold stock",
        "D": "Consignor surrenders all profit claims upon shipping"
    },
    correct="A"
)

# Q_SS3_ACC_020
update_q(
    "Q_SS3_ACC_020",
    options={
        "A": "Prevent anticipating unearned profit before contract completion",
        "B": "Ensure site workers receive quarterly bonus payments",
        "C": "Avoid paying statutory corporate income tax to authorities",
        "D": "Accelerate total contract cash payments from the client"
    },
    correct="A"
)

# Q_SS3_COM_007
update_q(
    "Q_SS3_COM_007",
    options={
        "A": "Applies for new share issues expecting to sell at a quick premium",
        "B": "Sells borrowed shares expecting prices to fall",
        "C": "Buys existing shares expecting prices to rise",
        "D": "Holds fixed government treasury bonds until maturity"
    },
    correct="A"
)

# Q_SS3_COM_015
update_q(
    "Q_SS3_COM_015",
    options={
        "A": "Inadequate transport and port infrastructure",
        "B": "Complete absence of wholesale trade merchants",
        "C": "Universal adoption of a single West African currency",
        "D": "Total elimination of regional customs tariffs"
    },
    correct="A"
)

# Q_SS3_COM_019
update_q(
    "Q_SS3_COM_019",
    options={
        "A": "Promote duty-free trade of originating goods within West Africa",
        "B": "Subsidize agricultural exports to European nations",
        "C": "Ban commercial passenger flights across West Africa",
        "D": "Nationalize private commercial transport companies"
    },
    correct="A"
)

# Q_SS3_COM_020
update_q(
    "Q_SS3_COM_020",
    options={
        "A": "Currency exchange volatility and diverse trade regulations",
        "B": "Universal adoption of identical trade documentation forms",
        "C": "Complete absence of maritime shipping vessels",
        "D": "Total elimination of cross-border customs checkpoints"
    },
    correct="A"
)

# Q_SS3_COM_021
update_q(
    "Q_SS3_COM_021",
    options={
        "A": "Formal international agreements setting rules for cross-border trade",
        "B": "Informal agreements between local village market traders",
        "C": "Domestic court injunctions restricting factory production",
        "D": "State tax collection policies for municipal stalls"
    },
    correct="A"
)

# Q_SS3_MKT_012
update_q(
    "Q_SS3_MKT_012",
    options={
        "A": "Seller pays freight and insurance charges to destination port",
        "B": "Buyer pays all sea transit and handling charges",
        "C": "Goods are transported without commercial insurance cover",
        "D": "Title to goods remains with shipping carrier permanently"
    },
    correct="A"
)

# Save all
with open("data/question_bank_ss1.json", "w", encoding="utf-8") as f:
    json.dump(ss1, f, indent=2)
with open("data/question_bank_ss2.json", "w", encoding="utf-8") as f:
    json.dump(ss2, f, indent=2)
with open("data/question_bank_ss3.json", "w", encoding="utf-8") as f:
    json.dump(ss3, f, indent=2)

with open("js/question_bank_ss1.js", "w", encoding="utf-8") as f:
    f.write("window.QUESTION_BANK_SS1 = " + json.dumps(ss1, indent=2) + ";\n")
with open("js/question_bank_ss2.js", "w", encoding="utf-8") as f:
    f.write("window.QUESTION_BANK_SS2 = " + json.dumps(ss2, indent=2) + ";\n")
with open("js/question_bank_ss3.js", "w", encoding="utf-8") as f:
    f.write("window.QUESTION_BANK_SS3 = " + json.dumps(ss3, indent=2) + ";\n")

print("Successfully cleaned remaining long distractors and saved banks.")
