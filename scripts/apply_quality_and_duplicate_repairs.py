import json

# Load question banks
ss1 = json.load(open('data/question_bank_ss1.json', encoding='utf-8'))
ss2 = json.load(open('data/question_bank_ss2.json', encoding='utf-8'))
ss3 = json.load(open('data/question_bank_ss3.json', encoding='utf-8'))

banks = {'SS1': ss1, 'SS2': ss2, 'SS3': ss3}

def update_q(qid, stem=None, options=None, correct_option=None, explanation=None):
    cl = qid.split('_')[1]
    bank = banks[cl]
    for subj, qlist in bank.items():
        for q in qlist:
            if q['id'] == qid:
                if stem is not None:
                    q['question_text'] = stem
                if options is not None:
                    q['options'] = options
                if correct_option is not None:
                    q['correct_option'] = correct_option
                if explanation is not None:
                    q['short_teacher_explanation'] = explanation
                print(f"Updated {qid} in {cl} {subj}")
                return True
    print(f"ERROR: {qid} not found!")
    return False

# ==============================================================================
# 1. TASK 4: REWRITE GENUINE NEAR-DUPLICATES (SAME TEMPLATE WITH CHANGED NUMBERS)
# ==============================================================================

# Pair 1: Q_SS2_MTH_006 (SS2) vs Q_SS1_MTH_015 / Q_SS1_MTH_016
# Rewrite Q_SS2_MTH_006 to test evaluating log of a composite number using known values
update_q(
    'Q_SS2_MTH_006',
    stem='If log₁₀ 2 = 0.3010 and log₁₀ 3 = 0.4771, evaluate log₁₀ 18 without using mathematical tables:',
    options={
        'A': '1.0792',
        'B': '1.2552',
        'C': '1.5563',
        'D': '0.7781'
    },
    correct_option='B',
    explanation='log 18 = log(2 * 3^2) = log 2 + 2(log 3) = 0.3010 + 2(0.4771) = 0.3010 + 0.9542 = 1.2552.'
)

# Pair 2: Q_SS2_MTH_032 (SS2) vs Q_SS1_MTH_028 (SS1)
# Rewrite Q_SS2_MTH_032 to determine turning point coordinates of a parabola
update_q(
    'Q_SS2_MTH_032',
    stem='Determine the coordinates of the turning point (vertex) of the parabola y = x² - 4x + 1:',
    options={
        'A': '(-2, 13)',
        'B': '(2, 5)',
        'C': '(-2, -3)',
        'D': '(2, -3)'
    },
    correct_option='D',
    explanation='x = -b/(2a) = 4/2 = 2. y = 2^2 - 4(2) + 1 = 4 - 8 + 1 = -3. Vertex is (2, -3).'
)

# Pair 3: Q_SS3_MTH_005 (SS3) vs Q_SS1_MTH_033 (SS1)
# Rewrite Q_SS3_MTH_005 to test the contrapositive of a conditional statement
update_q(
    'Q_SS3_MTH_005',
    stem='Given the conditional statement "If p, then q" (p → q), which of the following represents its contrapositive statement?',
    options={
        'A': 'q → p (Converse)',
        'B': '~q → ~p (Contrapositive)',
        'C': '~p → ~q (Inverse)',
        'D': 'p → ~q'
    },
    correct_option='B',
    explanation='The contrapositive of p -> q is ~q -> ~p (negating and reversing antecedent and consequent).'
)

# Pair 4: Q_SS3_PHY_023 (SS3) vs Q_SS2_PHY_031 (SS2)
# Rewrite Q_SS3_PHY_023 to test geostationary satellite period under Rockets and Satellites
update_q(
    'Q_SS3_PHY_023',
    stem="A geostationary communications satellite placed in circular orbit above the Earth's equator has an orbital period of:",
    options={
        'A': '12 hours',
        'B': '48 hours',
        'C': '28 days',
        'D': '24 hours (1 day)'
    },
    correct_option='D',
    explanation="A geostationary satellite matches Earth's axial rotation period, which is exactly 24 hours (1 solar day)."
)

# ==============================================================================
# 2. TASK 2: REWRITE MINIMUM REQUIRED DISTRACTOR-QUALITY TARGETS
# ==============================================================================

