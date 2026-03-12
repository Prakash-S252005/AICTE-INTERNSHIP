from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "your_secret_key"

# ---------------- EV PREDICTION ----------------
def predict_ev(state, year):
    state_multiplier = {
        "Tamil Nadu": 1.2,
        "Karnataka": 1.1,
        "Maharashtra": 1.3,
        "Kerala": 0.9,
        "Delhi": 1.0
    }

    base_evs = 1000
    growth_per_year = 150
    multiplier = state_multiplier.get(state, 1.0)

    total = int((base_evs + growth_per_year * (year - 2025)) * multiplier)
    return total


# ---------------- EV WASTE CALCULATION ----------------
def predict_waste(total_evs):
    """
    Assumptions (can be explained in report):
    - Each EV generates 0.2 tons of waste
    - 40% reused
    - 35% recycled
    - 25% disposed
    """

    total_waste = total_evs * 0.2
    reused = total_waste * 0.40
    recycled = total_waste * 0.35
    disposed = total_waste * 0.25

    return round(total_waste, 2), round(reused, 2), round(recycled, 2), round(disposed, 2)


# ---------------- LOGIN PAGE ----------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        session["state"] = request.form.get("state")
        session["year"] = int(request.form.get("year"))
        return redirect(url_for("dashboard"))
    return render_template("index.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    state = session.get("state")
    year = session.get("year")

    if not state or not year:
        return redirect(url_for("index"))

    total_evs = predict_ev(state, year)
    prev_total_evs = predict_ev(state, year - 1)

    growth_percent = round(((total_evs - prev_total_evs) / prev_total_evs) * 100, 2)

    total_waste, reused, recycled, disposed = predict_waste(total_evs)

    return render_template(
        "dashboard.html",
        state=state,
        year=year,
        total_evs=total_evs,
        total_waste=total_waste,
        reused=reused,
        recycled=recycled,
        disposed=disposed,
        growth_percent=growth_percent
    )


if __name__ == "__main__":
    app.run(debug=True)
