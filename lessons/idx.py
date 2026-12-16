import json,sys
lang=sys.argv[1]; L=json.load(open(f"{lang}.json"))
for x in L[int(sys.argv[2])-1:int(sys.argv[3])]: print(x["n"], x["topic"], "|", "; ".join(v["t"] for v in x["v"]))