# Target 1: Q_SS1_GEO_008
update_q(
    'Q_SS1_GEO_008',
    stem='Which of the following observations serves as direct proof that the Earth is spherical?',
    options={
        'A': 'The occurrence of equal day and night lengths throughout the year',
        'B': 'The appearance of the Sun rising in the north and setting in the south',
        'C': 'The straight horizontal waterline observed across small reservoirs',
        'D': 'The circular shadow cast by the Earth on the Moon during a lunar eclipse'
    },
    correct_option='D'
)

# Target 2: Q_SS2_CRS_016
update_q(
    'Q_SS2_CRS_016',
    stem='How did God provide drinking water for the thirsty Israelites at Rephidim?',
    options={
        'A': 'A sudden rainstorm filled their water vessels',
        'B': 'God instructed Moses to strike the rock in Horeb with his rod',
        'C': 'Moses cast a piece of wood into the bitter springs of the camp',
        'D': 'Aaron dug trenches in the sand to tap an underground spring'
    },
    correct_option='B'
)

# Target 3: Q_SS2_DGT_006
update_q(
    'Q_SS2_DGT_006',
    stem='In advanced word processing, a macro is used to:',
    options={
        'A': 'Check documents for spelling mistakes and grammatical errors',
        'B': 'Convert bitmap graphics into scalable vector drawings',
        'C': 'Record a sequence of repetitive commands or keystrokes to execute with a single click',
        'D': 'Track changes and comments made by multiple collaborative reviewers'
    },
    correct_option='C'
)

# Target 4: Q_SS3_AGR_008
update_q(
    'Q_SS3_AGR_008',
    stem='A major practical limitation of artificial insemination in livestock farming in rural areas is the:',
    options={
        'A': 'Difficulty in accurately detecting the exact onset of heat (estrus) in cows',
        'B': 'Inability of crossbred dairy calves to digest maternal colostrum',
        'C': 'Requirement for specialized veterinary skills and liquid nitrogen cold storage',
        'D': 'High incidence of tick-borne parasites transferred through breeding gear'
    },
    correct_option='C'
)

# Target 5: Q_SS3_GOV_010
update_q(
    'Q_SS3_GOV_010',
    stem='The primary objective of peace education in secondary school curricula is to:',
    options={
        'A': 'Prepare school leavers for mandatory recruitment into the armed forces',
        'B': 'Teach statutory rules governing physical combat during civil unrest',
        'C': 'Equip young citizens with values of tolerance, non-violence, and peaceful conflict resolution',
        'D': 'Train students in forensic investigation procedures for juvenile crimes'
    },
    correct_option='C'
)

# Target 6: Q_SS3_ECO_004
update_q(
    'Q_SS3_ECO_004',
    stem='High domestic savings rates in the Asian Tigers contributed to rapid economic development by:',
    options={
        'A': 'Eliminating government external borrowing for public infrastructure',
        'B': 'Increasing short-term consumer spending on imported household merchandise',
        'C': 'Providing cheap domestic capital for manufacturing investment and infrastructure',
        'D': 'Suppressing commercial bank reserves to stimulate stock market trading'
    },
    correct_option='C'
)

# ==============================================================================
# 3. TASK 3: SIMPLIFY ADVANCED LANGUAGE IN SS1 BIOLOGY
# ==============================================================================
update_q(
    'Q_SS1_BIO_029',
    stem='The bending growth of a plant shoot toward a source of light is known as:',
    options={
        'A': 'Positive hydrotropism',
        'B': 'Negative phototropism',
        'C': 'Positive phototropism',
        'D': 'Negative geotropism'
    },
    correct_option='C'
)

update_q(
    'Q_SS1_BIO_031',
    stem='Which plant hormone promotes the bending of plant shoots toward sunlight by causing cells to grow longer on the shaded side?',
    options={
        'A': 'Abscisic acid',
        'B': 'Ethylene gas',
        'C': 'Auxin',
        'D': 'Cytokinin'
    },
    correct_option='C'
)

# ==============================================================================
# 4. CLEAN REMAINING PADDED / COMICALLY EXTREME DISTRACTORS
# ==============================================================================
update_q(
    'Q_SS1_CHS_005',
    options={
        'A': 'The authority of local government councils to impose federal tariffs',
        'B': 'Appointment of judicial magistrates without educational qualifications',
        'C': 'Constitutional division of legislative and executive powers between tiers of government',
        'D': 'Abolition of traditional customary rulers across local communities'
    },
    correct_option='C'
)

update_q(
    'Q_SS1_CHS_008',
    options={
        'A': 'Refusal of registered voters to participate in voluntary civic organizations',
        'B': 'The temporary suspension of traffic regulations on state highways',
        'C': 'Breakdown of social order and collapse of peaceful community co-existence',
        'D': 'Introduction of competitive civil service recruitment examinations'
    },
    correct_option='C'
)

