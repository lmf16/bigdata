import random

# 固定随机种子，保证每次生成的数据完全一样
random.seed(42)

with open("data.csv", "w") as f:
    for _ in range(400):
        # 在四个中心点附近生成数据
        cx, cy = random.choice([(1,1), (1,10), (10,1), (10,10)])
        x = cx + random.gauss(0, 0.8)
        y = cy + random.gauss(0, 0.8)
        f.write(f"{x:.6f},{y:.6f}\n")

print("数据生成完毕：data.csv")