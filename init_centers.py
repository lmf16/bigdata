# 从 data.csv 中取第 1, 101, 201, 301 行作为初始质心
lines = [l.strip() for l in open("data.csv") if l.strip()]
idx = [0, 100, 200, 300]

with open("init_centers.txt", "w") as f:
    for i in idx:
        f.write(lines[i] + "\n")

print("初始质心生成完毕：init_centers.txt")
print(open("init_centers.txt").read())