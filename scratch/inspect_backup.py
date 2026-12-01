import json

with open('backup_leemingyu_past_exam_english_deleted_20261130.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f'Total records in backup: {len(data)}')
for d in data:
    print(f"{d['id']} | {d['univ']} | {d['exam_year']} | {d['subject_type']} | my_score: {d['my_score']} | eng_score: {d.get('eng_score')} | memo: {d.get('memo')}")
