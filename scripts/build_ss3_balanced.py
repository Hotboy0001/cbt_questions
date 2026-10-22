"""
High quality, curriculum-accurate distractor enhancements for 173 SS3 questions.
Loads exact candidate questions from scripts/ss3_selected_cands.json.
Updates target_dist_key with academically rigorous, parallel distractors longer than correct_text.
"""
import json

expansions = {
    # Biology (4)
    'Q_SS3_BIO_001': 'Excreting noxious pungent chemical secretions to repel territorial predators',
    'Q_SS3_BIO_004': 'Facilitate inter-species hybridization and communal gene sharing across wild habitats',
    'Q_SS3_BIO_007': 'Allele pairs remain permanently fused together so that each gamete carries two alleles',
    'Q_SS3_BIO_013': 'Gradational human skin pigmentation',

    # Chemistry (10)
    'Q_SS3_CHM_003': 'Ethanol (monohydric ethyl alcohol)',
    'Q_SS3_CHM_006': 'NEMA (National Emergency Agency)',
    'Q_SS3_CHM_007': 'Broad-spectrum antimicrobial antibiotics',
    'Q_SS3_CHM_008': 'Trophic biological biomagnification',
    'Q_SS3_CHM_010': 'Release toxic chlorine gas and caustic precipitates into the washing water',
    'Q_SS3_CHM_011': 'Neutralise volatile solvents and plasticise synthetic yarn during spinning',
    'Q_SS3_CHM_012': 'Anhydrous sodium carbonate (Na2CO3)',
    'Q_SS3_CHM_014': 'Condensed atmospheric water vapour',
    'Q_SS3_CHM_015': 'Diatomic oxygen (O2) and pure carbon monoxide gas (CO)',
    'Q_SS3_CHM_019': 'Gaseous sulfur dioxide (SO2) and solid calcium chloride',

    # Physics (15)
    'Q_SS3_PHY_001': 'Thermal energy can be spontaneously created out of nothing whenever ambient temperatures exceed absolute zero',
    'Q_SS3_PHY_002': 'Radiant solar light energy to electrostatic potential energy',
    'Q_SS3_PHY_003': 'Thermal volumetric expansion of liquid mercury inside capillary tubes',
    'Q_SS3_PHY_004': '12,000 J (equivalent to 12 kJ)',
    'Q_SS3_PHY_005': 'To accelerate the propagation velocity of light waves along aluminum conductors',
    'Q_SS3_PHY_008': 'Prevent rapid electrochemical copper corrosion from atmospheric moisture',
    'Q_SS3_PHY_009': 'Total internal frictional resistance to external mechanical advantage',
    'Q_SS3_PHY_010': 'Surrounding atmospheric air pressure completely prevents full mechanical advantage',
    'Q_SS3_PHY_013': 'Increase thermal conductivity and electrical capacitance across insulating gaskets',
    'Q_SS3_PHY_016': 'To eliminate the physical necessity for an effort piston and cylinder within the hydraulic system',
    'Q_SS3_PHY_018': 'Chemical binding energy -> Nuclear fission energy -> Thermal heat energy -> Electrical energy',
    'Q_SS3_PHY_019': 'Geothermal water temperature at the reservoir bed is high enough to melt thin solid concrete',
    'Q_SS3_PHY_020': 'Permanent and irreversible reduction in the local gravitational field strength of the surrounding terrain',
    'Q_SS3_PHY_021': "Boyle's thermodynamic law of ideal isothermal gas compression",
    'Q_SS3_PHY_022': "Exactly 12 hours, completing two full equatorial orbits each solar day",

    # Agricultural Science (11)
    'Q_SS3_AGR_002': 'Ensure that cultivated plants never develop floral reproductive organs or viable seeds',
    'Q_SS3_AGR_004': 'To ensure that all imported agricultural seeds permanently lose their germination viability',
    'Q_SS3_AGR_006': 'In-vitro embryonic cleavage',
    'Q_SS3_AGR_007': 'Completely eliminate the necessity for routine veterinary vaccination and balanced feeding',
    'Q_SS3_AGR_008': 'Immediate biological death and lysis of all semen spermatozoa upon contact with sterile glass tubes',
    'Q_SS3_AGR_011': 'Continuous discharge of bright clear lymphatic fluids from the hoofs and horns',
    'Q_SS3_AGR_012': 'It stimulates pasture grasses to naturally synthesize synthetic anthelmintic medicinal chemicals',
    'Q_SS3_AGR_014': 'Wild Pacific salmon (Oncorhynchus nerka)',
    'Q_SS3_AGR_015': 'Completely prevent solar sunlight and radiant warmth from penetrating into the water column',
    'Q_SS3_AGR_016': 'Elevated dissolved oxygen concentration causes fish skeletal bones to dissolve completely',
    'Q_SS3_AGR_018': 'Construct hexagonal wax combs and actively guard the hive entrance',

    # English Language (8)
    'Q_SS3_ENG_001': 'Ecclesiastical excommunication rite',
    'Q_SS3_ENG_008': 'Rising tune exclusively on the final item and a sustained falling tune on all preceding items',
    'Q_SS3_ENG_011': "Adjectival object complement qualifying 'the students'",
    'Q_SS3_ENG_012': 'Adverbial clause expressing hypothetical condition',
    'Q_SS3_ENG_013': 'Persuade and manipulate an audience through aggressive emotive arguments',
    'Q_SS3_ENG_016': 'Notwithstanding (or Despite this)',
    'Q_SS3_ENG_019': 'Mechanical surface transcription',
    'Q_SS3_ENG_020': 'The formal administrative roll-call attendance sheet signed by candidates before an examination',

    # Literature in English (14)
    'Q_SS3_LIT_001': 'Renaissance Venice and the island of Cyprus',
    'Q_SS3_LIT_003': "Raphael Holinshed's Chronicles of England, Scotland, and Ireland regarding British monarchies",
    'Q_SS3_LIT_004': 'Boundless sensual pleasure, exotic oriental luxury, and emotional abandonment',
    'Q_SS3_LIT_005': 'Charmian (the attendant)',
    'Q_SS3_LIT_006': "Agrippa (Caesar's lieutenant)",
    'Q_SS3_LIT_007': 'Cowardly in strategic military command and helplessly dependent on Antony',
    'Q_SS3_LIT_008': 'Undercover Roman spies reporting intelligence secretly to Octavius Caesar',
    'Q_SS3_LIT_010': 'The catastrophic structural collapse and burning of the central Roman Senate building',
    'Q_SS3_LIT_011': 'Cleopatra will renounce her crown and marry Octavius Caesar in Alexandria peacefully',
    'Q_SS3_LIT_012': 'That Antony ordered the immediate summary execution of triumvir Lepidus without consulting him',
    'Q_SS3_LIT_013': 'Charmian, the trusted personal handmaiden of Cleopatra',
    'Q_SS3_LIT_014': "'A battered, ruined hull tossed violently by the relentless raging storms of the open sea...'",
    'Q_SS3_LIT_015': 'She immediately and peacefully renounces the Egyptian throne, departing into voluntary desert exile',
    'Q_SS3_LIT_016': 'Surrender all naval warships unconditionally to Octavius Caesar and disband his entire Mediterranean fleet',

    # Christian Religious Studies (12)
    'Q_SS3_CRS_001': 'Blind obedience to secular rulers completely replaces the spiritual requirement for personal prayer',
    'Q_SS3_CRS_002': "'Refuse all civil taxation because all physical coins and gold belong exclusively to the temple treasury'",
    'Q_SS3_CRS_003': 'Inciting violent armed protests and rioting against constituted political authorities',
    'Q_SS3_CRS_005': 'Outer protective keratinized epidermal layer of skin',
    'Q_SS3_CRS_007': 'Sitting quietly next to an infected person during an indoor church worship service',
    'Q_SS3_CRS_008': 'Outdated social conventions with zero practical relevance to modern personal hygiene or disease prevention',
    'Q_SS3_CRS_009': 'Excommunicating, ostracizing, and forcibly banishing them from all religious community gatherings',
    'Q_SS3_CRS_010': 'The Parable of the Forgiving Father and Prodigal Son',
    'Q_SS3_CRS_011': 'It scientifically accelerates laboratory discovery and clinical development of curative viral vaccines',
    'Q_SS3_CRS_012': 'He demanded substantial monetary offerings before agreeing to speak with them',
    'Q_SS3_CRS_013': 'Bitterly protested that the master was a harsh and unreasonably demanding man',
    'Q_SS3_CRS_015': 'By secretly embezzling and selling stored Egyptian grain reserves to amass personal gold wealth',

    # Citizenship and Heritage Studies (12)
    'Q_SS3_CHS_003': 'Mandatory enlistment in the regular national armed forces during peacetime',
    'Q_SS3_CHS_004': 'The executive president and cabinet ministers exercise sovereign powers superior to constitutional provisions',
    'Q_SS3_CHS_006': 'Peace, Sovereign Justice and National Prosperity',
    'Q_SS3_CHS_008': 'Legally prohibiting the speaking of indigenous mother tongues and wearing traditional native attires',
    'Q_SS3_CHS_011': 'Abolishing domestic municipal courts in favor of private commercial corporate arbitrators',
    'Q_SS3_CHS_012': 'Diplomatic boycott of bilateral embassies',
    'Q_SS3_CHS_013': 'Ignorance of statutory law is no defense before a court of competent jurisdiction',
    'Q_SS3_CHS_014': 'National Inland Waterways Transport Authority (NIWA)',
    'Q_SS3_CHS_015': 'Only children of senior armed forces commanders and federal politicians receive state university scholarships',
    'Q_SS3_CHS_016': 'It grants judicial magistrates and judges absolute legal immunity from obeying standard federal penal codes',
    'Q_SS3_CHS_019': 'By formally introducing, debating, and passing binding federal statutory bills inside the National Assembly',
    'Q_SS3_CHS_021': 'Operating illicit unregistered black market enterprises to evade state taxes and municipal business licenses',

    # Government (15)
    'Q_SS3_GOV_001': 'Major General Muhammadu Buhari of Daura',
    'Q_SS3_GOV_004': 'Occasional laxity in enforcing compulsory monthly municipal environmental sanitation cleaning decrees',
    'Q_SS3_GOV_007': 'The widespread federal installation of modern photovoltaic solar streetlights across rural agrarian villages',
    'Q_SS3_GOV_008': 'It compulsorily expropriates all private ancestral lands and forces unconditional total civilian disarmament',
    'Q_SS3_GOV_010': 'Encourage school students to enlist in aggressive paramilitary vigilante squads to fight neighborhood rivals',
    'Q_SS3_GOV_011': 'Oppressive military army occupation and secret police intimidation that enforces absolute civilian silence',
    'Q_SS3_GOV_012': 'Universal Human Rights Day (Dec 10)',
    'Q_SS3_GOV_013': 'National isolationism',
    'Q_SS3_GOV_015': 'Automatic statutory conversion of domestic paper currency into physical sovereign gold bullion reserves',
    'Q_SS3_GOV_016': 'Total international prohibition barring foreign ocean merchant container vessels from berthing at domestic seaports',
    'Q_SS3_GOV_017': 'The internal administrative service regulations governing the competitive recruitment of federal civil servants',
    'Q_SS3_GOV_018': 'Aggressive unilateral territorial invasion and military annexation of sovereign West African neighbors',
    'Q_SS3_GOV_019': 'The statistical tally of private passenger automobiles registered annually by state vehicular licensing boards',
    'Q_SS3_GOV_020': 'Imposes an absolute constitutional travel ban preventing all Nigerian citizens from visiting foreign sovereign territories',
    'Q_SS3_GOV_021': 'South American bilateral agrarian and commercial solidarity',

    # Geography (11)
    'Q_SS3_GEO_001': 'The geodetic seismographic recording and measurement of deep tectonic subduction earthquakes',
    'Q_SS3_GEO_002': 'Aeolian saltation of desert sand dunes and wind',
    'Q_SS3_GEO_006': 'Chemical limestone carbonation solution',
    'Q_SS3_GEO_008': 'Surface rainwater evaporates instantaneously into steam vapor upon contacting dry crystalline igneous bedrock',
    'Q_SS3_GEO_009': 'Sub-surface hydraulic artesian lifting',
    'Q_SS3_GEO_012': 'Constructing reinforced concrete retaining walls and terraced vegetative embankments at slope bases',
    'Q_SS3_GEO_013': 'Diatomic hydrogen gas (H2)',
    'Q_SS3_GEO_014': 'Progressive sedimentation and deposition of volcanic ash particles across abyssal ocean plains',
    'Q_SS3_GEO_015': 'Perennial year-round accumulation of thick alpine snow glaciers on the Jos Plateau',
    'Q_SS3_GEO_019': 'Establishment of a single subsidized monopoly commercial aviation consortium for all fifteen member states',
    'Q_SS3_GEO_020': 'Total global depletion and catastrophic worldwide shortage of agricultural cocoa and raw groundnuts',

    # Economics (12)
    'Q_SS3_ECO_001': 'India, Pakistan, Bangladesh, Sri Lanka, and Nepal',
    'Q_SS3_ECO_003': 'By accumulating unsustainable sovereign foreign debt to finance commercial consumer foodstuff imports permanently',
    'Q_SS3_ECO_004': 'Forcing private commercial retail banks to hoard physical gold bullion reserves inside foreign overseas vaults',
    'Q_SS3_ECO_005': 'Possessing an expansive territorial landmass and vast uncultivated agrarian acreage is a compulsory requirement for industrialization',
    'Q_SS3_ECO_006': 'Arbitrarily nationalizing all private enterprise and foreign direct investments without monetary compensation',
    'Q_SS3_ECO_007': 'Relying perpetually on foreign humanitarian donor grants to finance annual federal capital budgets',
    'Q_SS3_ECO_008': 'The central government forcibly nationalized and dismantled all family-owned manufacturing workshops across the country',
    'Q_SS3_ECO_009': 'Authorizing the central bank to print excess legal tender paper currency notes to expand the physical money supply',
    'Q_SS3_ECO_011': 'Public municipal healthcare hospitals generate direct commercial export royalty earnings for the national central bank',
    'Q_SS3_ECO_012': 'Physical capital spontaneously appreciates with wear and tear, whereas human capital skills never experience economic depreciation',
    'Q_SS3_ECO_013': 'Eket offshore territory (in Akwa Ibom State)',
    'Q_SS3_ECO_015': 'Retail dispensing and sale of petrol (PMS) at commercial urban filling stations',

    # Financial Accounting (13)
    'Q_SS3_ACC_002': 'Account Sales summary',
    'Q_SS3_ACC_003': 'Overriding performance commission',
    'Q_SS3_ACC_005': 'The consignee becomes personally liable to remit full invoice payment for all inventory immediately upon arrival',
    'Q_SS3_ACC_008': 'Anticipated retail selling price of unsold goods plus all recurring showroom advertising and rent expenses',
    'Q_SS3_ACC_009': 'Net trading loss on consignment debited directly to Consignee Personal Account',
    'Q_SS3_ACC_010': 'Balance Sheet as a short-term current liability',
    'Q_SS3_ACC_011': 'Permanent public limited liability corporation registered indefinitely with the Corporate Affairs Commission',
    'Q_SS3_ACC_012': 'Must register a permanent corporate business trading name with the Corporate Affairs Commission under CAMA',
    'Q_SS3_ACC_013': 'Partnership Profit Appropriation Account',
    'Q_SS3_ACC_014': 'Debit Bello Personal Account and Credit Merchandise Inventory Control Account',
    'Q_SS3_ACC_017': 'Architectural Bill of Quantities schedule document',
    'Q_SS3_ACC_020': 'To ensure that site construction laborers and subcontractors receive lower statutory monthly wages and overtime pay',
    'Q_SS3_ACC_021': 'Calculate and remit personal income taxes for all individual sales clerks and departmental cashiers',

    # Commerce (14)
    'Q_SS3_COM_003': 'By statutorily prohibiting private commercial corporate enterprises from issuing or selling shares to the public',
    'Q_SS3_COM_004': 'Corporate Affairs Commission of Nigeria (CAC)',
    'Q_SS3_COM_007': 'Borrows shares from institutional brokers to sell immediately, hoping to buy them back cheaply following a severe market crash',
    'Q_SS3_COM_009': 'Foreign multinational commercial banks to establish tax-exempt offshore branches in Europe',
    'Q_SS3_COM_010': 'They are legally permitted to refuse declaring and paying equity dividends to shareholders permanently',
    'Q_SS3_COM_012': 'Automatic statutory legal immunity protecting the board of directors from all corporate debt recovery lawsuits',
    'Q_SS3_COM_013': 'Its voting equity is compulsorily nationalized and taken over by the Federal Ministry of Commerce',
    'Q_SS3_COM_014': 'Local municipal market council revenue collectors operating across neighborhood street stalls',
    'Q_SS3_COM_015': 'Total and complete absence of domestic retail or institutional commercial investors willing to buy company shares',
    'Q_SS3_COM_016': 'Mandatory corporate transactions conducted exclusively in convertible foreign international currencies',
    'Q_SS3_COM_017': 'ASEAN (Association of Southeast Asian Nations treaty)',
    'Q_SS3_COM_019': 'Impose a total statutory ban on commercial passenger and cargo road haulage between Nigeria and Benin Republic',
    'Q_SS3_COM_020': 'The complete refusal of private business merchants and citizens across all member countries to engage in regional trade',
    'Q_SS3_COM_021': 'An informal internal administrative decree issued unilaterally by the executive officers of a regional trade union',

    # Marketing (14)
    'Q_SS3_MKT_001': 'Exclusively selling perishable farm produce and homegrown crafts at informal rural village weekly market squares',
    'Q_SS3_MKT_002': 'Intentionally prevent domestic local buyers from accessing manufactured finished goods',
    'Q_SS3_MKT_004': 'Internal floor layouts and aisle shelf merchandising arrangements within domestic neighborhood grocery shops',
    'Q_SS3_MKT_005': 'It completely eliminates the statutory obligation for commercial deposit banks to maintain vault cash reserves',
    'Q_SS3_MKT_006': 'Arbitrarily dismissing experienced factory workers while doubling executive administrative overhead expenses',
    'Q_SS3_MKT_007': 'By secretly reformulating the product with substandard chemical ingredients that make it hazardous to consumers',
    'Q_SS3_MKT_008': 'Mandatorily requires trade documentation via irrevocable international consular letters of credit',
    'Q_SS3_MKT_010': 'Retail Credit Card Sales Voucher',
    'Q_SS3_MKT_011': 'NUPRC (Nigerian Upstream Petroleum Commission)',
    'Q_SS3_MKT_012': "The buyer assumes full responsibility for all marine transit risks and freight shipping costs right from the seller's factory gate",
    'Q_SS3_MKT_015': 'Allowing the enterprise to systematically evade international intellectual property and copyright protection statutes',
    'Q_SS3_MKT_016': 'Personnel, Equipment, Salinity, Transportation, Location, and Electricity supply',
    'Q_SS3_MKT_017': 'The compulsory statutory use of historical cowrie shells as universal acceptable legal tender',
    'Q_SS3_MKT_019': 'The oceanic deployment and commercial commissioning of trans-continental submarine fiber-optic cables',

    # Digital Technologies (8)
    'Q_SS3_DGT_005': 'Syntactic source code indentation',
    'Q_SS3_DGT_007': 'Passing by value permanently alters external system RAM registers, while passing by reference invariably causes an immediate fatal runtime operating system memory crash',
    'Q_SS3_DGT_010': 'Program compilation',
    'Q_SS3_DGT_012': 'Volatile hardware dynamic RAM memory chips to retain stored digital bits and bytes permanently without continuous electrical power supply',
    'Q_SS3_DGT_013': 'Source code writing and program compilation',
    'Q_SS3_DGT_015': 'Theoretically guarantees that zero logical errors, memory leaks, or software defects will ever exist in the code',
    'Q_SS3_DGT_018': 'SMTP (Simple Mail Transfer Protocol for email)',
    'Q_SS3_DGT_019': 'Eliminates the technological necessity for physical fiber-optic and Ethernet twisted-pair cabling across all global networks'
}


