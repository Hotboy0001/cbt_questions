"""
High quality, curriculum-accurate distractor enhancements for 152 SS2 questions.
Loads exact candidate questions from scripts/ss2_selected_cands.json.
Updates target_dist_key with academically rigorous, parallel distractors longer than correct_text.
"""
import json

# Dictionary of high-quality expansions keyed by question ID
expansions = {
    # ==================== Biology (7) ====================
    'Q_SS2_BIO_001': 'Trypsin (pancreatic protease)',
    'Q_SS2_BIO_003': 'Emulsify ingested dietary fats and create an alkaline medium to stimulate intestinal lipase',
    'Q_SS2_BIO_004': 'Reticulum (honeycomb)',
    'Q_SS2_BIO_005': 'It chemically digests complex cellulose fibers into simple soluble glucose monomers in the intestine',
    'Q_SS2_BIO_009': 'Their body tissues produce zero metabolic waste products and absorb all required nutrients through cutaneous pores',
    'Q_SS2_BIO_015': 'Neither antibody a nor antibody b circulating within their blood plasma',
    'Q_SS2_BIO_017': 'External filamentous gills with opercular flaps',

    # ==================== Chemistry (10) ====================
    'Q_SS2_CHM_003': 'Sodium oxide (Na2O) and solid calcium oxide (CaO) particulates',
    'Q_SS2_CHM_004': 'Electrolytic dissociation',
    'Q_SS2_CHM_005': 'Anode (positive electrode) where oxidation of chemical species occurs',
    'Q_SS2_CHM_006': 'Atmospheric pressure and barometric humidity above the electrolytic tank',
    'Q_SS2_CHM_009': 'Electrical energy into mechanical kinetic and gravitational potential energy',
    'Q_SS2_CHM_010': 'It accelerates the rapid thermal melting and dissolution of solid copper and zinc electrodes',
    'Q_SS2_CHM_017': 'The rate of sedimentation at which undissolved crystalline solute particles settle to the bottom of a glass container',
    'Q_SS2_CHM_020': 'Ascending paper chromatography',
    'Q_SS2_CHM_021': 'The reaction vessel is permanently unsealed and open to the surrounding atmosphere',
    'Q_SS2_CHM_022': 'Completely cease all microscopic molecular collisions and freeze the chemical reaction',

    # ==================== Physics (9) ====================
    'Q_SS2_PHY_001': 'Total internal reflection of light waves',
    'Q_SS2_PHY_002': 'Virtual, vertically inverted, magnified, and formed behind the object',
    'Q_SS2_PHY_004': 'They project real inverted magnified optical images directly onto driver windshields',
    'Q_SS2_PHY_006': 'cos(i) / cos(r) = constant (critical wavelength ratio λ)',
    'Q_SS2_PHY_007': 'Light must travel from an optically less dense into a denser medium, and the angle of incidence must be less than forty-five degrees',
    'Q_SS2_PHY_009': 'Consist of mutually perpendicular oscillating electric and magnetic transverse wave vectors',
    'Q_SS2_PHY_010': 'Mass and density of the vibrating tuning fork',
    'Q_SS2_PHY_011': 'Harmonic overtone frequency number',
    'Q_SS2_PHY_012': 'The ambient atmospheric air pressure, humidity, and barometric density in the auditorium hall',

    # ==================== English Language (3) ====================
    'Q_SS2_ENG_005': 'Four initial consonant sounds',
    'Q_SS2_ENG_012': 'Interrogate or question formally',
    'Q_SS2_ENG_014': 'Focusing directly on the key central themes and main points required by the examination prompt',

    # ==================== Literature in English (15) ====================
    'Q_SS2_LIT_002': 'Deliberate public mockery of ancestral indigenous cultural dances',
    'Q_SS2_LIT_003': 'Flowing freshwater rivers cascading down mountain valleys',
    'Q_SS2_LIT_004': 'To seek legal revenge and punish all individuals who brought cultural hypocrisy into his village',
    'Q_SS2_LIT_006': 'A noisy mechanical factory grinding heavy industrial quarry stones',
    'Q_SS2_LIT_008': 'Oxymoron and extended dramatic hyperbole',
    'Q_SS2_LIT_009': 'The educational, economic, and scientific benefits of modern computer technology',
    'Q_SS2_LIT_010': "'I shall pack all my personal belongings and flee to the safety of a neighbouring province'",
    'Q_SS2_LIT_012': 'The speaker is awarded an international university scholarship and permanently relocates overseas',
    'Q_SS2_LIT_013': 'The Republic of The Gambia',
    'Q_SS2_LIT_014': 'A recreational beachfront luxury resort developed exclusively for international tourist leisure',
    'Q_SS2_LIT_015': 'Aloof, emotionally indifferent, and completely detached',
    'Q_SS2_LIT_017': 'Crushing military defeat and public humiliation',
    'Q_SS2_LIT_018': 'A purely biological muscular organ used solely for mastication',
    'Q_SS2_LIT_019': 'The fierce athletic rivalry between competing football clubs contesting an annual continental tournament',
    'Q_SS2_LIT_020': 'Deeply melancholic, resentful, and bitter',

    # ==================== Christian Religious Studies (20) ====================
    'Q_SS2_CRS_001': 'His heroic military triumphs and territorial conquests over hostile neighbouring Canaanite tribes',
    'Q_SS2_CRS_003': 'To coronate himself hereditary absolute monarch and establish dynastic kingship across all twelve tribes',
    'Q_SS2_CRS_004': 'The ancient sacred oak of Mamre situated close to Hebron',
    'Q_SS2_CRS_005': 'He imposed punitive confiscatory taxes on impoverished peasants to construct monumental stone pyramids',
    'Q_SS2_CRS_007': 'Hannah, the pious praying mother of prophet Samuel',
    'Q_SS2_CRS_008': 'The manual redirection of the swollen River Jordan into the Dead Sea through extensive diversion canals',
    'Q_SS2_CRS_009': 'Promoting ethnic nepotism and exclusively favoring relatives in state contracts',
    'Q_SS2_CRS_010': 'Judicial magistrates in ancient Israel were strictly prohibited from providing counsel or resolving public grievances',
    'Q_SS2_CRS_011': 'Forging an immediate diplomatic and military mutual defense pact with the pagan Amalekites',
    'Q_SS2_CRS_012': "'Ratify permanent commercial treaties and swear allegiance to Canaanite pagan deities for trade concessions'",
    'Q_SS2_CRS_013': 'By dispatching a giant golden eagle soaring continuously ahead of the nomadic camp',
    'Q_SS2_CRS_015': "'Unsheathe your bronze swords, charge forward boldly, and launch an immediate counter-offensive against Pharaoh\\'s armored cavalry squadrons'",
    'Q_SS2_CRS_016': 'The congregation organized manual labor brigades to excavate deep subterranean aquifer wells using bronze shovels',
    'Q_SS2_CRS_018': 'They consistently refused to wear consecrated linen garments during national festivals and unlawfully traded holy incense to pagan foreign merchants',
    'Q_SS2_CRS_019': 'Because Eli failed to construct a permanent monumental stone temple complex to replace the tabernacle at Shiloh',
    'Q_SS2_CRS_020': 'Hophni and Phinehas genuinely repented of their transgressions, presented burnt sin offerings at the altar, and were miraculously delivered from death',
    'Q_SS2_CRS_021': "He unconditionally surrendered all of Israel's bronze weaponry and military battle chariots to the pagan king of Amalek",
    'Q_SS2_CRS_022': "'Amassing royal treasures of gold and fine silver is far more acceptable than heeding the voice of the prophets'",
    'Q_SS2_CRS_023': 'Saul was bound in bronze fetters and immediately deported into permanent Babylonian exile',
    'Q_SS2_CRS_024': "'Isaac would immediately be crowned reigning monarch over all the fortified kingdoms throughout ancient Canaan'",

    # ==================== Citizenship and Heritage Studies (13) ====================
    'Q_SS2_CHS_001': 'The incumbent President exercises absolute sovereign immunity above all statutory laws and can never be questioned by any law court',
    'Q_SS2_CHS_006': 'Unitary Centralized Representation Doctrine',
    'Q_SS2_CHS_007': 'Fully sponsored compulsory overseas postgraduate university education for all secondary school leavers',
    'Q_SS2_CHS_008': 'Their statutory legal validity expires automatically at the conclusion of every quadrennial general election cycle',
    'Q_SS2_CHS_009': 'Florentine diplomat Niccolò Machiavelli',
    'Q_SS2_CHS_010': 'Interpret statutory provisions, adjudicate disputed election petitions, and determine constitutional cases',
    'Q_SS2_CHS_011': 'By conducting plenary votes of no confidence to summarily dismiss appointed federal cabinet ministers from office',
    'Q_SS2_CHS_014': 'Actively campaign and contest for parliamentary elective seats while retaining their active permanent civil service employment',
    'Q_SS2_CHS_015': 'Total absence of hierarchical authority and organizational grade levels in government ministries',
    'Q_SS2_CHS_016': 'Corporate Affairs Commission (CAC Registry)',
    'Q_SS2_CHS_017': 'Osun-Osogbo Sacred Grove in Osun State (inscribed in 2005)',
    'Q_SS2_CHS_019': 'Cross River National Park (Dense Rainforest Biome)',
    'Q_SS2_CHS_020': 'It actively promotes the rapid commercial logging and deforestation of pristine equatorial rainforest reserves',

    # ==================== Government (14) ====================
    'Q_SS2_GOV_002': 'The entire indigenous population had universally converted to Western Christianity and adopted English common law prior to British colonial occupation',
    'Q_SS2_GOV_003': 'The British colonial administration strictly exempted all eastern communities from paying direct taxes and dismantled all regional court jurisdictions',
    'Q_SS2_GOV_004': 'Constitutional Monarchy and Feudalism',
    'Q_SS2_GOV_005': 'Chief Obafemi Awolowo (Action Group Leader)',
    'Q_SS2_GOV_006': 'The Nigerian Tribune (founded in Ibadan)',
    'Q_SS2_GOV_008': 'The immediate unilateral closure and complete financial withdrawal of all British multinational commercial banks across West Africa',
    'Q_SS2_GOV_011': 'It immediately dissolved the British colonial civil administration and abolished the constitutional executive office of the Governor-General',
    'Q_SS2_GOV_012': 'It excluded traditional emirs, obas, and natural rulers completely from representation in the regional legislative houses of chiefs',
    'Q_SS2_GOV_014': 'The Chief Justice of the Federation (presiding over the Federal Supreme Court)',
    'Q_SS2_GOV_015': 'It completely dissolved the semi-autonomous regions, consolidated all executive powers in Lagos, and established a centralized unitary system of government',
    'Q_SS2_GOV_018': 'Massive fiscal treasury surpluses resulting from the unprecedented global export of heavy manufactured industrial machinery',
    'Q_SS2_GOV_019': 'National Health Insurance Scheme (NHIS Healthcare)',
    'Q_SS2_GOV_020': 'Strict constitutional adherence to institutional checks and balances between distinct executive, legislative, and judicial branches',
    'Q_SS2_GOV_021': 'Government administered exclusively by active-duty military generals governing through arbitrary executive decrees and edicts',

    # ==================== Geography (6) ====================
    'Q_SS2_GEO_003': 'Statutory interstate trade restrictions prohibit the commercial vehicular haulage of raw mineral rocks across regional borders',
    'Q_SS2_GEO_005': 'Maiduguri-Yola northeastern agricultural corridor',
    'Q_SS2_GEO_009': 'Manually engraving and printing adhesive postal postage stamps on vintage rotary press equipment',
    'Q_SS2_GEO_010': 'Static paper cartographic sheets can automatically refresh their topographic vectors in real time using orbital satellite telemetry',
    'Q_SS2_GEO_013': 'An array grid of square pixel cells containing scalar digital brightness values',
    'Q_SS2_GEO_014': 'A collection of discrete topological vector vertices connected arbitrarily by mechanical elastic strings',

    # ==================== Economics (9) ====================
    'Q_SS2_ECO_003': 'A contractionary fiscal policy (drastically reducing public capital expenditure and increasing direct taxation rates)',
    'Q_SS2_ECO_006': 'Total realized government fiscal revenue exceeds total public expenditure',
    'Q_SS2_ECO_007': 'Imposing statutory retail price cuts and subsidizing consumer household staples',
    'Q_SS2_ECO_011': 'Aggregate National Income plus unearned government transfer payments',
    'Q_SS2_ECO_012': 'Excessive institutional reliance on automated electronic census databases and digital satellite registries',
    'Q_SS2_ECO_014': 'Routine transactions motive for daily market purchases',
    'Q_SS2_ECO_016': 'Securities and Exchange Commission (capital market regulator)',
    'Q_SS2_ECO_017': 'A momentary, localized price spike affecting an isolated individual agricultural commodity during market shortages',
    'Q_SS2_ECO_018': 'Long-term structural bottleneck inflation',

    # ==================== Financial Accounting (13) ====================
    'Q_SS2_ACC_001': 'To itemize and summarize all tangible non-current capital assets, current assets, and long-term liabilities of the business entity',
    'Q_SS2_ACC_002': "Interest credited on partners' invested capital",
    'Q_SS2_ACC_006': 'The Capital Account ledger balance remains permanently fixed and unchanged throughout the operational existence of the business partnership',
    'Q_SS2_ACC_007': 'Monthly executive salary drawings and operational performance bonuses paid to active managing partners',
    'Q_SS2_ACC_009': 'Neither side, because partnership capital accounts must strictly carry zero net balances at year end',
    'Q_SS2_ACC_010': 'It grants statutory legal exemption relieving the business partnership from remitting corporate income taxes to revenue authorities',
    'Q_SS2_ACC_011': 'Agreed annual share of divisible net profit',
    'Q_SS2_ACC_012': 'The aggregate cumulative drawings taken out during the fiscal accounting year',
    'Q_SS2_ACC_014': 'The partner is entitled to immediate cash bonus allocations and special management allowances',
    'Q_SS2_ACC_015': "Partner's Personal Drawings Account",
    'Q_SS2_ACC_016': 'Capital and Current accounts are completely merged into a single consolidated liquid cash balance under current assets',
    'Q_SS2_ACC_017': "Debit Sales Revenue Account ₦8,000; Credit Partner's Capital Current Account ₦8,000",
    'Q_SS2_ACC_018': "Debit Profit and Loss Appropriation Account ₦2,000; Credit Partner's Personal Current Account ₦2,000",

    # ==================== Commerce (15) ====================
    'Q_SS2_COM_001': 'The direct mechanical transportation and physical haulage of raw agricultural produce to wholesale commodity markets',
    'Q_SS2_COM_003': 'Fulfill statutory compliance requirements mandated by government corporate tax assessment and audit authorities',
    'Q_SS2_COM_004': 'It permanently conceals product specifications and prevents potential buyers from ever learning about newly released goods',
    'Q_SS2_COM_005': 'Printed daily newspaper',
    'Q_SS2_COM_006': 'It relies strictly on high-speed terrestrial broadband fibre-optic network infrastructure and expensive computer displays',
    'Q_SS2_COM_008': 'Mandatory pre-publication censorship and statutory review of every promotional message by federal regulatory bodies',
    'Q_SS2_COM_009': 'Permanently emigrating, securing foreign naturalized citizenship, and establishing lifelong foreign residency abroad',
    'Q_SS2_COM_010': 'Obudu Mountain Resort (Cross River State)',
    'Q_SS2_COM_011': 'It renders domestic commercial agriculture unnecessary by substituting foreign luxury packaged food imports for local farming',
    'Q_SS2_COM_013': 'The insurer automatically seizes and confiscates all unencumbered private properties and assets belonging to the policyholder',
    'Q_SS2_COM_014': 'The insurance underwriter guarantees payment of financial compensation even if the insured deliberately caused the damage through fraud',
    'Q_SS2_COM_015': 'Comprehensive fire indemnity insurance policies can only be procured and underwritten by federal government ministries',
    'Q_SS2_COM_018': 'Open anonymous depository accounts and execute unrestricted financial transactions without presenting valid identification',
    'Q_SS2_COM_019': 'Non-resident Nigerian Domiciliary Account',
    'Q_SS2_COM_020': 'Completely refusing to accept liquid cash deposits from retail market traders and private businesses',

    # ==================== Marketing (11) ====================
    'Q_SS2_MKT_001': 'Information utility (communicating product specifications through promotional media)',
    'Q_SS2_MKT_004': 'The complete lack of any registered private courier, haulage, or commercial logistics firms',
    'Q_SS2_MKT_006': 'International humanitarian organizations like the United Nations World Food Programme',
    'Q_SS2_MKT_008': 'Permanently quarantine warehouse merchandise and prevent stored products from ever being sold',
    'Q_SS2_MKT_009': 'Aggrieved retail consumers organizing collective boycotts against all municipal grocery and open-air markets',
    'Q_SS2_MKT_010': 'Facilitating the illegal trafficking and covert distribution of prohibited contraband weapons across stall stalls',
    'Q_SS2_MKT_011': 'By subsidizing retail merchandise and selling essential food commodities at massive daily price discounts',
    'Q_SS2_MKT_012': 'A monopolistic state cartel',
    'Q_SS2_MKT_013': 'Statutory government revenue enforcement officers, treasury tax assessors, and public fiscal audit inspectors operating for state authorities',
    'Q_SS2_MKT_016': 'Engineering and assembling automated robotic machinery for heavy industrial factory production lines',
    'Q_SS2_MKT_017': 'They can be transported without any heavy freight vehicles, specialized shipping vessels, or handling equipment',

    # ==================== Digital Technologies (7) ====================
    'Q_SS2_DGT_001': 'Random Access Memory module (high-speed volatile RAM)',
    'Q_SS2_DGT_002': 'ROM (Read Only Memory firmware chip)',
    'Q_SS2_DGT_003': 'Generating physical electrical power and regulating alternating current voltages for connected peripherals',
    'Q_SS2_DGT_006': 'Automatically scan text documents to detect grammatical mistakes and translate paragraphs into foreign European languages',
    'Q_SS2_DGT_009': 'Micro Sparkline chart',
    'Q_SS2_DGT_010': 'To automatically locate, select, and permanently erase all unformatted blank rows and empty cells across the active worksheet',
    'Q_SS2_DGT_011': 'AVERAGE (or AVERAGEIF)'
}

