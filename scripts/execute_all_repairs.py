import json
import os

def load_banks():
    with open("data/question_bank_ss1.json", "r", encoding="utf-8") as f:
        ss1 = json.load(f)
    with open("data/question_bank_ss2.json", "r", encoding="utf-8") as f:
        ss2 = json.load(f)
    with open("data/question_bank_ss3.json", "r", encoding="utf-8") as f:
        ss3 = json.load(f)
    return ss1, ss2, ss3

def save_banks(ss1, ss2, ss3):
    with open("data/question_bank_ss1.json", "w", encoding="utf-8") as f:
        json.dump(ss1, f, indent=2)
    with open("data/question_bank_ss2.json", "w", encoding="utf-8") as f:
        json.dump(ss2, f, indent=2)
    with open("data/question_bank_ss3.json", "w", encoding="utf-8") as f:
        json.dump(ss3, f, indent=2)

    # Sync to JS files
    with open("js/question_bank_ss1.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTION_BANK_SS1 = " + json.dumps(ss1, indent=2) + ";\n")
    with open("js/question_bank_ss2.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTION_BANK_SS2 = " + json.dumps(ss2, indent=2) + ";\n")
    with open("js/question_bank_ss3.js", "w", encoding="utf-8") as f:
        f.write("window.QUESTION_BANK_SS3 = " + json.dumps(ss3, indent=2) + ";\n")
    print("Saved all 3 JSON and JS question banks.")

