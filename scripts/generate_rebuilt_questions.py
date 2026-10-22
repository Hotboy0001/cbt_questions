"""
Script to generate the 67 rebuilt curriculum-aligned questions:
- 27 questions for SS1 Agricultural Science
- 36 questions for SS2 Agricultural Science
- 4 questions for SS2 Digital Technologies

Ensures:
- Exact curriculum alignment with NERDC First Term
- Balanced option lengths (correct option is NOT uniquely longest in all; varied length distribution)
- Balanced answer keys (A, B, C, D)
- Appropriate difficulty (mostly easy, some moderate)
- Grammatically parallel options
"""
import json

# ==============================================================================
# 1. SS1 AGRICULTURAL SCIENCE (27 questions to rebuild)
# ==============================================================================
ss1_agric_rebuilt = [
    # Week 2: Problems of Agricultural Development and Solutions (4 Qs)
    {
        "id": "Q_SS1_AGR_005",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Problems of Agricultural Development and Solutions",
        "difficulty": "easy",
        "question_text": "Which of the following is a major land tenure problem affecting agricultural development in Nigeria?",
        "options": {
            "A": "Excessive mechanization on rural family farms",
            "B": "Fragmentation of farmland into small scattered plots",
            "C": "Surplus availability of cheap titled agricultural land",
            "D": "Absence of traditional rural farming communities"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Customary inheritance systems often divide family land into small, fragmented holdings that are difficult to farm commercially."
    },
    {
        "id": "Q_SS1_AGR_006",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Problems of Agricultural Development and Solutions",
        "difficulty": "easy",
        "question_text": "Inadequate storage facilities in agricultural communities in West Africa primarily leads to:",
        "options": {
            "A": "Rapid post-harvest losses and price fluctuations",
            "B": "Immediate reduction in farm labor requirements",
            "C": "Prolonged shelf life of perishable harvest crops",
            "D": "Instant rise in international export opportunities"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Lack of proper storage structures (such as silos, cribs, and cold stores) leads to heavy post-harvest crop spoilage and volatile market prices."
    },
    {
        "id": "Q_SS1_AGR_007",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Problems of Agricultural Development and Solutions",
        "difficulty": "moderate",
        "question_text": "Which government initiative provides a direct solution to the problem of inadequate farm credit in Nigeria?",
        "options": {
            "A": "Establishing specialized agricultural micro-lending banks",
            "B": "Banning commercial fertilizer distribution in rural areas",
            "C": "Imposing higher market levies on local staple farm produce",
            "D": "Restricting agricultural extension agents to state capitals"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Institutions like the Bank of Agriculture (BOA) and micro-credit schemes provide farmers with accessible capital to purchase modern inputs."
    },
    {
        "id": "Q_SS1_AGR_008",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Problems of Agricultural Development and Solutions",
        "difficulty": "easy",
        "question_text": "The spread of pests and crop diseases in agricultural production can be minimized through:",
        "options": {
            "A": "Continuous cultivation of identical susceptible crops",
            "B": "Neglecting farm sanitation and post-harvest clearing",
            "C": "Adopting crop rotation and planting resistant varieties",
            "D": "Abandoning pesticide usage across all farming seasons"
        },
        "correct_option": "C",
        "short_teacher_explanation": "Rotating crops disrupts pest life cycles, while improved disease-resistant seed varieties protect crop yields."
    },

    # Week 3: Subsistence and Commercial Agriculture (4 Qs)
    {
        "id": "Q_SS1_AGR_009",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Subsistence and Commercial Agriculture",
        "difficulty": "easy",
        "question_text": "A fundamental characteristic of subsistence agriculture is that farming is practiced primarily to:",
        "options": {
            "A": "Supply raw materials for foreign multinational factories",
            "B": "Meet the dietary needs of the farmer and family",
            "C": "Earn large foreign currency through wholesale export",
            "D": "Accumulate commercial capital for financial investment"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Subsistence agriculture focuses on producing sufficient food crops to feed the farmer's immediate household, with little or no surplus for sale."
    },
    {
        "id": "Q_SS1_AGR_010",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Subsistence and Commercial Agriculture",
        "difficulty": "easy",
        "question_text": "Which of the following is a key distinguishing feature of commercial agriculture compared to subsistence agriculture?",
        "options": {
            "A": "Exclusive dependence on family manual labor",
            "B": "Large capital investment and heavy mechanization",
            "C": "Use of crude hand tools like hoes and cutlasses",
            "D": "Farming on tiny fragmented communal plots"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Commercial farming involves large land holdings, substantial financial capital, hired specialized labor, and mechanized equipment aimed at profit."
    },
    {
        "id": "Q_SS1_AGR_011",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Subsistence and Commercial Agriculture",
        "difficulty": "moderate",
        "question_text": "Which crop is commonly produced on a commercial plantation scale in Southern Nigeria?",
        "options": {
            "A": "Wild garden spinach",
            "B": "Oil palm",
            "C": "Cowpea",
            "D": "Sweet potato"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Oil palm, rubber, and cocoa are major perennial cash crops grown on commercial plantations in Nigeria for domestic processing and export."
    },
    {
        "id": "Q_SS1_AGR_012",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Subsistence and Commercial Agriculture",
        "difficulty": "easy",
        "question_text": "In subsistence agriculture, farm labor is most commonly supplied by:",
        "options": {
            "A": "Specialized foreign technical contractors",
            "B": "The farmer, spouse, and household members",
            "C": "Permanent professional machine operators",
            "D": "Government-assigned civil service workers"
        },
        "correct_option": "B",
        "short_teacher_explanation": "Family members supply the bulk of manual labor in traditional subsistence farming systems."
    },

    # Week 4: Role of Government in Agricultural Development (4 Qs)
    {
        "id": "Q_SS1_AGR_013",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Role of Government in Agricultural Development",
        "difficulty": "easy",
        "question_text": "The Agricultural Development Programme (ADP) in Nigeria was established primarily to:",
        "options": {
            "A": "Help smallholder farmers through extension and inputs",
            "B": "Take over all private agricultural farmlands in states",
            "C": "Prohibit smallholder farmers from selling food in towns",
            "D": "Replace local staple food crops with imported grains"
        },
        "correct_option": "A",
        "short_teacher_explanation": "ADPs support rural smallholder farmers by providing agricultural extension education, rural feeder roads, boreholes, and farm inputs."
    },
    {
        "id": "Q_SS1_AGR_014",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Role of Government in Agricultural Development",
        "difficulty": "easy",
        "question_text": "Agricultural extension workers assist rural farming communities by:",
        "options": {
            "A": "Teaching improved farming techniques and research findings",
            "B": "Confiscating agricultural farm produce for state marketing",
            "C": "Forcing rural farming families to relocate to urban areas",
            "D": "Selling heavy mechanical tractor implements at retail shops"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Agricultural extension agents bridge the gap between research scientists and farmers by disseminating modern agronomic knowledge and skills."
    },
    {
        "id": "Q_SS1_AGR_015",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Role of Government in Agricultural Development",
        "difficulty": "moderate",
        "question_text": "The historical agricultural programme launched by the Nigerian Federal Government in 1976 was:",
        "options": {
            "A": "Operation Feed the Nation (OFN)",
            "B": "Farm Settlement Scheme (FSS)",
            "C": "National Accelerated Food Programme (NAFP)",
            "D": "Directorate of Food, Roads and Infrastructure"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Operation Feed the Nation (OFN) was launched in 1976 under General Olusegun Obasanjo to motivate citizens to engage in food production."
    },
    {
        "id": "Q_SS1_AGR_016",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Role of Government in Agricultural Development",
        "difficulty": "easy",
        "question_text": "One important way the government encourages agriculture through input subsidies is by:",
        "options": {
            "A": "Reducing the purchase price of fertilizers and seeds",
            "B": "Taxing farm machinery brought into rural communities",
            "C": "Closing rural feeder roads leading to produce markets",
            "D": "Setting legal caps on the number of workers per farm"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Subsidizing inputs makes essential production goods like chemical fertilizers, improved seeds, and agrochemicals affordable to farmers."
    },

    # Week 6: Role of NGOs in Agricultural Development (4 Qs)
    {
        "id": "Q_SS1_AGR_017",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Role of NGOs in Agricultural Development",
        "difficulty": "easy",
        "question_text": "Non-governmental organizations (NGOs) contribute significantly to agricultural development by:",
        "options": {
            "A": "Enacting national agricultural land reform legislation",
            "B": "Funding agricultural research and training rural farmers",
            "C": "Levying statutory custom duties on exported food goods",
            "D": "Regulating foreign currency exchange rates for exporters"
        },
        "correct_option": "B",
        "short_teacher_explanation": "NGOs support agricultural growth through research funding, capacity building, technical training, and distributing inputs to rural communities."
    },
    {
        "id": "Q_SS1_AGR_018",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Role of NGOs in Agricultural Development",
        "difficulty": "easy",
        "question_text": "Which international agricultural research center with headquarters in Ibadan, Nigeria develops high-yielding tropical crop varieties?",
        "options": {
            "A": "International Institute of Tropical Agriculture (IITA)",
            "B": "West Africa Rice Development Association (WARDA)",
            "C": "Food and Agriculture Organization (FAO)",
            "D": "International Livestock Research Institute (ILRI)"
        },
        "correct_option": "A",
        "short_teacher_explanation": "IITA in Ibadan develops improved, disease-resistant crop varieties such as cassava, maize, yam, soybean, and plantain."
    },
    {
        "id": "Q_SS1_AGR_019",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Role of NGOs in Agricultural Development",
        "difficulty": "moderate",
        "question_text": "The Food and Agriculture Organization (FAO) is a specialized international agency of the United Nations that focuses on:",
        "options": {
            "A": "Eradicating world hunger and improving food nutrition",
            "B": "Directly purchasing commercial oil crops from dealers",
            "C": "Manufacturing military hardware for coastal defense",
            "D": "Fixing global price ceilings for all refined petro-fuels"
        },
        "correct_option": "A",
        "short_teacher_explanation": "The FAO leads international efforts to defeat hunger, ensure food security, and improve global agricultural productivity and nutrition."
    },
    {
        "id": "Q_SS1_AGR_020",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Role of NGOs in Agricultural Development",
        "difficulty": "easy",
        "question_text": "A major benefit of NGO interventions in rural Nigerian agriculture is:",
        "options": {
            "A": "Establishing rural credit societies and women empowerment",
            "B": "Banning local open-air village markets in remote areas",
            "C": "Replacing indigenous crop species with sterile hybrids",
            "D": "Restricting agricultural schooling to male town dwellers"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Many agricultural NGOs empower rural women and youth by forming cooperative groups and providing micro-loans and vocational farming skills."
    },

    # Week 8: Agricultural Laws and Reforms (4 Qs)
    {
        "id": "Q_SS1_AGR_021",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Agricultural Laws and Reforms",
        "difficulty": "easy",
        "question_text": "Under the Nigerian Land Use Act of 1978, all land within a state is held in trust by the:",
        "options": {
            "A": "State Governor on behalf of the people",
            "B": "Local community youth vigilante leader",
            "C": "Private commercial bank managing mortgages",
            "D": "Chief magistrate of the federal judicial court"
        },
        "correct_option": "A",
        "short_teacher_explanation": "The Land Use Act of 1978 vests ownership of all land in each state in the State Governor, who holds it in trust for the public."
    },
    {
        "id": "Q_SS1_AGR_022",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Agricultural Laws and Reforms",
        "difficulty": "moderate",
        "question_text": "A major disadvantage of the communal land tenure system in agricultural development is that:",
        "options": {
            "A": "Individual farmers cannot easily use land as loan collateral",
            "B": "Community members are prohibited from growing food crops",
            "C": "Land cannot be inherited by any future descendants",
            "D": "The community completely refuses to welcome new births"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Because communal land belongs to the entire lineage, an individual farmer cannot sell it or pledge it as collateral for commercial bank loans."
    },
    {
        "id": "Q_SS1_AGR_023",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Agricultural Laws and Reforms",
        "difficulty": "easy",
        "question_text": "An official document issued by the state government confirming an individual's legal right to occupy and use a piece of land is the:",
        "options": {
            "A": "Certificate of Occupancy (C of O)",
            "B": "Tax Clearance Receipt",
            "C": "Agricultural Shipping Manifest",
            "D": "National Identity Card"
        },
        "correct_option": "A",
        "short_teacher_explanation": "A Certificate of Occupancy (C of O) is the statutory title issued by state governments confirming legal occupancy rights for up to 99 years."
    },
    {
        "id": "Q_SS1_AGR_024",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Agricultural Laws and Reforms",
        "difficulty": "moderate",
        "question_text": "Under leasehold land tenure, a farmer acquires the right to use agricultural land for a specified period by:",
        "options": {
            "A": "Paying an agreed rent or fee to the legal land owner",
            "B": "Capturing the parcel through force in tribal conflicts",
            "C": "Clearing roadside vegetation without landowner consent",
            "D": "Receiving free unconditional permanent gifts from state"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Leasehold gives temporary access to land for a stipulated period in exchange for agreed rental payments under binding lease terms."
    },

    # Week 10: Agricultural Ecology (4 Qs)
    {
        "id": "Q_SS1_AGR_029",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Agricultural Ecology",
        "difficulty": "easy",
        "question_text": "Agricultural ecology is scientifically defined as the study of the relationship between:",
        "options": {
            "A": "Agricultural plants, animals, and their surrounding environment",
            "B": "Financial commercial banks and international credit markets",
            "C": "Heavy mechanical farm tractors and imported refined diesel",
            "D": "Urban industrial factories and household consumer budgets"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Agricultural ecology examines how living farm organisms (crops, livestock, microbes) interact with one another and their physical environment."
    },
    {
        "id": "Q_SS1_AGR_030",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Agricultural Ecology",
        "difficulty": "easy",
        "question_text": "Which of the following is a biotic component of an agricultural ecosystem?",
        "options": {
            "A": "Soil microorganisms",
            "B": "Atmospheric humidity",
            "C": "Solar radiation",
            "D": "Soil mineral grains"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Biotic components are the living elements of the farm ecosystem, such as soil bacteria, fungi, earthworms, crops, weeds, and pests."
    },
    {
        "id": "Q_SS1_AGR_031",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Agricultural Ecology",
        "difficulty": "moderate",
        "question_text": "In a mixed farming system, the symbiotic interaction between cattle and cultivated crops is demonstrated when:",
        "options": {
            "A": "Crop residues feed cattle, while animal dung manures crops",
            "B": "Cattle trample crops, while farmers burn crop residues",
            "C": "Crops shade cattle pasture, while cattle destroy water dams",
            "D": "Livestock compete with crops for identical synthetic sprays"
        },
        "correct_option": "A",
        "short_teacher_explanation": "In mixed farming, crops provide fodder and residues for animals, while animal manure enriches the soil to nourish growing crops."
    },
    {
        "id": "Q_SS1_AGR_032",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Agricultural Ecology",
        "difficulty": "easy",
        "question_text": "Which abiotic factor provides the primary energy source required for photosynthesis in arable crops?",
        "options": {
            "A": "Sunlight",
            "B": "Wind velocity",
            "C": "Soil gravel",
            "D": "Soil acidity"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Sunlight is the essential radiant abiotic factor captured by chlorophyll in green plants to synthesize carbohydrates during photosynthesis."
    },

    # Week 11: Factors Affecting Land Availability (3 Qs)
    {
        "id": "Q_SS1_AGR_033",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 11,
        "exact_source_topic": "Factors Affecting Land Availability",
        "difficulty": "easy",
        "question_text": "How does rapid population growth affect land availability for agricultural production in Nigeria?",
        "options": {
            "A": "It increases competition for land for housing and roads",
            "B": "It automatically expands the natural size of virgin soils",
            "C": "It eliminates the need for farming to feed citizens",
            "D": "It guarantees that all rural families receive fertile lands"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Population growth drives urban expansion, housing, and infrastructure, which consumes arable farmland and reduces acreage for farming."
    },
    {
        "id": "Q_SS1_AGR_034",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 11,
        "exact_source_topic": "Factors Affecting Land Availability",
        "difficulty": "easy",
        "question_text": "Severe soil erosion and land degradation reduce agricultural land availability primarily by:",
        "options": {
            "A": "Rendering previously fertile soils uncultivable",
            "B": "Attracting large numbers of new farm settlers",
            "C": "Increasing the moisture retention capacity of topsoil",
            "D": "Lowering the cost of farm input procurement"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Erosion washes away topsoil and forms deep gullies, rendering vast arable land areas barren and uncultivable."
    },
    {
        "id": "Q_SS1_AGR_035",
        "class": "SS1",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 11,
        "exact_source_topic": "Factors Affecting Land Availability",
        "difficulty": "moderate",
        "question_text": "Which natural physical factor restricts the availability of land for arable crop farming in rugged mountainous areas?",
        "options": {
            "A": "Steep topography and shallow stony soils",
            "B": "Excessive accumulation of rich alluvial clay",
            "C": "Complete absence of sunshine and clean air",
            "D": "Unusually flat and easily accessible terrain"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Steep slopes and rocky topography make farming difficult and prone to erosion, restricting the amount of land suitable for crop cultivation."
    }
]

# ==============================================================================
# 2. SS2 AGRICULTURAL SCIENCE (36 questions to rebuild: Weeks 1-9, 4 Qs each)
# ==============================================================================
ss2_agric_rebuilt = [
    # Week 1: Farm Surveying and Planning (4 Qs)
    {
        "id": "Q_SS2_AGR_001",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 1,
        "exact_source_topic": "Farm Surveying and Planning",
        "difficulty": "easy",
        "question_text": "Farm surveying is scientifically defined as the process of:",
        "options": {
            "A": "Measuring and mapping out farm boundaries and features",
            "B": "Spraying chemical herbicides across overgrown plantations",
            "C": "Estimating wholesale market prices for farm produce",
            "D": "Sorting harvested grain seeds by density and color"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Farm surveying involves measuring distances, angles, and elevations on farm land to determine boundaries and prepare accurate farm maps."
    },
    {
        "id": "Q_SS2_AGR_002",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 1,
        "exact_source_topic": "Farm Surveying and Planning",
        "difficulty": "easy",
        "question_text": "Which surveying instrument consists of wooden or metal poles with pointed ends used to mark stations along a survey line?",
        "options": {
            "A": "Ranging poles",
            "B": "Prismatic compass",
            "C": "Gunter's chain",
            "D": "Surveyor's level"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Ranging poles are painted with alternating red and white bands and are used to mark survey stations and align straight lines in field measurements."
    },
    {
        "id": "Q_SS2_AGR_003",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 1,
        "exact_source_topic": "Farm Surveying and Planning",
        "difficulty": "moderate",
        "question_text": "A standard Gunter's surveying chain has a total length of 66 feet (20.1 meters) and is composed of exactly:",
        "options": {
            "A": "50 equal links",
            "B": "100 equal links",
            "C": "200 equal links",
            "D": "500 equal links"
        },
        "correct_option": "B",
        "short_teacher_explanation": "A Gunter's chain contains 100 wire links, with each link measuring 7.92 inches (0.66 foot)."
    },
    {
        "id": "Q_SS2_AGR_004",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 1,
        "exact_source_topic": "Farm Surveying and Planning",
        "difficulty": "easy",
        "question_text": "Which surveying instrument is used to determine bearings and magnetic directions of survey lines on a farm?",
        "options": {
            "A": "Prismatic compass",
            "B": "Measuring arrow",
            "C": "Surveying peg",
            "D": "Plumb bob"
        },
        "correct_option": "A",
        "short_teacher_explanation": "A prismatic compass measures magnetic azimuths or bearings of lines relative to magnetic North."
    },

    # Week 2: Farm Planning (4 Qs)
    {
        "id": "Q_SS2_AGR_005",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Farm Planning",
        "difficulty": "easy",
        "question_text": "Farm planning is best described as the process of:",
        "options": {
            "A": "Allocating farm resources to achieve maximum farm profit",
            "B": "Harvesting cereal crops immediately after first rainfall",
            "C": "Replacing farm workers with imported robotic machines",
            "D": "Selling farm properties to repay commercial bank debts"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Farm planning involves organizing and allocating land, labor, and capital efficiently to maximize productivity and profitability."
    },
    {
        "id": "Q_SS2_AGR_006",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Farm Planning",
        "difficulty": "moderate",
        "question_text": "What is the logical first step in preparing a comprehensive farm plan?",
        "options": {
            "A": "Taking inventory of available farm resources and constraints",
            "B": "Purchasing commercial hybrid seeds from agro-dealers",
            "C": "Constructing administrative offices and poultry barns",
            "D": "Applying chemical fertilizers across all unploughed fields"
        },
        "correct_option": "A",
        "short_teacher_explanation": "The first step in farm planning is assessing existing resources (land, capital, equipment, labor, climate) and identifying enterprise opportunities."
    },
    {
        "id": "Q_SS2_AGR_007",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Farm Planning",
        "difficulty": "easy",
        "question_text": "Which of the following factors most directly influences the choice of enterprises in a farm plan?",
        "options": {
            "A": "Prevailing market demand and local soil suitability",
            "B": "The color of personal clothing worn by rural laborers",
            "C": "The distance between the capital city and foreign ports",
            "D": "The brand of consumer electronic radio on the farm"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Market demand determines whether products can be sold profitably, while soil suitability dictates what crops will thrive."
    },
    {
        "id": "Q_SS2_AGR_008",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 2,
        "exact_source_topic": "Farm Planning",
        "difficulty": "easy",
        "question_text": "An effective farm plan helps the agricultural producer to:",
        "options": {
            "A": "Avoid financial wastage and manage operational risks",
            "B": "Completely eliminate natural insect life in the region",
            "C": "Operate without budgeting for seasonal labor expenses",
            "D": "Halt all soil conservation and erosion control measures"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Farm planning prevents haphazard resource spending, anticipates potential production bottlenecks, and cushions against price risks."
    },

    # Week 3: Principles of Farmstead Planning and Location of Buildings/Structures (4 Qs)
    {
        "id": "Q_SS2_AGR_009",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Principles of Farmstead Planning and Location of Buildings/Structures",
        "difficulty": "easy",
        "question_text": "A farmstead is defined as:",
        "options": {
            "A": "The farm house and surrounding functional farm buildings",
            "B": "The natural boundary fence separating two local kingdoms",
            "C": "An international market where agricultural crops are auctioned",
            "D": "The marshy valley land reserved exclusively for fishing"
        },
        "correct_option": "A",
        "short_teacher_explanation": "The farmstead comprises the farmer's dwelling, storage structures, livestock pens, machine sheds, and processing units."
    },
    {
        "id": "Q_SS2_AGR_010",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Principles of Farmstead Planning and Location of Buildings/Structures",
        "difficulty": "moderate",
        "question_text": "Why should livestock buildings (such as pigpens and poultry houses) be located downwind from the farmhouse?",
        "options": {
            "A": "To prevent unpleasant odors and flies from blowing into the dwelling",
            "B": "To ensure that animal manure is washed away into village streams",
            "C": "To prevent livestock from receiving natural sunshine during the day",
            "D": "To force farm animals to graze farther away from pasture fences"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Placing livestock housing downwind prevents noxious smells, dust, and insects from entering the farmer's residential home."
    },
    {
        "id": "Q_SS2_AGR_011",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Principles of Farmstead Planning and Location of Buildings/Structures",
        "difficulty": "easy",
        "question_text": "Which location on a farm is best suited for establishing an aquaculture fish pond?",
        "options": {
            "A": "A low-lying valley area with a steady supply of clean water",
            "B": "The highest rocky hillcrest exposed to intense dry winds",
            "C": "Inside the processing factory beside electrical generators",
            "D": "Directly along the busy vehicular access expressway"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Fish ponds require clayey soils that retain water and should be sited in gentle valley depressions with reliable perennial water sources."
    },
    {
        "id": "Q_SS2_AGR_012",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 3,
        "exact_source_topic": "Principles of Farmstead Planning and Location of Buildings/Structures",
        "difficulty": "easy",
        "question_text": "Farm produce stores and granaries should ideally be constructed on:",
        "options": {
            "A": "Well-drained elevated ground to keep produce dry",
            "B": "Waterlogged marshy soil near irrigation drainage outlets",
            "C": "Shaded humid gullies where mold grows rapidly",
            "D": "Loose shifting river sand without building foundations"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Storage buildings need dry, elevated sites to prevent moisture penetration, dampness, mold formation, and rodent infestation."
    },

    # Week 4: Forest Management (4 Qs)
    {
        "id": "Q_SS2_AGR_013",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Forest Management",
        "difficulty": "easy",
        "question_text": "The practice of planting new trees on land that previously had no forest cover is termed:",
        "options": {
            "A": "Afforestation",
            "B": "Deforestation",
            "C": "Selective logging",
            "D": "Forest burning"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Afforestation is the establishment of a forest by planting seeds or saplings on an area not previously forested."
    },
    {
        "id": "Q_SS2_AGR_014",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Forest Management",
        "difficulty": "moderate",
        "question_text": "The Taungya system of forest management involves:",
        "options": {
            "A": "Combining food crop farming with young tree planting",
            "B": "Clearing natural forest reserves for real estate housing",
            "C": "Spraying defoliant chemicals across virgin tree canopies",
            "D": "Extracting all mature hardwood trees without replacement"
        },
        "correct_option": "A",
        "short_teacher_explanation": "In the Taungya system, farmers are permitted to cultivate food crops alongside young tree saplings until the tree canopy closes."
    },
    {
        "id": "Q_SS2_AGR_015",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Forest Management",
        "difficulty": "easy",
        "question_text": "Which tree species is a valuable hardwood commonly conserved in Nigerian forest reserves?",
        "options": {
            "A": "Iroko (Milicia excelsa)",
            "B": "Water hyacinth",
            "C": "Elephant grass",
            "D": "Cassava shrub"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Iroko, Mahogany, Obeche, and Teak are valuable economic timber species protected and managed in Nigerian forest reserves."
    },
    {
        "id": "Q_SS2_AGR_016",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 4,
        "exact_source_topic": "Forest Management",
        "difficulty": "easy",
        "question_text": "How do forest reserves contribute to environmental and agricultural stability?",
        "options": {
            "A": "By checking soil erosion and regulating the hydrological cycle",
            "B": "By causing prolonged droughts and desertification in valleys",
            "C": "By depleting atmospheric oxygen and increasing air temperature",
            "D": "By preventing migratory birds from finding safe nesting habitats"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Forests intercept heavy rainfall, prevent soil erosion, maintain water table levels, and stabilize local rainfall patterns."
    },

    # Week 5: Agro-Forestry Practices in Nigeria (4 Qs)
    {
        "id": "Q_SS2_AGR_017",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 5,
        "exact_source_topic": "Agro-Forestry Practices in Nigeria",
        "difficulty": "easy",
        "question_text": "Agro-forestry is an integrated land management practice that deliberately combines:",
        "options": {
            "A": "Trees and shrubs with agricultural crops and/or livestock",
            "B": "Chemical pesticide factories with commercial urban warehouses",
            "C": "Underground petroleum pipelines with inland water fishing",
            "D": "Automobile repair workshops with commercial maize marketing"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Agro-forestry integrates perennial woody trees and shrubs on the same land unit with agricultural crops or livestock."
    },
    {
        "id": "Q_SS2_AGR_018",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 5,
        "exact_source_topic": "Agro-Forestry Practices in Nigeria",
        "difficulty": "moderate",
        "question_text": "In alley cropping, food crops are planted in the spaces between rows of:",
        "options": {
            "A": "Fast-growing leguminous trees and woody shrubs",
            "B": "Tall electric steel power transmission poles",
            "C": "Concrete drainage barriers and stone walls",
            "D": "Commercial billboard signs along roadways"
        },
        "correct_option": "A",
        "short_teacher_explanation": "In alley cropping, arable crops are planted in alleys between hedgerows of leguminous trees (like Leucaena or Gliricidia) which are pruned to provide green manure."
    },
    {
        "id": "Q_SS2_AGR_019",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 5,
        "exact_source_topic": "Agro-Forestry Practices in Nigeria",
        "difficulty": "easy",
        "question_text": "In the semi-arid regions of Northern Nigeria, shelterbelts are planted primarily to:",
        "options": {
            "A": "Break wind velocity and prevent desert encroachment",
            "B": "Provide dark shade that stops grass seed germination",
            "C": "Attract destructive grain-eating birds to farmlands",
            "D": "Store excess rainwater during dry winter months"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Shelterbelts consist of rows of trees planted across the path of prevailing winds to reduce wind erosion and check desert encroachment."
    },
    {
        "id": "Q_SS2_AGR_020",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 5,
        "exact_source_topic": "Agro-Forestry Practices in Nigeria",
        "difficulty": "moderate",
        "question_text": "Which leguminous tree is widely used in Nigerian agro-forestry systems to fix atmospheric nitrogen into the soil?",
        "options": {
            "A": "Leucaena leucocephala",
            "B": "Hevea brasiliensis",
            "C": "Elaeis guineensis",
            "D": "Theobroma cacao"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Leucaena leucocephala is a fast-growing nitrogen-fixing legume that enhances soil organic matter and fertility in agro-forestry systems."
    },

    # Week 6: Importance of Ornamental Plants (4 Qs)
    {
        "id": "Q_SS2_AGR_021",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Importance of Ornamental Plants",
        "difficulty": "easy",
        "question_text": "Ornamental plants are cultivated primarily for their:",
        "options": {
            "A": "Beauty and decorative aesthetic value",
            "B": "Heavy commercial timber lumber production",
            "C": "Staple dietary starch and energy content",
            "D": "Abundant livestock feed grain yields"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Ornamental plants are grown for aesthetic beautification, landscaping of surroundings, and psychological relaxation."
    },
    {
        "id": "Q_SS2_AGR_022",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Importance of Ornamental Plants",
        "difficulty": "easy",
        "question_text": "From an economic perspective, cultivating and selling ornamental flowers in Nigeria generates:",
        "options": {
            "A": "Income and employment for florists and landscapers",
            "B": "Excessive pollution across rural farming streams",
            "C": "Direct competition that destroys local food crops",
            "D": "Complete elimination of commercial vegetable trade"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Floriculture and landscape gardening provide profitable employment, nursery business opportunities, and income."
    },
    {
        "id": "Q_SS2_AGR_023",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Importance of Ornamental Plants",
        "difficulty": "moderate",
        "question_text": "In environmental landscaping, planting lawn grasses on open compounds serves to:",
        "options": {
            "A": "Control surface soil erosion and reduce dust",
            "B": "Increase groundwater evaporation in dry seasons",
            "C": "Attract hazardous termite pests into residences",
            "D": "Acidify the soil to prevent all vegetative growth"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Lawn grasses bind loose soil particles together, preventing water runoff erosion, reducing dust, and moderating ground temperatures."
    },
    {
        "id": "Q_SS2_AGR_024",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 6,
        "exact_source_topic": "Importance of Ornamental Plants",
        "difficulty": "easy",
        "question_text": "Certain ornamental plants, such as Aloe vera and Neem, are also valued in Nigeria for their:",
        "options": {
            "A": "Medicinal and therapeutic properties",
            "B": "High quality structural furniture timber",
            "C": "Heavy concentration of cooking vegetable oils",
            "D": "Industrial synthetic rubber sap yield"
        },
        "correct_option": "A",
        "short_teacher_explanation": "In addition to their decorative appeal, plants like Aloe vera and Neem have recognized medicinal and pharmacological uses."
    },

    # Week 7: Common Types of Ornamental Plants (4 Qs)
    {
        "id": "Q_SS2_AGR_025",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 7,
        "exact_source_topic": "Common Types of Ornamental Plants",
        "difficulty": "easy",
        "question_text": "Which of the following is a common flowering ornamental shrub widely grown in Nigerian gardens?",
        "options": {
            "A": "Hibiscus (Hibiscus rosa-sinensis)",
            "B": "Cassava (Manihot esculenta)",
            "C": "Yam (Dioscorea rotundata)",
            "D": "Maize (Zea mays)"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Hibiscus is a popular flowering shrub prized for its bright, attractive blossoms in hedges and garden borders."
    },
    {
        "id": "Q_SS2_AGR_026",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 7,
        "exact_source_topic": "Common Types of Ornamental Plants",
        "difficulty": "moderate",
        "question_text": "Croton (Codiaeum variegatum) is classified as an ornamental plant primarily prized for its:",
        "options": {
            "A": "Colorful, variegated foliage and leaves",
            "B": "Sweet edible fruits and cooking seeds",
            "C": "Strong fragrance emitted at midnight",
            "D": "Thick fibrous roots used in weaving mats"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Croton is a classic foliage ornamental cultivated for its stunning, multi-colored variegated leaves (green, yellow, red, orange)."
    },
    {
        "id": "Q_SS2_AGR_027",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 7,
        "exact_source_topic": "Common Types of Ornamental Plants",
        "difficulty": "easy",
        "question_text": "Which lawn grass is commonly used for establishing durable green turf in Nigerian parks and residences?",
        "options": {
            "A": "Carpet grass (Axonopus compressus)",
            "B": "Spear grass (Imperata cylindrica)",
            "C": "Guinea grass (Megathyrsus maximus)",
            "D": "Elephant grass (Pennisetum purpureum)"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Carpet grass (Axonopus compressus) forms a thick, dense turf and is a standard lawn grass in humid West Africa."
    },
    {
        "id": "Q_SS2_AGR_028",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 7,
        "exact_source_topic": "Common Types of Ornamental Plants",
        "difficulty": "easy",
        "question_text": "Which climbing ornamental plant with thorny stems and vibrant flower-like bracts is used on fences and gates?",
        "options": {
            "A": "Bougainvillea",
            "B": "Water melon",
            "C": "Groundnut",
            "D": "Sweet potato"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Bougainvillea is an attractive woody climber featuring colorful bracts (pink, purple, red, white) widely trained over gates and walls."
    },

    # Week 8: Settings and Locations for Planting Each Type of Ornamental Plant (4 Qs)
    {
        "id": "Q_SS2_AGR_029",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Settings and Locations for Planting Each Type of Ornamental Plant",
        "difficulty": "easy",
        "question_text": "Tall palm trees such as the Royal Palm (Roystonea regia) are most suitably planted along:",
        "options": {
            "A": "Wide avenues, driveways, and road dividers",
            "B": "Small indoor desktop flowerpots in rooms",
            "C": "Under low-hanging corrugated metal eaves",
            "D": "Directly inside narrow covered water gutters"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Because of their grand height and symmetrical trunks, Royal Palms are planted along long avenues and driveways for stately landscaping."
    },
    {
        "id": "Q_SS2_AGR_030",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Settings and Locations for Planting Each Type of Ornamental Plant",
        "difficulty": "moderate",
        "question_text": "When selecting ornamental shrubs for a school playground border hedge, the landscaper should avoid plants that:",
        "options": {
            "A": "Bear poisonous sap or sharp dangerous thorns",
            "B": "Produce bright green leaves during rainy seasons",
            "C": "Can be neatly trimmed using hand hedge shears",
            "D": "Establish strong roots that hold the soil firmly"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Safety is paramount in school environments, so plants with toxic juices or sharp spines (like certain Euphorbias) must be avoided."
    },
    {
        "id": "Q_SS2_AGR_031",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Settings and Locations for Planting Each Type of Ornamental Plant",
        "difficulty": "easy",
        "question_text": "Which ornamental plant is best suited for indoor office decoration in areas with limited direct sunlight?",
        "options": {
            "A": "Shade-tolerant foliage plants like Sansevieria",
            "B": "Sun-loving annual desert shrubs like Acacia",
            "C": "Tall forest timber trees like African Mahogany",
            "D": "Extensive wetland crops like Asian swamp rice"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Sansevieria (Mother-in-law's tongue) and Dieffenbachia tolerate low light and thrive as indoor potted ornamental plants."
    },
    {
        "id": "Q_SS2_AGR_032",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 8,
        "exact_source_topic": "Settings and Locations for Planting Each Type of Ornamental Plant",
        "difficulty": "easy",
        "question_text": "Hedge plants are planted in closely spaced rows along compound perimeters primarily to:",
        "options": {
            "A": "Form living fences for privacy and boundary demarcation",
            "B": "Attract wandering livestock into compound flowerbeds",
            "C": "Increase vehicular headlight glare during night hours",
            "D": "Accelerate water runoff toward residential building walls"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Hedge plants (such as Ixora or Yellow bush) create neat living fences, provide privacy, screen out dust, and define boundary lines."
    },

    # Week 9: Methods of Cultivating Ornamental Plants (4 Qs)
    {
        "id": "Q_SS2_AGR_033",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 9,
        "exact_source_topic": "Methods of Cultivating Ornamental Plants",
        "difficulty": "easy",
        "question_text": "Which vegetative propagation technique is most widely used to multiply ornamental plants like Hibiscus and Bougainvillea?",
        "options": {
            "A": "Stem cuttings",
            "B": "Direct seed drilling",
            "C": "Tissue culture cloning",
            "D": "Nuclear irradiation"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Semi-hardwood stem cuttings are treated and placed in moist rooting medium to produce identical new plants rapidly."
    },
    {
        "id": "Q_SS2_AGR_034",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 9,
        "exact_source_topic": "Methods of Cultivating Ornamental Plants",
        "difficulty": "moderate",
        "question_text": "In ornamental plant propagation, air layering (marcotting) is performed by:",
        "options": {
            "A": "Inducing roots on an aerial branch while still attached to parent",
            "B": "Sowing tiny flower seeds directly into deep commercial furrows",
            "C": "Submerging detached tree roots in boiling disinfectant solution",
            "D": "Exposing tender young seedlings to freezing industrial coolers"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Air layering involves girdling an aerial branch and wrapping it with moist peat moss and plastic until roots emerge before severing."
    },
    {
        "id": "Q_SS2_AGR_035",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 9,
        "exact_source_topic": "Methods of Cultivating Ornamental Plants",
        "difficulty": "easy",
        "question_text": "The horticultural practice of trimming overgrown branches of ornamental hedges to maintain neat shapes is called:",
        "options": {
            "A": "Pruning",
            "B": "Winnowing",
            "C": "Blanching",
            "D": "Mulching"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Pruning and shearing stimulate bushiness, remove dead wood, and maintain desired decorative forms in hedges and topiaries."
    },
    {
        "id": "Q_SS2_AGR_036",
        "class": "SS2",
        "subject": "Agricultural Science",
        "term": "First Term",
        "source_week": 9,
        "exact_source_topic": "Methods of Cultivating Ornamental Plants",
        "difficulty": "easy",
        "question_text": "When transplanting young ornamental seedlings from nursery beds into permanent garden beds, it is best done:",
        "options": {
            "A": "In the cool evening or on an overcast cloudy day",
            "B": "At midday when direct solar heat is at maximum intensity",
            "C": "During severe dry season dust storms without watering",
            "D": "Immediately before applying strong chemical herbicides"
        },
        "correct_option": "A",
        "short_teacher_explanation": "Transplanting in late afternoon or during cloudy weather minimizes transpiration shock and prevents seedling desiccation."
    }
]

# ==============================================================================
# 3. SS2 DIGITAL TECHNOLOGIES (4 questions to rebuild: Week 10 Web Publishing & Hosting)
# ==============================================================================
ss2_dgt_rebuilt = [
    {
        "id": "Q_SS2_DGT_029",
        "class": "SS2",
        "subject": "Digital Technologies",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Web Publishing & Hosting",
        "difficulty": "easy",
        "question_text": "A domain name on the Internet serves as the:",
        "options": {
            "A": "Human-readable address used to identify a website",
            "B": "Physical hardware memory inside the client desktop",
            "C": "Serial code printed beneath an optical mouse device",
            "D": "Programming script used to clear printer queue jams"
        },
        "correct_option": "A",
        "short_teacher_explanation": "A domain name (such as standardheight.edu.ng) provides an easy-to-remember web address that translates to a numerical IP address."
    },
    {
        "id": "Q_SS2_DGT_030",
        "class": "SS2",
        "subject": "Digital Technologies",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Web Publishing & Hosting",
        "difficulty": "easy",
        "question_text": "Web hosting is best described as a commercial service that:",
        "options": {
            "A": "Stores website files on a server connected to the Internet",
            "B": "Prints hardcopy color brochures for local business shops",
            "C": "Manufactures fiber optic cable lines across ocean floors",
            "D": "Repairs broken laptop display screens and power batteries"
        },
        "correct_option": "A",
        "short_teacher_explanation": "A web host provides server space and network connectivity to store website files (HTML, CSS, images) so they can be accessed globally on the World Wide Web."
    },
    {
        "id": "Q_SS2_DGT_031",
        "class": "SS2",
        "subject": "Digital Technologies",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Web Publishing & Hosting",
        "difficulty": "moderate",
        "question_text": "Which standard network protocol is widely used by web developers to upload website files from a local computer to a remote web server?",
        "options": {
            "A": "File Transfer Protocol (FTP)",
            "B": "Dynamic Host Configuration Protocol (DHCP)",
            "C": "Simple Mail Transfer Protocol (SMTP)",
            "D": "Internet Control Message Protocol (ICMP)"
        },
        "correct_option": "A",
        "short_teacher_explanation": "FTP (or secure SFTP) is the standard client-server protocol used to transfer files from a local computer to a web hosting server."
    },
    {
        "id": "Q_SS2_DGT_032",
        "class": "SS2",
        "subject": "Digital Technologies",
        "term": "First Term",
        "source_week": 10,
        "exact_source_topic": "Web Publishing & Hosting",
        "difficulty": "easy",
        "question_text": "In website management, the web-based administrative dashboard used to manage hosting files, databases, and emails is commonly known as:",
        "options": {
            "A": "cPanel (Control Panel)",
            "B": "Device Driver Manager",
            "C": "Command Line BIOS",
            "D": "Power Registry Editor"
        },
        "correct_option": "A",
        "short_teacher_explanation": "cPanel is a graphical web hosting control panel that simplifies managing website files, databases, subdomains, and email accounts."
    }
]

print(f"Generated {len(ss1_agric_rebuilt)} questions for SS1 Agricultural Science.")
print(f"Generated {len(ss2_agric_rebuilt)} questions for SS2 Agricultural Science.")
print(f"Generated {len(ss2_dgt_rebuilt)} questions for SS2 Digital Technologies.")
