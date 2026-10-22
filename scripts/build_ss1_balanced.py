"""
High quality, curriculum-accurate distractor enhancements for 75 SS1 questions.
Loads exact candidate questions from scripts/ss1_selected_cands.json.
Updates target_dist_key with academically rigorous, parallel distractors longer than correct_text.
"""
import json

# Dictionary of high-quality expansions keyed by question ID
expansions = {
    # Physics (2)
    'Q_SS1_PHY_001': 'Instantaneous linear velocity of a moving object',
    'Q_SS1_PHY_005': 'Standard metric vernier calipers with dual reading scales',

    # Literature in English (2)
    'Q_SS1_LIT_001': 'A systematic empirical compilation of physical and chemical laboratory experiments',
    'Q_SS1_LIT_003': 'Diagnosing clinical medical illnesses in secondary healthcare hospital wards',

    # Christian Religious Studies (8)
    'Q_SS1_CRS_001': 'Creating magnificent architectural stone temples and monuments in ancient cities',
    'Q_SS1_CRS_002': 'The construction of golden royal palaces in Nineveh',
    'Q_SS1_CRS_004': 'Accumulating personal gold wealth and commanding mighty military divisions',
    'Q_SS1_CRS_007': 'The formal political treaties ratified between sovereign Middle Eastern empires',
    'Q_SS1_CRS_008': 'Because He constructs magnificent architectural stone synagogues across Jerusalem and Galilee',
    'Q_SS1_CRS_009': 'Immediately acquire boundless material wealth and political dominion across all nations',
    'Q_SS1_CRS_010': 'Feast of Dedication (Hanukkah temple celebration)',
    'Q_SS1_CRS_011': 'He miraculously fed five thousand hungry men with five barley loaves and two dried fish',

    # Citizenship and Heritage Studies (10)
    'Q_SS1_CHS_001': 'A temporary commercial residency visa issued strictly for business trading across international maritime borders and free trade zones',
    'Q_SS1_CHS_002': 'Purchasing equity shares in an overseas commercial aviation consortium and speculative real estate development',
    'Q_SS1_CHS_003': 'Purchasing expensive commercial real estate properties in an overseas metropolitan municipality',
    'Q_SS1_CHS_005': 'The statutory executive prerogative of state governors to dissolve local municipal legislative councils',
    'Q_SS1_CHS_008': 'The complete elimination of all standard civic laws and the abolition of municipal police enforcement',
    'Q_SS1_CHS_009': 'Direct personal kinship with reigning monarchs and hereditary noble chieftains across royal aristocratic lineages',
    'Q_SS1_CHS_010': 'Total legal exemption from remitting personal income taxes or public municipal sanitation service levies',
    'Q_SS1_CHS_011': 'Freedom to unilaterally disobey lawful judicial court summons',
    'Q_SS1_CHS_012': 'Right to embark on mandatory industrial strikes across private healthcare and commercial transport companies',
    'Q_SS1_CHS_015': 'To ensure that all eligible secondary school graduates automatically receive foreign university travel visas',

    # Government (9)
    'Q_SS1_GOV_001': 'The specialized physical study of atmospheric climates and oceanic meteorological currents',
    'Q_SS1_GOV_003': 'Operating private municipal commercial shopping malls for corporate profits across regional border towns',
    'Q_SS1_GOV_008': 'The complete abolition of all written statutory penal codes across the entire national federation',
    'Q_SS1_GOV_013': 'Absolute monarchical rule where hereditary kings govern entirely without judicial oversight',
    'Q_SS1_GOV_014': 'The personal executive decrees issued by the managing director of a commercial commercial bank',
    'Q_SS1_GOV_015': 'Arbitrary exercise of police authority without statutory warrants and unchecked detention of political opponents',
    'Q_SS1_GOV_016': 'Appointing commercial advertising consultants to supervise retail branding campaigns for private manufacturing consortiums',
    'Q_SS1_GOV_019': 'Direct presidential appointment of private business partners without constitutional parliamentary confirmation',
    'Q_SS1_GOV_020': 'Indefinite tenure continuing until dismissed by an absolute vote of no confidence from federal parliament',

    # Geography (7)
    'Q_SS1_GEO_003': 'The internal geological fossil structure and skeletal morphology of prehistoric dinosaurs',
    'Q_SS1_GEO_004': 'Athenian philosopher Aristotle',
    'Q_SS1_GEO_008': 'The simultaneous occurrence of solar noon and daylight everywhere across all meridians of the globe',
    'Q_SS1_GEO_011': '12 solar hours and 30 minutes',
    'Q_SS1_GEO_012': 'June 21st summer solstice and December 22nd winter solstice dates',
    'Q_SS1_GEO_014': 'International Pacific Date Line passing 180 degrees through the mid-ocean',
    'Q_SS1_GEO_017': 'Mesosphere and Upper Stratosphere',

    # Economics (5)
    'Q_SS1_ECO_001': 'Classical English economist Alfred Marshall',
    'Q_SS1_ECO_002': 'National governments refuse to print enough legal tender paper currency notes to distribute freely to all households',
    'Q_SS1_ECO_004': 'Comprehensive double-entry budgetary ledger',
    'Q_SS1_ECO_009': 'Market price changes exert zero percentage impact on the total quantity of goods demanded by household consumers',
    'Q_SS1_ECO_010': 'Formally recorded and broadcasted on a national terrestrial television program network',

    # Financial Accounting (6)
    'Q_SS1_ACC_001': 'Auditing macroeconomic developmental budgets and fiscal monetary policies for the federal government authorities',
    'Q_SS1_ACC_004': 'Industrial automated factory machinery maintenance and technical repair crews',
    'Q_SS1_ACC_006': 'Perform routine balancing of double-entry general ledger control accounts at the end of every monthly fiscal period',
    'Q_SS1_ACC_007': 'Chartered Institute of Bankers of Nigeria (CIBN National Secretariat)',
    'Q_SS1_ACC_008': 'Standard verified statutory source receipts and authorized bank deposit slips',
    'Q_SS1_ACC_009': 'Every business transaction must be registered identically in two separate registered corporate bank accounts',

    # Commerce (7)
    'Q_SS1_COM_001': 'The primary extraction of metallic mineral ores, petroleum crude oil, and rough timber from geological reserves',
    'Q_SS1_COM_003': 'Commercial print and outdoor billboard advertising',
    'Q_SS1_COM_005': 'Electronic point-of-sale card terminals and digital internet banking merchant gateways',
    'Q_SS1_COM_006': 'The abundant circulation of standardized sovereign precious metallic gold and silver coins',
    'Q_SS1_COM_009': 'Participating in recreational sports competitions organized between neighborhood social community clubs',
    'Q_SS1_COM_011': 'Primary extractive forestry harvesting and oceanic fish trawling occupations',
    'Q_SS1_COM_013': 'Are securely stored inside a regional commercial customs bonded warehouse facility',

    # Marketing (9)
    'Q_SS1_MKT_001': 'Exclusively the aggressive personal door-to-door canvassing and persuasive sales pitch of manufactured factory goods',
    'Q_SS1_MKT_002': 'Selling includes comprehensive industrial engineering and product styling while marketing is restricted solely to billboard advertising',
    'Q_SS1_MKT_005': 'It promotes systematic commercial hoarding of essential consumer commodities during periods of market scarcity',
    'Q_SS1_MKT_006': 'Statutorily prevents rival domestic enterprises from registering brand trademarks with the corporate affairs commission',
    'Q_SS1_MKT_011': 'Consumers inherently seek eco-friendly organic biodegradable products regardless of promotional marketing expenditure',
    'Q_SS1_MKT_012': 'Commercial Direct Barter Concept',
    'Q_SS1_MKT_015': 'High-priced durable specialty merchandise',
    'Q_SS1_MKT_021': 'Management consultant Peter F. Drucker',
    'Q_SS1_MKT_023': 'Requires mandatory administrative price controls across all retail consumer merchandise',

    # Digital Technologies (10)
    'Q_SS1_DIG_001': 'Transmits analog radio frequency telemetry broadcast signals across ultra-high frequency military wavebands',
    'Q_SS1_DIG_003': 'Compulsory replacement of delicate thermionic internal switches following each mathematical computation cycle',
    'Q_SS1_DIG_006': 'Very large-scale integrated silicon microprocessor chips',
    'Q_SS1_DIG_013': 'The continuous electric current circulating through twisted pair copper electrical power transmission cables',
    'Q_SS1_DIG_014': 'Uninterruptible Power Supply Unit (UPS backup device)',
    'Q_SS1_DIG_016': 'Dedicated multi-channel sound synthesizer card',
    'Q_SS1_DIG_017': 'The molded polymer protective exterior desktop computer chassis and metal housing containing ventilation fan grilles',
    'Q_SS1_DIG_018': 'Synchronous analog firmware and asynchronous optical software packages',
    'Q_SS1_DIG_020': 'Automatically calculate complicated commercial financial balance sheets and audit tax profit statements',
    'Q_SS1_DIG_021': 'A specialized desktop application software package designed exclusively for browsing hyperlinked World Wide Web pages and downloading files'
}

def apply_ss1():
    with open('scripts/ss1_selected_cands.json', 'r', encoding='utf-8') as f:
        cands = json.load(f)
    
    with open('data/question_bank_ss1.json', 'r', encoding='utf-8') as f:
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
                    assert len(new_text) >= len(corr_text), f"{qid}: {len(new_text)}c not >= corr ({len(corr_text)}c)"
                    q['options'][target_key] = new_text
                    applied += 1
                    found = True
                    break
            assert found, f"QID {qid} not found in bank!"
            
    with open('data/question_bank_ss1.json', 'w', encoding='utf-8') as f:
        json.dump(bank, f, indent=2, ensure_ascii=False)
        
    print(f"Successfully applied {applied} SS1 distractor enhancements!")

if __name__ == '__main__':
    apply_ss1()