def apply_ss2():
    with open('scripts/ss2_selected_cands.json', 'r', encoding='utf-8') as f:
        cands = json.load(f)
    
    with open('data/question_bank_ss2.json', 'r', encoding='utf-8') as f:
        bank = json.load(f)
        
    applied = 0
    for subj, qlist in cands.items():
        for cand in qlist:
            qid = cand['id']
            if qid not in expansions:
                print(f"Warning: {qid} missing in expansions map!")
                continue
            
            new_text = expansions[qid]
            target_key = cand['target_dist_key']
            
            # Find in bank
            found = False
            for q in bank[subj]:
                if q['id'] == qid:
                    assert target_key != q['correct_option'], f"Error: target_key {target_key} is correct option in {qid}!"
                    corr_text = q['options'][q['correct_option']]
                    assert len(new_text) >= len(corr_text) + 2 or len(new_text) >= len(corr_text), f"{qid}: {len(new_text)}c not >= corr ({len(corr_text)}c)"
                    q['options'][target_key] = new_text
                    applied += 1
                    found = True
                    break
            assert found, f"QID {qid} not found in bank for subject {subj}!"
            
    with open('data/question_bank_ss2.json', 'w', encoding='utf-8') as f:
        json.dump(bank, f, indent=2, ensure_ascii=False)
        
    print(f"Successfully applied {applied} SS2 distractor enhancements!")

if __name__ == '__main__':
    apply_ss2()
