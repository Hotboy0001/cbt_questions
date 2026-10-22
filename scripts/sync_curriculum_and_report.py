import json

def sync():
    with open('data/curriculum.json', 'r', encoding='utf-8') as f:
        curr = json.load(f)
    with open('data/extraction_report.json', 'r', encoding='utf-8') as f:
        rep = json.load(f)

    # 1. Clean status_note in curriculum.json
    for r in curr:
        if r['class'] == 'SS2' and r['subject'] == 'English Language' and r['week_number'] == 13:
            r['status_note'] = 'Closing week'
            r['has_teachable_content'] = False
        elif r['class'] == 'SS2' and r['subject'] == 'General Mathematics' and r['week_number'] == 1:
            r['status_note'] = 'Revision-only week (Revision of Previous Work)'
            r['has_teachable_content'] = False
        elif r['class'] == 'SS2' and r['subject'] == 'Chemistry' and r['week_number'] == 12:
            r['status_note'] = 'Examination week'
            r['has_teachable_content'] = False

    # 2. Fix extraction_report.json
    fixes = [
        ('SS2', 'English Language', 'Week 13', 'Closing week'),
        ('SS2', 'General Mathematics', 'Week 1', 'Revision-only week (Revision of Previous Work)'),
        ('SS2', 'Chemistry', 'Week 12', 'Examination week')
    ]

    for cl, subj, wk, reason in fixes:
        subj_entry = rep['subjects'][subj][cl]
        match_tw = None
        for tw in subj_entry['teaching_weeks']:
            if tw['week'] == wk:
                match_tw = tw
                break
        if match_tw:
            subj_entry['teaching_weeks'].remove(match_tw)
            subj_entry['teaching_weeks_count'] -= 1
            subj_entry['excluded_weeks_count'] += 1
            subj_entry['excluded_weeks'].append({
                'week': match_tw['week'],
                'topic': match_tw['topic'],
                'reason': reason
            })
            print(f"Moved {cl} {subj} {wk} to excluded_weeks in extraction_report.")

    # 3. Recalculate summary totals
    total_teaching = sum(s[c]['teaching_weeks_count'] for s in rep['subjects'].values() for c in ['SS1', 'SS2', 'SS3'])
    total_excluded = sum(s[c]['excluded_weeks_count'] for s in rep['subjects'].values() for c in ['SS1', 'SS2', 'SS3'])
    total_weeks = total_teaching + total_excluded

    rep['overall_summary']['total_weeks_extracted'] = total_weeks
    rep['overall_summary']['total_teaching_weeks'] = total_teaching
    rep['overall_summary']['total_excluded_weeks'] = total_excluded

    print(f"Report Summary: Total={total_weeks}, Teaching={total_teaching}, Excluded={total_excluded}")

    # Check that counts now match curriculum.json perfectly
    mismatches = 0
    for c in ['SS1', 'SS2', 'SS3']:
        for s in rep['subjects']:
            t_curr = sum(1 for r in curr if r['class']==c and r['subject']==s and r['has_teachable_content'])
            t_rep = rep['subjects'][s][c]['teaching_weeks_count']
            if t_curr != t_rep:
                print(f"MISMATCH STILL: {c} {s} (curr={t_curr}, rep={t_rep})")
                mismatches += 1

    if mismatches == 0:
        print("ALL 51 SUBJECT SCHEMES MATCH PERFECTLY BETWEEN CURRICULUM AND EXTRACTION REPORT!")

    with open('data/curriculum.json', 'w', encoding='utf-8') as f:
        json.dump(curr, f, indent=2)
    with open('data/extraction_report.json', 'w', encoding='utf-8') as f:
        json.dump(rep, f, indent=2)
    with open('js/curriculum.js', 'w', encoding='utf-8') as f:
        f.write("/**\n * Master Extracted Nigerian Curriculum Dataset (NERDC Scheme of Work)\n")
        f.write(" * Scope: First Term for SS1, SS2, SS3 across 17 Approved Academic Subjects\n")
        f.write(f" * Total Records: {len(curr)}\n */\n")
        f.write("window.CBT_CURRICULUM = ")
        json.dump(curr, f, indent=2)
        f.write(";\n")
    print("Files saved successfully.")

if __name__ == '__main__':
    sync()
