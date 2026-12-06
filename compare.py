def load_result(path):
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                x, y, label = line.split(',')
                rows.append((float(x), float(y), int(label)))
    rows.sort(key=lambda r: (r[0], r[1])) # 按坐标排序消除文件输出顺序影响
    return rows

local = load_result("local_result.txt")
parallel = load_result("parallel_result.txt")

print(f"本地条数: {len(local)}, 并行条数: {len(parallel)}")
if len(local) != len(parallel):
    print("❌ 条数不一致！")
    exit(1)

mismatches = 0
for i, (a, b) in enumerate(zip(local, parallel)):
    if a != b:
        mismatches += 1
        if mismatches <= 5:
            print(f"不一致: 本地 {a} vs 并行 {b}")

if mismatches == 0:
    print("✅ 完美！单机版和并行版结果完全一致！")
else:
    print(f"❌ 发现 {mismatches} 条不一致。")