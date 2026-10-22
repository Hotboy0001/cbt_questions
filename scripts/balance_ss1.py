"""
High-quality, curriculum-accurate distractor enhancements for 75 SS1 questions.
Ensures correct option is NOT uniquely longest, while preserving:
- Correct answer validity
- Distractor plausibility & falsity
- Grammatical parallelism
- No all/none of the above
"""
import json

ss1_replacements = {
    # Physics (2)
    "Q_SS1_PHY_001": ("B", "Instantaneous linear velocity of a displaced particle"),
    "Q_SS1_PHY_005": ("B", "Standard metric vernier calipers with dual reading scales"),
    
    # Literature in English (2)
    "Q_SS1_LIT_001": ("A", "A systematic empirical compilation of physical and chemical laboratory experiments"),
    "Q_SS1_LIT_003": ("B", "Promoting speculative financial trading techniques and high-yield commercial profit margins"),

    # CRS (8)
    "Q_SS1_CRS_001": ("C", "Creating magnificent architectural limestone structures and ceremonial golden monuments"),
    "Q_SS1_CRS_004": ("A", "Accumulating personal physical wealth and commanding powerful imperial military divisions"),
    "Q_SS1_CRS_007": ("B", "The ceremonial coronation of secular monarchs and traditional royal tribal dynastic rulers"),
    "Q_SS1_CRS_008": ("A", "Because He constructs magnificent architectural stone synagogues across Jerusalem and Galilee"),
    "Q_SS1_CRS_009": ("A", "Immediately acquire boundless material wealth and political dominion across all secular kingdoms"),
    "Q_SS1_CRS_010": ("D", "Feast of Dedication (Hanukkah temple celebration)"),
    "Q_SS1_CRS_011": ("C", "He miraculously fed five thousand hungry men with five barley loaves and two dried fish"),
    "Q_SS1_CRS_013": ("A", "A political insurgent inciting armed rebellions against occupying Roman imperial legions"),

    # Citizenship and Heritage Studies (10)
    "Q_SS1_CHS_001": ("A", "A temporary commercial residency visa issued strictly for transnational trading enterprises"),
    "Q_SS1_CHS_003": ("C", "Purchasing expensive freehold residential real estate properties within a foreign municipality"),
    "Q_SS1_CHS_005": ("A", "The statutory executive prerogative of state governors to dissolve municipal councils"),
    "Q_SS1_CHS_008": ("B", "Absolute entitlement to overthrow sitting judicial officers without formal constitutional due process"),
    "Q_SS1_CHS_010": ("A", "Total exemption from remitting personal income taxes or municipal service sanitation levies"),
    "Q_SS1_CHS_012": ("A", "Right to embark on compulsory industrial strikes across private enterprise hospitals"),
    "Q_SS1_CHS_013": ("B", "Unrestricted unilateral enforcement of personal religious directives upon all citizens"),
    "Q_SS1_CHS_015": ("A", "Enforcing arbitrary military decrees without reference to established statutory legal codes"),
    "Q_SS1_CHS_018": ("D", "Compulsory nationwide registration in state-sponsored competitive physical athletics programs"),
    "Q_SS1_CHS_022": ("B", "The complete elimination of all traditional cultural heritage customs and languages across schools"),

    # Government (9)
    "Q_SS1_GOV_001": ("C", "The specialized scientific study of biological systems and planetary physical atmospheric cycles"),
    "Q_SS1_GOV_003": ("B", "A temporary commercial treaty established strictly for bilateral trading across international maritime ports"),
    "Q_SS1_GOV_005": ("A", "A large commercial shipping vessel transporting exported agricultural cash crops overseas"),
    "Q_SS1_GOV_007": ("C", "The arbitrary personal decree of an appointed colonial resident commanding local paramilitary outposts"),
    "Q_SS1_GOV_009": ("B", "Authorizing private commercial corporate cartels to unilaterally regulate judicial disputes"),
    "Q_SS1_GOV_012": ("A", "Enforcing mandatory conscription into private foreign security companies operating across national borders"),
    "Q_SS1_GOV_014": ("D", "The personal executive decrees issued by the hereditary president of a commercial bank"),
    "Q_SS1_GOV_016": ("A", "Appointing commercial advertising consultants to manage the public relations campaigns of retail brand stores"),
    "Q_SS1_GOV_018": ("C", "Unilateral suspension of constitutional fundamental human rights during peaceful civilian elections"),

    # Geography (7)
    "Q_SS1_GEO_001": ("A", "The mathematical study of abstract algebraic equations, differential calculus, and Euclidean geometric proofs"),
    "Q_SS1_GEO_003": ("C", "Measuring subatomic particle interactions inside high-energy nuclear particle accelerators"),
    "Q_SS1_GEO_005": ("A", "The astronomical mechanics governing planetary orbits around distant cosmic star systems"),
    "Q_SS1_GEO_007": ("B", "A perfectly cylindrical terrestrial body with identical vertical and horizontal circumferences"),
    "Q_SS1_GEO_010": ("A", "The rapid rotation of subterranean tectonic magma chambers beneath volcanic mountain chains"),
    "Q_SS1_GEO_012": ("B", "The total absence of atmospheric moisture across equatorial maritime tropical zones"),
    "Q_SS1_GEO_014": ("C", "Equal duration of day and night across polar ice caps during winter solstice cycles"),

    # Economics (5)
    "Q_SS1_ECO_001": ("B", "The commercial management science of maximizing monetary bookkeeping revenue in retail banking"),
    "Q_SS1_ECO_003": ("A", "The total explicit financial cash disbursement incurred during the industrial production cycle"),
    "Q_SS1_ECO_005": ("A", "The infinite abundance of all material raw goods across every national territory"),
    "Q_SS1_ECO_008": ("B", "A statutory commercial contract requiring equal division of corporate venture capital shares"),
    "Q_SS1_ECO_011": ("C", "Arbitrary fiscal decrees dictated exclusively by foreign international monetary institutions"),

    # Financial Accounting (6)
    "Q_SS1_ACC_001": ("A", "The routine legal drafting, reviewing, and certifying of corporate constitutional charters"),
    "Q_SS1_ACC_004": ("A", "Industrial engineering mechanics maintaining automated textile manufacturing plant assembly lines"),
    "Q_SS1_ACC_006": ("A", "Perform standard double-entry balancing of general ledger control accounts at monthly billing cutoffs"),
    "Q_SS1_ACC_007": ("A", "Chartered Institute of Bankers of Nigeria (CIBN - Bankers Hall)"),
    "Q_SS1_ACC_008": ("B", "Standard certified statutory source receipts and verified bank credit vouchers"),
    "Q_SS1_ACC_009": ("B", "Every corporate business transaction must be replicated identically in two commercial bank branch accounts"),

    # Commerce (7)
    "Q_SS1_COM_001": ("B", "The primary extraction of mineral petroleum and timber from subterranean geological reserves"),
    "Q_SS1_COM_003": ("B", "Direct personal salesmanship and door-to-door canvassing"),
    "Q_SS1_COM_005": ("A", "Electronic point-of-sale card terminals and digital online payment merchant gateways"),
    "Q_SS1_COM_006": ("B", "The surplus circulation of standardized sovereign precious metallic bullion coins"),
    "Q_SS1_COM_009": ("C", "Participating in recreational sports competitions organized between neighborhood social clubs"),
    "Q_SS1_COM_011": ("A", "Primary extractive agricultural forestry harvesting and oceanic fishing occupations"),
    "Q_SS1_COM_013": ("C", "Are formally packaged and stocked inside registered commercial customs bonded warehouses"),

    # Marketing (9)
    "Q_SS1_MKT_001": ("B", "Strictly the aggressive personal door-to-door canvassing and retail distribution of manufactured factory wares"),
    "Q_SS1_MKT_002": ("B", "Selling includes comprehensive industrial design engineering while marketing focuses solely on billboard advertising"),
    "Q_SS1_MKT_005": ("A", "It promotes systematic commercial hoarding of essential domestic food commodities during periods of market inflation"),
    "Q_SS1_MKT_006": ("D", "Statutorily prevents rival domestic enterprises from registering brand trademarks with the regulatory registry"),
    "Q_SS1_MKT_011": ("B", "Consumers inherently prioritize eco-friendly organic biodegradable merchandise regardless of promotional advertising"),
    "Q_SS1_MKT_012": ("D", "Commercial Barter Trading Framework"),
    "Q_SS1_MKT_015": ("C", "High-priced durable specialty merchandise"),
    "Q_SS1_MKT_021": ("D", "Management theorist Peter F. Drucker"),
    "Q_SS1_MKT_023": ("A", "Requires mandatory administrative price controls across all retail consumer merchandise"),

    # Digital Technologies (10)
    "Q_SS1_DIG_001": ("A", "Transmits analog frequency-modulated radio telemetry broadcast signals across ultra-high military bands"),
    "Q_SS1_DIG_003": ("A", "Compulsory replacement of delicate thermionic internal switches following each mathematical computation cycle"),
    "Q_SS1_DIG_006": ("A", "Very large-scale integrated silicon microprocessor chips"),
    "Q_SS1_DIG_013": ("D", "The continuous electric current flowing through twisted copper electrical network transmission lines"),
    "Q_SS1_DIG_014": ("C", "Uninterruptible Power Supply Unit (UPS backup device)"),
    "Q_SS1_DIG_016": ("B", "Dedicated high-definition surround sound synthesizer expansion card"),
    "Q_SS1_DIG_017": ("A", "The molded polymer protective exterior desktop chassis containing cooling fan mechanisms"),
    "Q_SS1_DIG_018": ("D", "Synchronous analog firmware and asynchronous optical software"),
    "Q_SS1_DIG_020": ("B", "Automatically calculate complicated commercial financial balance sheets and audit profit statements"),
    "Q_SS1_DIG_021": ("A", "A specialized application package designed exclusively for browsing hyperlinked World Wide Web pages")
}

def apply_ss1():
    with open('data/question_bank_ss1.json', 'r', encoding='utf-8') as f:
        bank = json.load(f)
    
    applied = 0
    for subj, qlist in bank.items():
        for q in qlist:
            qid = q['id']
            if qid in ss1_replacements:
                opt_key, new_text = ss1_replacements[qid]
                assert opt_key in q['options'], f"Invalid key {opt_key} for {qid}"
                assert opt_key != q['correct_option'], f"Target key {opt_key} is the correct option in {qid}!"
                q['options'][opt_key] = new_text
                applied += 1
                
    with open('data/question_bank_ss1.json', 'w', encoding='utf-8') as f:
        json.dump(bank, f, indent=2, ensure_ascii=False)
    
    print(f"Applied {applied} distractor enhancements to SS1.")

if __name__ == '__main__':
    apply_ss1()
