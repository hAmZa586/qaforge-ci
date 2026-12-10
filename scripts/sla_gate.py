import csv, sys
f, p95_max, err_max = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
rows = list(csv.DictReader(open(f)))
t = sorted(int(r["elapsed"]) for r in rows)
p95 = t[int(len(t) * .95) - 1]
err = 100 * sum(r["success"] != "true" for r in rows) / len(rows)
print(f"samples={len(rows)} p95={p95}ms errors={err:.2f}%")
sys.exit(0 if p95 <= p95_max and err <= err_max else 1)
