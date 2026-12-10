import csv, io, json
from datetime import date, datetime
from pathlib import Path
from flask import Flask, Response, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = "replace-this-secret-key"
DATA_FILE = Path(__file__).with_name("expenses.json")
CATEGORIES = ["food", "transport", "bills", "shopping", "entertainment", "health", "other"]
KEYWORDS = {
 "food":["lunch","dinner","breakfast","swiggy","zomato","cafe","coffee","restaurant","grocery","snack"],
 "transport":["uber","ola","taxi","bus","metro","fuel","petrol","train","auto"],
 "bills":["rent","electricity","wifi","internet","phone","recharge","water","gas"],
 "shopping":["amazon","flipkart","clothes","shoes","myntra"],
 "entertainment":["movie","netflix","spotify","game","concert"],
 "health":["medicine","doctor","pharmacy","gym","hospital"]
}

def empty_data():
 return {"expenses":[],"budget":{"total":None,"categories":{}},"next_id":1}

def load_data():
 if not DATA_FILE.exists(): return empty_data()
 try:
  with DATA_FILE.open(encoding="utf-8") as f: d=json.load(f)
  d.setdefault("expenses",[]); d.setdefault("budget",{"total":None,"categories":{}})
  d["budget"].setdefault("total",None); d["budget"].setdefault("categories",{})
  d.setdefault("next_id",max([e.get("id",0) for e in d["expenses"]] or [0])+1)
  return d
 except (OSError,json.JSONDecodeError): return empty_data()

def save_data(d):
 with DATA_FILE.open("w",encoding="utf-8") as f: json.dump(d,f,indent=2)

def guess_category(note):
 n=note.lower()
 for cat, words in KEYWORDS.items():
  if any(w in n for w in words): return cat
 return "other"

@app.route("/")
def index():
 d=load_data(); month=request.args.get("month") or date.today().strftime("%Y-%m")
 selected=request.args.get("category","")
 month_items=[e for e in d["expenses"] if e.get("date","")[:7]==month]
 expenses=[e for e in month_items if not selected or e.get("category")==selected]
 expenses.sort(key=lambda e:(e.get("date",""),e.get("id",0)),reverse=True)
 total=sum(float(e["amount"]) for e in month_items)
 cats={}
 for e in month_items: cats[e["category"]]=cats.get(e["category"],0)+float(e["amount"])
 b=d["budget"]; limit=b.get("total")
 remaining=float(limit)-total if limit else None
 cat_status=[]
 for c, lim in b.get("categories",{}).items():
  spent=cats.get(c,0); pct=spent/float(lim)*100 if lim else 0
  cat_status.append(dict(category=c,limit=float(lim),spent=spent,percent=min(pct,100),warning=pct>=80,exceeded=spent>float(lim)))
 return render_template("index.html",expenses=expenses,month=month,selected=selected,categories=CATEGORIES,
  total=total,total_budget=limit,remaining=remaining,budget_percent=min(total/float(limit)*100,100) if limit else 0,
  budget_warning=bool(limit and total/float(limit)>=80),budget_exceeded=bool(limit and total>float(limit)),
  category_totals=cats,cat_status=cat_status)

@app.route("/add",methods=["POST"])
def add():
 d=load_data()
 try:
  amount=float(request.form.get("amount",""))
  if amount<=0: raise ValueError
  dt=request.form.get("date") or date.today().isoformat()
  datetime.strptime(dt,"%Y-%m-%d")
 except ValueError:
  flash("Enter a valid positive amount and date.","error"); return redirect(url_for("index"))
 note=request.form.get("note","").strip()
 cat=request.form.get("category","auto").lower()
 if cat=="auto": cat=guess_category(note)
 if cat not in CATEGORIES: cat="other"
 e={"id":d["next_id"],"date":dt,"amount":round(amount,2),"category":cat,"note":note}
 d["expenses"].append(e); d["next_id"]+=1; save_data(d)
 flash("Expense added successfully.","success")
 return redirect(url_for("index",month=dt[:7]))

@app.route("/delete/<int:eid>",methods=["POST"])
def delete(eid):
 d=load_data(); before=len(d["expenses"])
 d["expenses"]=[e for e in d["expenses"] if e.get("id")!=eid]
 if len(d["expenses"])==before: flash("Expense not found.","error")
 else: save_data(d); flash("Expense deleted.","success")
 return redirect(url_for("index"))

@app.route("/budget",methods=["POST"])
def budget():
 d=load_data()
 try:
  amount=float(request.form.get("amount",""))
  if amount<=0: raise ValueError
 except ValueError:
  flash("Enter a budget greater than zero.","error"); return redirect(url_for("index"))
 kind=request.form.get("budget_type","total"); cat=request.form.get("category","").lower()
 if kind=="category" and cat in CATEGORIES:
  d["budget"]["categories"][cat]=round(amount,2); flash(cat.title()+" budget saved.","success")
 else:
  d["budget"]["total"]=round(amount,2); flash("Monthly budget saved.","success")
 save_data(d); return redirect(url_for("index"))

@app.route("/export/<kind>")
def export(kind):
 d=load_data(); month=request.args.get("month","")
 items=[e for e in d["expenses"] if not month or e.get("date","")[:7]==month]
 if kind=="csv":
  out=io.StringIO(); w=csv.DictWriter(out,fieldnames=["id","date","amount","category","note"])
  w.writeheader(); w.writerows(items)
  return Response(out.getvalue(),mimetype="text/csv",headers={"Content-Disposition":"attachment; filename=expenses.csv"})
 if kind=="json":
  return Response(json.dumps(items,indent=2),mimetype="application/json",headers={"Content-Disposition":"attachment; filename=expenses.json"})
 flash("Unsupported export format.","error"); return redirect(url_for("index"))

if __name__=="__main__":
 app.run(debug=True)
