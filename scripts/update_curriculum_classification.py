import json

def update_curriculum():
    print("=== UPDATING CURRICULUM CLASSIFICATION ===")
    
    with open('data/curriculum.json', 'r', encoding='utf-8') as f:
        curr = json.load(f)
        
    with open('data/extraction_report.json', 'r', encoding='utf-8') as f:
        report = json.load(f)

    # 1. List of items to reclassify from teachable to non-teachable (excluded)
    # (class, subject, week_number/week_display, reason)
    to_exclude = [
        ('SS2', 'Digital Technologies', 1, 'Revision-only week (Review of SS1 work)'),
        ('SS3', 'English Language', 2, 'Revision-only week (Revision of Intonation Patterns)'),
        ('SS3', 'General Mathematics', 1, 'Welcome test and revision-only week (Review of Difficult SS2 Topics)'),
        ('SS3', 'Citizenship and Heritage Studies', 1, 'Revision-only week (Review of Citizenship Concepts)'),
        ('SS3', 'Digital Technologies', 1, 'Revision-only week (Review of SS2 Work)'),
        ('SS3', 'Chemistry', 5, 'Midterm Examination week'),
        ('SS3', 'Chemistry', 8, 'Revision-only week (Revision of Organic Chemistry)'),
        ('SS3', 'Chemistry', 9, 'Revision-only week (Revision of Inorganic Chemistry)'),
        ('SS3', 'Chemistry', 10, 'Revision-only week (Revision of Physical Chemistry)'),
        ('SS3', 'Literature in English', 12, 'Revision-only week'),
        ('SS3', 'Marketing', 5, 'Midterm Examination week'),
        ('SS3', 'Marketing', 13, 'Examination week'),
        ('SS3', 'Marketing', 14, 'Closing week'),
        ('SS3', 'Economics', 5, 'Midterm Examination week'),
        ('SS3', 'Economics', 13, 'Examination week'),
        ('SS3', 'Economics', 14, 'Closing week')
    ]
    
    # 2. Mixed rows to update (clean topic and subtopics, keep teachable)
    mixed_updates = [
        {
            'class': 'SS3',
            'subject': 'Government',
            'week_display': 'Weeks 1–2',
            'main_topic': 'Military Rule in Nigeria',
            'subtopics': [
                'Discuss reasons for military intervention',
                'Explain the roles of government structure under military rule',
                'Describe the performance of military administration',
                'Identify ways military coups can be avoided'
            ],
            'status_note': 'Teachable (Military Rule in Nigeria; Resumption Test excluded)'
        },
        {
            'class': 'SS3',
            'subject': 'Literature in English',
            'week_display': 'Week 1',
            'main_topic': "Introduction to William Shakespeare's Antony and Cleopatra",
            'subtopics': [
                "Relate Shakespeare's background to Antony and Cleopatra",
                "Discuss the play's historical and thematic background"
            ],
            'status_note': "Teachable (Shakespeare's Antony and Cleopatra background; generic revision excluded)"
        }
    ]

    # Apply changes to curriculum.json
    changed_curr_count = 0
    for r in curr:
        c = r['class']
        s = r['subject']
        wn = r.get('week_number')
        wd = r.get('week_display')
        
        # Check if in to_exclude
        for exc_cls, exc_subj, exc_wn, reason in to_exclude:
            if c == exc_cls and s == exc_subj and wn == exc_wn:
                r['has_teachable_content'] = False
                r['status_note'] = reason
                changed_curr_count += 1
                print(f"Reclassified to EXCLUDED: {c} {s} Week {wn} ({r.get('main_topic').replace(chr(10), ' ')}) -> {reason}")
                
        # Check if in mixed_updates
        for mu in mixed_updates:
            if c == mu['class'] and s == mu['subject'] and wd == mu['week_display']:
                r['main_topic'] = mu['main_topic']
                r['subtopics'] = mu['subtopics']
                r['status_note'] = mu['status_note']
                r['has_teachable_content'] = True
                changed_curr_count += 1
                print(f"Updated MIXED ROW: {c} {s} {wd} -> Topic: {mu['main_topic']}")

    print(f"\nTotal curriculum records modified: {changed_curr_count} (expected 18: 16 reclassified + 2 mixed updated)")

    # Restore overwritten weeks in extraction_report if needed
    gov_tw = report['subjects']['Government']['SS3']['teaching_weeks']
    for tw in gov_tw:
        if tw['week'] == 'Week 10':
            tw['topic'] = "International Organisation: Organisation of African Unity (OAU) / African Union (AU)"
            tw['subtopics_count'] = 4
        elif tw['week'] == 'Week 11':
            tw['topic'] = "International Organisation: Commonwealth"
            tw['subtopics_count'] = 6
    lit_tw = report['subjects']['Literature in English']['SS3']['teaching_weeks']
    for tw in lit_tw:
        if tw['week'] == 'Week 11':
            tw['topic'] = "Principles of Answering Context and\nLiterature Questions"
            tw['subtopics_count'] = 2

    # Mixed updates in extraction_report with exact matching
    for mu in mixed_updates:
        subj_entry = report['subjects'][mu['subject']][mu['class']]
        for tw in subj_entry['teaching_weeks']:
            if tw['week'] == mu['week_display']:
                tw['topic'] = mu['main_topic']
                tw['subtopics_count'] = len(mu['subtopics'])
                print(f"Extraction Report: Updated mixed row for {mu['class']} {mu['subject']} {tw['week']}")

    # Update overall summary
    total_teaching = sum(s[c]['teaching_weeks_count'] for s in report['subjects'].values() for c in ['SS1', 'SS2', 'SS3'])
    total_excluded = sum(s[c]['excluded_weeks_count'] for s in report['subjects'].values() for c in ['SS1', 'SS2', 'SS3'])
    total_weeks = total_teaching + total_excluded

    report['overall_summary']['total_weeks_extracted'] = total_weeks
    report['overall_summary']['total_teaching_weeks'] = total_teaching
    report['overall_summary']['total_excluded_weeks'] = total_excluded

    print(f"\nUpdated overall_summary: Total={total_weeks}, Teaching={total_teaching}, Excluded={total_excluded}")

    # Save data/curriculum.json
    with open('data/curriculum.json', 'w', encoding='utf-8') as f:
        json.dump(curr, f, indent=2)
    print("Saved data/curriculum.json")

    # Save data/extraction_report.json
    with open('data/extraction_report.json', 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2)
    print("Saved data/extraction_report.json")

    # Save js/curriculum.js
    with open('js/curriculum.js', 'w', encoding='utf-8') as f:
        f.write("/**\n * Master Extracted Nigerian Curriculum Dataset (NERDC Scheme of Work)\n")
        f.write(" * Scope: First Term for SS1, SS2, SS3 across 17 Approved Academic Subjects\n")
        f.write(f" * Total Records: {len(curr)}\n */\n")
        f.write("window.CBT_CURRICULUM = ")
        json.dump(curr, f, indent=2)
        f.write(";\n")
    print("Saved js/curriculum.js")

if __name__ == '__main__':
    update_curriculum()