update_q(
    'Q_SS1_GOV_008',
    options={
        'A': 'Subordination of constitutional courts to military tribunals',
        'B': 'The absolute suspension of the judicial review process',
        'C': 'Equal treatment of all citizens before ordinary law regardless of social status',
        'D': 'Arbitrary exercise of police authority without search warrants'
    },
    correct_option='C'
)

update_q(
    'Q_SS1_GOV_015',
    options={
        'A': 'Executive interference in judicial appointments and court rulings',
        'B': 'Judicial independence, freedom of the press, and legal protection of human rights',
        'C': 'Unconditional immunity for executive ministers committing financial corruption',
        'D': 'Censorship of broadcast radio commentary criticizing municipal policies'
    },
    correct_option='B'
)

update_q(
    'Q_SS2_CRS_010',
    options={
        'A': 'Kings in Israel were forbidden from commanding soldiers in war',
        'B': 'Kings were absolute autocrats who could disobey prophetic warnings with impunity',
        'C': 'Kings ruled under God as covenant stewards subject to divine moral laws',
        'D': 'Priests had the sole legal authority to tax citizens and draft soldiers'
    },
    correct_option='C'
)

update_q(
    'Q_SS2_GOV_018',
    options={
        'A': 'Excessive transparency and financial discipline in government ministries',
        'B': 'Electoral malpractices and political crises in the First Republic',
        'C': 'Implementation of universal secondary education across rural districts',
        'D': 'Rapid growth in agricultural production and food security'
    },
    correct_option='B'
)

update_q(
    'Q_SS2_ECO_003',
    options={
        'A': 'Expansionary monetary policy (lowering cash reserve ratios)',
        'B': 'A restrictive fiscal policy that reduces public expenditure and raises taxes',
        'C': 'Subsidizing industrial raw materials for private manufacturing companies',
        'D': 'Increasing statutory minimum wage across all sectors'
    },
    correct_option='B'
)

update_q(
    'Q_SS2_COM_003',
    options={
        'A': 'Eliminate all internal bookkeeping and accounting documentation',
        'B': 'Comply with standard company tax registration requirements',
        'C': 'Form a corporate business entity with independent legal personality',
        'D': 'Sell shares on the London Stock Exchange'
    },
    correct_option='C'
)

