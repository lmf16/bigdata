#!/usr/bin/env python3
import math
from collections import defaultdict

url_freq = defaultdict(int)
user_items = defaultdict(dict)   # ip -> {url: log1p(cnt)}
item_users = defaultdict(set)    # url -> {ip}

# 修复：NASA日志含非UTF-8字节，忽略非法字节
with open("mr_result.txt", encoding="utf-8", errors="ignore") as f:
    for line in f:
        if "\t" not in line:
            continue
        k, v = line.rstrip("\n").split("\t", 1)
        if k.startswith("url:"):
            try:
                url_freq[k[4:]] += int(v)
            except ValueError:
                pass
        elif k.startswith("pair:"):
            rest = k[5:]
            if "|" not in rest:
                continue
            ip, url = rest.split("|", 1)
            try:
                cnt = int(v)
            except ValueError:
                continue
            # 改进1：对数压缩，抑制高频刷量/爬虫IP
            user_items[ip][url] = math.log1p(cnt)
            item_users[url].add(ip)

# 选择访问量最高的一个页面作为示例目标
top_url = sorted(url_freq.items(), key=lambda x: -x[1])[0][0]
print("目标页面:", top_url, "访问次数:", url_freq[top_url])

def weighted_cosine_recommend(target, topn=10):
    target_vec = {}
    for ip, items in user_items.items():
        if target in items:
            target_vec[ip] = items[target]

    if not target_vec:
        return []

    norm_t = math.sqrt(sum(v * v for v in target_vec.values()))

    candidate_ips = defaultdict(dict)
    for ip in target_vec:
        for url, score in user_items[ip].items():
            if url != target:
                candidate_ips[url][ip] = score

    scores = []
    for cand, ips_scores in candidate_ips.items():
        dot = sum(target_vec[ip] * s for ip, s in ips_scores.items())
        norm_c = math.sqrt(sum(user_items[ip][cand] ** 2 for ip in item_users[cand]))
        if norm_t * norm_c == 0:
            continue
        sim = dot / (norm_t * norm_c)
        scores.append((cand, sim))

    scores.sort(key=lambda x: -x[1])
    return scores[:topn]

recs = weighted_cosine_recommend(top_url)

with open("recommend_result.txt", "w", encoding="utf-8") as f:
    f.write(f"目标页面: {top_url}\n")
    for url, sim in recs:
        line = f"{top_url} -> {url}\t相似度={sim:.4f}\t页面总访问={url_freq[url]}"
        print(line)
        f.write(line + "\n")