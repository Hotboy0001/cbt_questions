import json
import math

def get_week_num(w):
    if isinstance(w, (int, float)): return float(w)
    s = str(w)
    if '-' in s: s = s.split('-')[0]
    try: return float(s)
    except: return 1.0

def hash_seed(seed_str):
    h = 2166136261
    for ch in seed_str:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return h / 4294967296.0

def create_prng(seed_str):
    s = 0
    for ch in seed_str:
        s = (31 * s + ord(ch)) & 0xFFFFFFFF
    if s == 0: s = 1337
    def next_float():
        nonlocal s
        s = (s + 0x6D2B79F5) & 0xFFFFFFFF
        t = ((s ^ (s >> 15)) * (1 | s)) & 0xFFFFFFFF
        t = (t + ((t ^ (t >> 7)) * (61 | t))) & 0xFFFFFFFF
        return (((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0)
    return next_float

def simulate(class_name, num_seeds=1000):
    bank = json.load(open(f'data/question_bank_{class_name.lower()}.json', encoding='utf-8'))
    total_selected = 0
    tier_counts = {'earliest': 0.0, 'middle': 0.0, 'latest': 0.0}
    
    for subject, qlist in bank.items():
        unique_weeks = sorted(list(set(get_week_num(q.get('source_week', 1)) for q in qlist)))
        n = len(unique_weeks)
        if n == 0: continue
        week_to_pos = {w: i + 1 for i, w in enumerate(unique_weeks)}
        
        week_weights = {}
        for w, pos in week_to_pos.items():
            w_wt = 1.15 - 0.30 * ((pos - 1) / (n - 1)) if n > 1 else 1.0
            week_weights[w] = w_wt
            
        week_shares = {}
        for w, pos in week_to_pos.items():
            a = (pos - 1) / n
            b = pos / n
            share_e = max(0.0, min(b, 1.0/3.0) - max(a, 0.0)) * n
            share_m = max(0.0, min(b, 2.0/3.0) - max(a, 1.0/3.0)) * n
            share_l = max(0.0, min(b, 1.0) - max(a, 2.0/3.0)) * n
            week_shares[w] = (share_e, share_m, share_l)
            
        for seed_idx in range(num_seeds):
            seed = f'SHIS/{class_name}/{seed_idx:04d}'
            prng = create_prng(f'SAMPLE_{seed}_{class_name}_TEST_{subject}')
            pool = []
            for q in qlist:
                w_val = get_week_num(q.get('source_week', 1))
                base_w = week_weights.get(w_val, 1.0)
                q_seed = f'{seed}_{class_name}_P1_{subject}_{q["id"]}'
                rnd = hash_seed(q_seed)
                final_w = base_w * (0.95 + rnd * 0.10)
                pool.append({'q': q, 'week': w_val, 'weight': final_w})
                
            selected = []
            week_counts = {}
            avail = pool.copy()
            target = 20
            while len(selected) < target and len(avail) > 0:
                candidates = [it for it in avail if week_counts.get(it['week'], 0) < 4]
                if len(selected) + len(candidates) < target:
                    candidates = avail.copy()
                total_w = sum(it['weight'] for it in candidates)
                if total_w <= 0: break
                r = prng() * total_w
                acc = 0
                chosen = None
                for it in candidates:
                    acc += it['weight']
                    if acc >= r:
                        chosen = it
                        break
                if not chosen: chosen = candidates[-1]
                selected.append(chosen)
                week_counts[chosen['week']] = week_counts.get(chosen['week'], 0) + 1
                avail = [it for it in avail if it['q']['id'] != chosen['q']['id']]
                
            for sel in selected:
                total_selected += 1
                se, sm, sl = week_shares[sel['week']]
                tier_counts['earliest'] += se
                tier_counts['middle'] += sm
                tier_counts['latest'] += sl
                
    pe = (tier_counts['earliest'] / total_selected) * 100
    pm = (tier_counts['middle'] / total_selected) * 100
    pl = (tier_counts['latest'] / total_selected) * 100
    print(f'{class_name} ({num_seeds} seeds/subject): Earliest={pe:.2f}%, Middle={pm:.2f}%, Latest={pl:.2f}%')
    return pe, pm, pl

if __name__ == '__main__':
    for c in ['SS1', 'SS2', 'SS3']:
        simulate(c, 1000)