def apply_ss3():
    with open('scripts/ss3_selected_cands.json', 'r', encoding='utf-8') as f:
        cands = json.load(f)

    with open('data/question_bank_ss3.json', 'r', encoding='utf-8') as f:
        bank = json.load(f)

    total_cands = sum(len(qlist) for qlist in cands.values())
    print(f"Total candidate questions in ss3_selected_cands.json: {total_cands}")
    assert total_cands == 173, f"Expected 173 candidates, got {total_cands}"
    assert len(expansions) == 173, f"Expected 173 expansions, got {len(expansions)}"

    applied = 0
    for subj, qlist in cands.items():
        for cand in qlist:
            qid = cand['id']
            assert qid in expansions, f"Missing expansion for {qid}!"
            new_text = expansions[qid]
            target_key = cand['target_dist_key']

            # Check that new_text doesn't use all/none of the above
            lower_new = new_text.lower()
            assert 'all of the above' not in lower_new and 'none of the above' not in lower_new, (
                f"Forbidden phrase in {qid}: {new_text}"
            )

            # Find in bank
            found = False
            for q in bank[subj]:
                if q['id'] == qid:
                    assert target_key != q['correct_option'], (
                        f"Error: target_key {target_key} is correct option in {qid}!"
                    )
                    corr_text = q['options'][q['correct_option']]
                    assert len(new_text) >= len(corr_text), (
                        f"{qid}: new_text ({len(new_text)}c) not >= corr ({len(corr_text)}c)"
                    )
                    
                    # Update target distractor
                    q['options'][target_key] = new_text

                    # Verify all 4 options are distinct
                    opts_vals = list(q['options'].values())
                    assert len(set(opts_vals)) == len(opts_vals), (
                        f"Duplicate options in {qid}: {opts_vals}"
                    )

                    applied += 1
                    found = True
                    break
            assert found, f"QID {qid} not found in bank subject {subj}!"

    print(f"Successfully validated and applied all {applied} updates.")

    with open('data/question_bank_ss3.json', 'w', encoding='utf-8') as f:
        json.dump(bank, f, indent=2, ensure_ascii=False)

    print("Successfully wrote updated question bank to data/question_bank_ss3.json!")


if __name__ == '__main__':
    apply_ss3()