update_q(
    'Q_SS2_COM_008',
    options={
        'A': 'Strict government inspection of all printed product brochures',
        'B': 'Informing, persuading, and reminding prospective consumers about goods and services',
        'C': 'Forcing retail outlets to stock products at loss-making prices',
        'D': 'Preventing rival commercial firms from producing competing items'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_PHY_001',
    options={
        'A': 'Heat energy can be completely converted into mechanical work with 100% efficiency',
        'B': 'Thermal energy cannot spontaneously flow from a colder body to a hotter body without external work',
        'C': 'The total energy of an isolated thermodynamic system is constant',
        'D': 'Absolute zero temperature can be easily reached using basic water cooling'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_CHS_013',
    options={
        'A': 'Citizens are only subject to customary laws in their local communities',
        'B': 'Every adult citizen is legally bound to know, obey, and defend constitutional provisions',
        'C': 'Public civil servants have legal immunity from observing civic obligations',
        'D': 'Citizens may freely choose which judicial laws to observe'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_CHS_019',
    options={
        'A': 'Staging violent street protests outside state government secretariats',
        'B': 'Filing public petitions and lobbying representatives through lawful advocacy',
        'C': 'Refusing to pay federal income taxes until legislation is passed',
        'D': 'Sponsoring private broadcast boycotts of state media stations'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_GOV_007',
    options={
        'A': 'Promote regional commercial integration through common customs tariffs',
        'B': 'Settle boundary disputes and maintain peaceful diplomatic relations',
        'C': 'Construct interstate railway lines across member countries',
        'D': 'Enforce democratic elections and good governance standards'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_GOV_008',
    options={
        'A': 'Eradication of infectious tropical diseases across member states',
        'B': 'Establishment of a unified commercial banking regulator for West Africa',
        'C': 'Placement of regional mineral resources under unitary central command',
        'D': 'Elimination of customs duties and trade barriers among member states'
    },
    correct_option='D'
)

update_q(
    'Q_SS3_GOV_011',
    options={
        'A': 'Total elimination of all crime and complete eradication of public poverty',
        'B': 'Strict restrictions on public protests and freedom of speech',
        'C': 'Unprecedented growth in industrial technology and manufacturing output',
        'D': 'Establishment of stable multi-party constitutional democracies'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_GOV_015',
    options={
        'A': 'Encouraging domestic savings and controlling monetary money supply',
        'B': 'Pegging the domestic currency exchange rate strictly to crude oil prices',
        'C': 'Direct backing of domestic currency exclusively with foreign treasury bills',
        'D': 'Compulsory indexing of domestic wages to international inflation rates'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_GOV_016',
    options={
        'A': 'Imposing punitive import tariffs on finished industrial merchandise',
        'B': 'Promoting agricultural self-sufficiency and manufacturing growth',
        'C': 'Complete restriction on foreign commercial vessels in territorial waters',
        'D': 'Encouraging international tourism and cultural exchange programs'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_GOV_018',
    options={
        'A': 'Establishment of military bases across foreign territories',
        'B': 'Promotion of African unity, regional peace, and sovereign independence',
        'C': 'Signing mutual military defense treaties with nuclear superpowers',
        'D': 'Restricting foreign educational exchange programs for students'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_GOV_020',
    options={
        'A': 'Requires the President to obtain Senate approval for high commissioner postings',
        'B': 'Affirms that Africa remains the centerpiece of foreign diplomatic policy',
        'C': 'Restricts citizens from holding dual citizenship in foreign countries',
        'D': 'Mandates reciprocal visa-free entry for all visiting foreign diplomats'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_GEO_008',
    options={
        'A': 'Deep percolation of surface water into porous limestone joints',
        'B': 'High rates of chemical oxidation in humid tropical climates',
        'C': 'Intense chemical carbonation creating underground sinkholes',
        'D': 'Rainwater runs off rapidly across steep, bare rock surfaces without soaking in'
    },
    correct_option='D'
)

update_q(
    'Q_SS3_GEO_015',
    options={
        'A': 'Extremely high relative humidity exceeding 90% throughout the year',
        'B': 'Cooler average temperatures due to high altitude above sea level',
        'C': 'Heavy snowfall and freezing temperatures during the harmattan season',
        'D': 'Prolonged torrential rainfall throughout the dry harmattan months'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_GEO_020',
    options={
        'A': 'Sharp decline in world commodity prices for agricultural exports',
        'B': 'The oil boom which diverted capital and labor toward petroleum exploration',
        'C': 'Total domestic failure of all cocoa and groundnut seed varieties',
        'D': 'Massive rural migration of foreign laborers leaving domestic plantations'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_ECO_003',
    options={
        'A': 'By taking commercial foreign loans to finance domestic consumer goods',
        'B': 'By investing heavily in primary and secondary technical education',
        'C': 'By subsidizing imported luxury automobiles for senior civil servants',
        'D': 'By nationalizing all private farmland and domestic livestock ranches'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_ECO_008',
    options={
        'A': 'Private enterprises were given tax holidays to expand manufacturing exports',
        'B': 'Commercial banks were required to lend to agricultural smallholders',
        'C': 'The government nationalized commercial retail trading stores',
        'D': 'Foreign direct investments were fully protected under bilateral treaties'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_ECO_011',
    options={
        'A': 'A healthier workforce is more productive, energetic, and takes fewer sick days',
        'B': 'Healthcare services directly generate foreign exchange earnings',
        'C': 'Hospital construction stimulates foreign capital flight into overseas banks',
        'D': 'It guarantees that every citizen receives equal university education'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_ECO_016',
    options={
        'A': 'Volatility of government budget revenues due to fluctuating global crude prices',
        'B': 'Rapid growth in domestic automotive manufacturing and export trade',
        'C': 'The depletion of proved petroleum reserves within five years',
        'D': 'Complete elimination of all public internal and external debt'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_ACC_008',
    options={
        'A': 'Expected selling price of inventory plus showroom rent expenses',
        'B': 'Original purchase invoice cost plus delivery and handling charges',
        'C': 'Estimated sales value minus estimated costs of completion and disposal',
        'D': 'Current replacement cost quoted by wholesale manufacturers'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_ACC_012',
    options={
        'A': 'Must register the business name with the Corporate Affairs Commission',
        'B': 'Must prepare a formal Joint Venture Agreement or Memorandum of Understanding',
        'C': 'Must obtain an operating charter from the Central Bank of Nigeria',
        'D': 'Must issue ordinary shares to the general public on the stock exchange'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_ACC_021',
    options={
        'A': 'Manage wholesale credit terms directly with foreign manufacturers',
        'B': 'Calculate and deduct personal income taxes for all branch personnel',
        'C': 'Maintain complete control over accounting books and branch inventory pricing',
        'D': 'Audit head office financial statements and sign directors reports'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_COM_003',
    options={
        'A': 'By restricting the total number of shareholders to a statutory maximum',
        'B': 'By requiring directors to hold substantial personal equity holdings',
        'C': 'By prohibiting private companies from offering shares to the general public',
        'D': 'By filing audited financial statements with state tax boards'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_COM_010',
    options={
        'A': 'Right to vote on key resolutions at the annual general meeting',
        'B': 'Priority right to receive dividends before ordinary equity holders',
        'C': 'Direct entitlement to seize corporate assets upon debt default',
        'D': 'Exemption from paying annual dividends to ordinary shareholders'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_COM_012',
    options={
        'A': 'Legal immunity protecting directors from personal debt lawsuits',
        'B': 'The right to issue currency notes on behalf of the central bank',
        'C': 'The power to sue and be sued in its own corporate name',
        'D': 'Exemption from paying corporate income tax on operating profits'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_COM_013',
    options={
        'A': 'Its shares are compulsorily transferred to government ministries',
        'B': 'The company continues in legal existence unaffected by member deaths',
        'C': 'All corporate bank accounts are immediately frozen and closed',
        'D': 'The firm automatically converts into a sole proprietorship'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_MKT_001',
    options={
        'A': 'Selling products across multiple sovereign countries and international borders',
        'B': 'Selling farm produce only at local weekly market squares',
        'C': 'Exchanging industrial goods exclusively within a single municipality',
        'D': 'Distributing merchandise through state-owned marketing boards'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_MKT_004',
    options={
        'A': 'Strategic decisions regarding product design, pricing, promotion, and distribution in foreign markets',
        'B': 'Shelf arrangements and aisle displays inside neighborhood retail stores',
        'C': 'Recruitment of sales personnel for local municipal branch offices',
        'D': 'Setting wholesale delivery schedules for domestic retail shops'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_MKT_005',
    options={
        'A': 'Facilitates electronic funds transfer, online orders, and global customer reach',
        'B': 'It exempts commercial banks from maintaining statutory cash reserves',
        'C': 'Eliminates the need for transportation logistics and ocean shipping',
        'D': 'Guarantees that all online consumer inquiries result in immediate sales'
    },
    correct_option='A'
)

update_q(
    'Q_SS3_MKT_007',
    options={
        'A': 'By using substandard ingredients that reduce product durability',
        'B': 'By modifying product features, packaging, or formulation to match foreign consumer tastes and regulations',
        'C': 'By increasing export prices beyond the purchasing power of consumers',
        'D': 'By advertising products without translating copy into local languages'
    },
    correct_option='B'
)

update_q(
    'Q_SS3_MKT_015',
    options={
        'A': 'The legal risk of product rejection and import seizures by customs authorities',
        'B': 'The loss of brand reputation and consumer trust in foreign target markets',
        'C': 'Allowing the enterprise to bypass international patent registration rules',
        'D': 'Exposing company executives to financial penalties and legal liability'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_MKT_017',
    options={
        'A': 'Fluctuations in international foreign exchange currency rates',
        'B': 'Differences in business languages, consumer cultures, and customs',
        'C': 'The widespread use of commodity tokens as universal legal tender',
        'D': 'High import tariffs, customs quotas, and protectionist regulations'
    },
    correct_option='C'
)

update_q(
    'Q_SS3_DGT_019',
    options={
        'A': 'Facilitates secure remote access to school or organizational networks over the Internet',
        'B': 'Eliminates the need for physical cabling across local computer networks',
        'C': 'Prevents computer viruses from infecting workstation hard drives',
        'D': 'Increases broadband Internet download speeds automatically'
    },
    correct_option='A'
)

# Save back to JSON files
with open('data/question_bank_ss1.json', 'w', encoding='utf-8') as f:
    json.dump(ss1, f, indent=2, ensure_ascii=False)
with open('data/question_bank_ss2.json', 'w', encoding='utf-8') as f:
    json.dump(ss2, f, indent=2, ensure_ascii=False)
with open('data/question_bank_ss3.json', 'w', encoding='utf-8') as f:
    json.dump(ss3, f, indent=2, ensure_ascii=False)

print("Saved updated question banks.")