def apply_repairs():
    ss1, ss2, ss3 = load_banks()
    banks = {"SS1": ss1, "SS2": ss2, "SS3": ss3}

    rewritten_ids = []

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
                    rewritten_ids.append(qid)
                    return True
        print(f"Warning: question {qid} not found!")
        return False

    # =========================================================================
    # PART 1: REWRITE CROSS-CLASS NEAR-DUPLICATES (17 Questions)
    # =========================================================================

    # 1. SS2 Math: Standard Form (was 0.000458 identical to SS1)
    update_q(
        "Q_SS2_MTH_001",
        text="Evaluate 0.00036 ÷ 0.09, expressing the result in standard form (scientific notation):",
        options={
            "A": "4.0 × 10⁻¹",
            "B": "4.0 × 10⁻²",
            "C": "4.0 × 10⁻³",
            "D": "4.0 × 10⁻⁴"
        },
        correct="C",
        expl="0.00036 ÷ 0.09 = 0.004 = 4.0 × 10⁻³."
    )

    # 2. SS2 English: Plural of compound noun (was passer-by identical to SS1)
    update_q(
        "Q_SS2_ENG_021",
        text="What is the correct plural form of the compound noun 'mother-in-law'?",
        options={
            "A": "Mothers-in-law",
            "B": "Mother-in-laws",
            "C": "Mothers-in-laws",
            "D": "Mother-ins-law"
        },
        correct="A",
        expl="In compound nouns with a prepositional phrase, the principal noun takes the plural 's' (mothers-in-law)."
    )

    # 3. SS2 Math: Quadratic Roots (was forming from roots identical to SS1)
    update_q(
        "Q_SS2_MTH_023",
        text="If α and β are the roots of the quadratic equation 2x² - 6x + 1 = 0, what is the sum of the roots (α + β)?",
        options={
            "A": "-3",
            "B": "1/2",
            "C": "-1/2",
            "D": "3"
        },
        correct="D",
        expl="For a quadratic equation ax² + bx + c = 0, the sum of roots is -b/a. Here, -(-6)/2 = 6/2 = 3."
    )

    # 4. SS2 Math: Quadratic Factorization vs Completing Square
    update_q(
        "Q_SS2_MTH_016",
        text="Find the roots of the quadratic equation x² - 4x - 5 = 0 by completing the square:",
        options={
            "A": "x = -5 or x = 1",
            "B": "x = 5 or x = -1",
            "C": "x = 4 or x = -5",
            "D": "x = 2 or x = -2"
        },
        correct="B",
        expl="(x - 2)² - 4 = 5 gives (x - 2)² = 9, so x - 2 = ±3, yielding x = 5 or x = -1."
    )

    # 5. SS2 Math: Quadratic Discriminant (nature of roots)
    update_q(
        "Q_SS2_MTH_019",
        text="What is the discriminant (Δ = b² - 4ac) of the quadratic equation 3x² - 5x + 2 = 0?",
        options={
            "A": "1",
            "B": "-1",
            "C": "25",
            "D": "49"
        },
        correct="A",
        expl="Δ = b² - 4ac = (-5)² - 4(3)(2) = 25 - 24 = 1."
    )

    # 6. SS3 Geography: GIS definition repeated
    update_q(
        "Q_SS3_GEO_033",
        text="How is Geographic Information System (GIS) technology applied in Nigerian disaster management?",
        options={
            "A": "Drilling deep groundwater boreholes without geological surveys",
            "B": "Mapping flood-risk zones and coordinating emergency evacuation routes",
            "C": "Determining statutory international foreign currency exchange rates",
            "D": "Regulating domestic passenger airline ticket pricing tariffs"
        },
        correct="B",
        expl="GIS models elevation, drainage basins, and settlements to map flood risk and design evacuation corridors."
    )

    # 7. SS3 Geography: Vector data repeated
    update_q(
        "Q_SS3_GEO_035",
        text="In satellite remote sensing, what is the primary advantage of infrared sensor bands over standard visible photography?",
        options={
            "A": "Detecting subtle variations in crop health and soil moisture",
            "B": "Eliminating the requirement for geographic coordinate grids",
            "C": "Preventing atmospheric cloud interference completely",
            "D": "Reducing satellite image digital file storage to zero"
        },
        correct="A",
        expl="Infrared bands detect differences in cellular reflection of plants and moisture levels invisible to optical cameras."
    )

    # 8. SS3 Chemistry: Carbon monoxide repeated
    update_q(
        "Q_SS3_CHM_013",
        text="Which industrial gas pollutant reacts with atmospheric moisture to form acid rain that corrodes limestone buildings and metal roofing?",
        options={
            "A": "Sulphur dioxide (SO2)",
            "B": "Helium (He)",
            "C": "Methane (CH4)",
            "D": "Argon (Ar)"
        },
        correct="A",
        expl="Sulphur dioxide dissolves in atmospheric water vapour to form trioxosulphate(IV) and tetraoxosulphate(VI) acids (acid rain)."
    )

    # 9. SS2 Chemistry: Titration burette repeated
    update_q(
        "Q_SS2_CHM_014",
        text="Which laboratory volumetric glassware is specifically calibrated to prepare a standard solution of an exact known volume?",
        options={
            "A": "Volumetric flask",
            "B": "Conical flask",
            "C": "Measuring cylinder",
            "D": "Graduated beaker"
        },
        correct="A",
        expl="A volumetric flask has a single graduation mark etched on its neck calibrated to contain an exact volume of solution."
    )

    # 10. SS2 Digital Tech: Computer brain repeated
    update_q(
        "Q_SS2_DGT_001",
        text="Which internal component of the Central Processing Unit carries out arithmetic computations and logical decision comparisons?",
        options={
            "A": "Power Supply Unit (PSU)",
            "B": "System Clock Oscillator",
            "C": "Hard Disk Controller",
            "D": "Arithmetic Logic Unit (ALU)"
        },
        correct="D",
        expl="The Arithmetic Logic Unit (ALU) performs fundamental arithmetic operations and logical comparisons."
    )

    # 11. SS3 Literature: Simile definition repeated
    update_q(
        "Q_SS3_LIT_029",
        text="A figure of speech in which an inanimate object or animal is endowed with human traits or emotions is:",
        options={
            "A": "Synecdoche",
            "B": "Metaphor",
            "C": "Hyperbole",
            "D": "Personification"
        },
        correct="D",
        expl="Personification attributes human qualities, emotions, or actions to non-human entities."
    )

    # 12. SS3 Literature: Alliteration repeated
    update_q(
        "Q_SS3_LIT_031",
        text="The literary device where the sound of a word imitates or suggests the sound it describes (e.g., 'buzz', 'hiss', 'splash') is:",
        options={
            "A": "Enjambment",
            "B": "Assonance",
            "C": "Consonance",
            "D": "Onomatopoeia"
        },
        correct="D",
        expl="Onomatopoeia refers to words whose pronunciation echoes the natural sound of the object or action."
    )

    # 13. SS3 Chemistry: Eutrophication repeated
    update_q(
        "Q_SS3_CHM_016",
        text="The progressive destruction of the Earth's stratospheric ozone layer is primarily caused by emissions of:",
        options={
            "A": "Chlorofluorocarbons (CFCs)",
            "B": "Saponification salts",
            "C": "Inert noble gases",
            "D": "Atmospheric nitrogen gas"
        },
        correct="A",
        expl="CFCs release reactive chlorine atoms under UV radiation, catalytically breaking down protective stratospheric ozone molecules."
    )

    # 14. SS3 Economics: Oloibiri discovery repeated
    update_q(
        "Q_SS3_ECO_013",
        text="In which year was the Nigerian National Petroleum Corporation (NNPC) established to coordinate public petroleum exploration and refining operations?",
        options={
            "A": "1960",
            "B": "1956",
            "C": "1999",
            "D": "1977"
        },
        correct="D",
        expl="The NNPC was established on April 1, 1977, by Decree No. 33 through the merger of NNOC and the Ministry of Petroleum Resources."
    )

    # 15. SS3 Marketing: Joint venture repeated
    update_q(
        "Q_SS3_MKT_026",
        text="An international market entry method in which a parent company grants a foreign firm the legal right to use its business model and brand name in exchange for royalties is:",
        options={
            "A": "Direct exporting",
            "B": "Franchising",
            "C": "Statutory dumping",
            "D": "Foreign acquisition"
        },
        correct="B",
        expl="Franchising allows a business to expand internationally by licensing its operational format and trademark to local operators."
    )

    # 16. SS3 Geography: Limestone carbonation repeated
    update_q(
        "Q_SS3_GEO_007",
        text="The mechanical weathering process in hot arid desert environments where rapid day-to-night temperature changes cause outer rock layers to peel off is:",
        options={
            "A": "Oxidation",
            "B": "Hydrolysis",
            "C": "Exfoliation",
            "D": "Frost shattering"
        },
        correct="C",
        expl="Exfoliation occurs when outer rock layers repeatedly expand under solar heat and contract at night, causing outer shells to peel off."
    )

    # 17. SS3 Chemistry: Collision theory definition repeated
    update_q(
        "Q_SS3_CHM_029",
        text="According to collision theory, how does the addition of a positive catalyst increase the rate of a chemical reaction?",
        options={
            "A": "By providing an alternative reaction pathway with a lower activation energy",
            "B": "By increasing the total mass of the reacting mixture",
            "C": "By stopping molecular motion between reacting particles",
            "D": "By converting the reaction enthalpy into kinetic work"
        },
        correct="A",
        expl="A catalyst provides an alternative pathway with lower activation energy, increasing the fraction of collisions that result in reaction."
    )

    # =========================================================================
    # PART 2: CLEAN DISTRACTOR QUALITY (Specific examples & padded distractors)
    # =========================================================================

    # Example 1: military radio telemetry in computer definition (Q_SS1_DIG_001)
    update_q(
        "Q_SS1_DIG_001",
        options={
            "A": "Generates electrical power for household kitchen appliances",
            "B": "Accepts raw data, processes it, and produces meaningful output",
            "C": "Prints commercial banners without electrical power",
            "D": "Transmits shortwave radio entertainment programs"
        },
        correct="B"
    )

    # Example 2: computer chassis described as software (Q_SS1_DIG_017)
    update_q(
        "Q_SS1_DIG_017",
        options={
            "A": "The physical electronic circuitry and casing of the computer",
            "B": "A set of programs and instructions that direct computer operations",
            "C": "Electrical current powering the central processing unit",
            "D": "An optical glass filter placed over a computer monitor"
        },
        correct="B"
    )

    # Example 3: electric transmission poles and billboards in alley cropping (Q_SS2_AGR_018)
    update_q(
        "Q_SS2_AGR_018",
        options={
            "A": "Tall ornamental garden cactus shrubs",
            "B": "Fast-growing leguminous trees or shrubs",
            "C": "Dense wild forest creeper vines",
            "D": "Aquatic floating marsh weeds"
        },
        correct="B"
    )

    # Example 4: nuclear irradiation as ornamental plant propagation (Q_SS2_AGR_033)
    update_q(
        "Q_SS2_AGR_033",
        options={
            "A": "Root division and layering",
            "B": "Stem cuttings",
            "C": "Aerial marcotting",
            "D": "Bud grafting"
        },
        correct="B"
    )

    # Clean other specific padded / absurd distractors identified in audit:

    # Q_SS1_AGR_021 (Land Use Act trustee)
    update_q(
        "Q_SS1_AGR_021",
        options={
            "A": "Commercial banks managing mortgages",
            "B": "Community youth vigilante leaders",
            "C": "State Governor on behalf of the people",
            "D": "Federal Minister of Internal Affairs"
        },
        correct="C"
    )

    # Q_SS1_CHS_001 (Citizenship definition)
    update_q(
        "Q_SS1_CHS_001",
        options={
            "A": "Temporary residency granted to foreign tourists",
            "B": "Legal status conferring rights and duties in a state",
            "C": "Temporary business visa for trade across borders",
            "D": "Employment in the federal public civil service"
        },
        correct="B"
    )

    # Q_SS1_GEO_032 (LGA mapping technique)
    update_q(
        "Q_SS1_GEO_032",
        options={
            "A": "Cadastral land surveying",
            "B": "Geographic Information System (GIS)",
            "C": "Astronomical star charting",
            "D": "Meteorological barometric measurement"
        },
        correct="B"
    )

    # Q_SS1_ECO_002 (Scarcity)
    update_q(
        "Q_SS1_ECO_002",
        options={
            "A": "Human wants are limited while resources are infinite",
            "B": "Governments refuse to print enough paper currency",
            "C": "Human wants are unlimited while available resources are scarce",
            "D": "Producers refuse to manufacture enough consumer goods"
        },
        correct="C"
    )

    # Q_SS1_ECO_009 (Law of demand)
    update_q(
        "Q_SS1_ECO_009",
        options={
            "A": "Price changes exert zero effect on consumer demand",
            "B": "Higher prices always cause higher quantities demanded",
            "C": "Lower prices cause lower quantities demanded",
            "D": "Quantity demanded varies inversely with price"
        },
        correct="D"
    )

    # Q_SS1_ACC_006 (Accountant confidentiality)
    update_q(
        "Q_SS1_ACC_006",
        options={
            "A": "Post routine double-entry journal transactions",
            "B": "Disclose client financial data to unauthorized third parties",
            "C": "Prepare end-of-year trading balance sheets",
            "D": "Reconcile bank statements with the cash book"
        },
        correct="B"
    )

    # Q_SS1_COM_001 (Commerce definition)
    update_q(
        "Q_SS1_COM_001",
        options={
            "A": "Distribution and exchange of goods and services",
            "B": "Direct mining and extraction of mineral ores",
            "C": "Manufacturing of heavy steel components",
            "D": "Harvesting of timber logs in rain forests"
        },
        correct="A"
    )

    # Q_SS1_COM_003 (Aids to trade)
    update_q(
        "Q_SS1_COM_003",
        options={
            "A": "Banking and finance",
            "B": "Public exhibition shows",
            "C": "Advertising",
            "D": "Warehousing"
        },
        correct="C"
    )

    # Q_SS1_MKT_002 (Marketing vs selling)
    update_q(
        "Q_SS1_MKT_002",
        options={
            "A": "Selling satisfies customer needs while marketing pushes products",
            "B": "Selling is production-focused while marketing is transport-focused",
            "C": "Marketing focuses on consumer satisfaction while selling focuses on moving goods",
            "D": "Selling requires market research while marketing ignores customers"
        },
        correct="C"
    )

    # Q_SS1_DIG_021 (Operating system)
    update_q(
        "Q_SS1_DIG_021",
        options={
            "A": "An application used for typing formal letters",
            "B": "System software managing computer hardware and software resources",
            "C": "A utility program for cleaning monitor display screens",
            "D": "An antivirus scanner for checking infected removable flash drives"
        },
        correct="B"
    )

    # Q_SS2_BIO_009 (Transport system)
    update_q(
        "Q_SS2_BIO_009",
        options={
            "A": "Diffusion alone is too slow across large distances",
            "B": "Their internal cells require zero food nutrients",
            "C": "Their blood vessels lack cellular cytoplasm",
            "D": "Their body cells produce zero metabolic wastes"
        },
        correct="A"
    )

    # Q_SS2_CHM_017 (Solubility definition)
    update_q(
        "Q_SS2_CHM_017",
        options={
            "A": "Maximum solute mass that dissolves in a given solvent",
            "B": "Speed at which crystals dissolve in a hot solvent",
            "C": "Density of an insoluble precipitate in a test tube",
            "D": "Volume of pure solvent needed to dissolve any acid"
        },
        correct="A"
    )

    # Q_SS2_PHY_007 (TIR conditions)
    update_q(
        "Q_SS2_PHY_007",
        options={
            "A": "Light travels from denser to rarer medium and i > c",
            "B": "Light travels from rarer to denser medium and i > c",
            "C": "Light travels from denser to rarer medium and i = 0",
            "D": "Light travels parallel to the normal line"
        },
        correct="A"
    )

    # Q_SS2_PHY_018 (Sonar)
    update_q(
        "Q_SS2_PHY_018",
        options={
            "A": "Radar",
            "B": "Sonar",
            "C": "Barometer",
            "D": "Periscope"
        },
        correct="B"
    )

    # Q_SS2_LIT_010 (Refrain in poem)
    update_q(
        "Q_SS2_LIT_010",
        options={
            "A": "'Let them do whatever they wish'",
            "B": "'What business of mine is it?'",
            "C": "'Stand up and fight for justice'",
            "D": "'I will pack my things and run away'"
        },
        correct="B"
    )

    # Q_SS2_CRS_008 (Crossing Jordan)
    update_q(
        "Q_SS2_CRS_008",
        options={
            "A": "Waters of the Jordan parted when the priests' feet touched it",
            "B": "A severe drought dried up the river bed",
            "C": "Israelites crossed in hollowed wooden canoes",
            "D": "The construction of a wide timber pontoon bridge"
        },
        correct="A"
    )

    # Q_SS2_CRS_015 (Moses at Red Sea)
    update_q(
        "Q_SS2_CRS_015",
        options={
            "A": "'Unsheathe your swords and charge the Egyptian army'",
            "B": "'Fear not, stand firm, and see the salvation of the Lord'",
            "C": "'Surrender yourselves to Pharaoh as slaves'",
            "D": "'Flee into the wilderness to hide from Pharaoh'"
        },
        correct="B"
    )

    # Q_SS2_CRS_018 (Eli's sons sins)
    update_q(
        "Q_SS2_CRS_018",
        options={
            "A": "Taking sacrificial meat by force and committing sexual immorality",
            "B": "Refusing to slaughter rams on the altar",
            "C": "Refusing to wear holy garments during sacrifice",
            "D": "Charging worshippers entrance fees into the tabernacle"
        },
        correct="A"
    )

    # Q_SS2_CRS_019 (Judgment on Eli's house)
    update_q(
        "Q_SS2_CRS_019",
        options={
            "A": "Eli built an idol shrine inside the tabernacle",
            "B": "Eli failed to restrain his sons from sacrilege",
            "C": "Eli refused to offer morning prayers",
            "D": "Eli gave the Ark of the Covenant to the Philistines"
        },
        correct="B"
    )

    # Q_SS2_CRS_020 (Divine judgment on Eli's house)
    update_q(
        "Q_SS2_CRS_020",
        options={
            "A": "Ark was captured, sons died, Eli fell and died",
            "B": "Philistines converted and became peaceful worshippers",
            "C": "Hophni and Phinehas won a great military victory",
            "D": "Tabernacle was consumed by fire from heaven"
        },
        correct="A"
    )

    # Q_SS2_CRS_021 (Saul disobedience Amalekites)
    update_q(
        "Q_SS2_CRS_021",
        options={
            "A": "He spared King Agag and the best livestock",
            "B": "He surrendered Israel's gold to the Amalekite king",
            "C": "He refused to march his army into battle",
            "D": "He crowned himself high priest in Jerusalem"
        },
        correct="A"
    )

    # Q_SS2_CRS_022 (Samuel rebuke to Saul)
    update_q(
        "Q_SS2_CRS_022",
        options={
            "A": "'Giving generous offerings is more acceptable than prayer'",
            "B": "'To obey is better than sacrifice'",
            "C": "'A king can never commit any sin before God'",
            "D": "'God values wealth above obedience'"
        },
        correct="B"
    )

    # Q_SS2_CHS_001 (Constitutional supremacy)
    update_q(
        "Q_SS2_CHS_001",
        options={
            "A": "Military decrees override written constitutional clauses",
            "B": "The President has legal power to overturn court rulings",
            "C": "The Constitution is supreme over all other laws and authorities",
            "D": "Customary practices take precedence over legislative statutes"
        },
        correct="C"
    )

    # Q_SS2_CHS_007 (Chapter II education)
    update_q(
        "Q_SS2_CHS_007",
        options={
            "A": "Free, compulsory, and universal primary education",
            "B": "Commercial private schooling for urban elites",
            "C": "Free tertiary education in private overseas universities",
            "D": "The abolition of all public secondary schools"
        },
        correct="A"
    )

    # Q_SS2_CHS_008 (Non-justiciability)
    update_q(
        "Q_SS2_CHS_008",
        options={
            "A": "They expire automatically at the end of each political term",
            "B": "They were drafted by foreign military colonial officers",
            "C": "They apply only to foreign visitors",
            "D": "Citizens cannot sue government in court for their implementation"
        },
        correct="D"
    )

    # Q_SS2_CHS_011 (Judicial check)
    update_q(
        "Q_SS2_CHS_011",
        options={
            "A": "Declaring unconstitutional legislative acts or executive orders null and void",
            "B": "Voting to dismiss cabinet ministers from office",
            "C": "Drafting annual federal national budget bills",
            "D": "Appointing military service commanders"
        },
        correct="A"
    )

    # Q_SS2_GEO_010 (Paper map vs GIS)
    update_q(
        "Q_SS2_GEO_010",
        options={
            "A": "GIS cannot display physical roads or water bodies",
            "B": "GIS links spatial maps to databases for interactive querying",
            "C": "Paper maps update digital vectors automatically in real time",
            "D": "GIS does not require any geographic coordinate system"
        },
        correct="B"
    )

    # Q_SS3_DGT_007 (Pass by value vs reference)
    update_q(
        "Q_SS3_DGT_007",
        options={
            "A": "Pass by value copies data while reference shares memory address",
            "B": "Both methods delete the original variable permanently",
            "C": "Pass by value alters system RAM while reference crashes the OS",
            "D": "Neither method allows a function to receive parameters"
        },
        correct="A"
    )

    # Q_SS3_DGT_012 (Volatile RAM)
    update_q(
        "Q_SS3_DGT_012",
        options={
            "A": "Flash memory thumb drives",
            "B": "Solid State Drives (SSD)",
            "C": "Read-Only Memory (ROM)",
            "D": "Random Access Memory (RAM)"
        },
        correct="D"
    )

    # Q_SS3_DGT_015 (Compiler vs Interpreter)
    update_q(
        "Q_SS3_DGT_015",
        options={
            "A": "Guarantees zero logical bugs or execution errors",
            "B": "Executes faster because translation occurs beforehand",
            "C": "Requires no computer memory to run",
            "D": "Allows immediate line-by-line debugging at runtime"
        },
        correct="B"
    )

    print(f"Total question IDs rewritten/cleaned: {len(set(rewritten_ids))}")
    save_banks(ss1, ss2, ss3)
    return set(rewritten_ids)

if __name__ == "__main__":
    apply_repairs()
