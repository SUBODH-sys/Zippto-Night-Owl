"""Local, rule-based answers over aggregate dashboard data only."""
import re
import pandas as pd
import streamlit as st


def money(x):
    return f"{'−' if x < 0 else ''}₹{abs(x):,.2f}"


def answer(question, data, defaults, root):
    daily, calendar, shares, rates = data
    city, band, week, group, store = defaults
    q = question.casefold().replace("-", " ")
    def has(pattern):
        return bool(re.search(r"\b(?:" + pattern + r")\b", q))

    # Reject unrecognised place names and qualifiers before falling back to sidebar totals.
    vocabulary = set("""
        a about across after all and are at average aov band basket before both by can
        change cities city cm compare contribution control cost costs customer customers
        data day daytime deliveries delivered delivery did do does during effect experiment
        fee fees first for forecast four free from give gmv gross group groups happen
        have help how hours i impact in increase is it kpi kpis last lift lose loss many
        margin market me median merchandise month my net next night nighttime number of
        on only order orders over people per performance please predict profit profitability
        profitable punctuality rate refund refunds repeat report revenue rider s sales scope
        selected share show size store stores summary tell that the there this time to today
        tomorrow too total treatment user users value versus volume vs waiver was week weeks
        were what when where which why will work worth year yesterday you more than get
        conversion cancelled discount buyers best worst highest lowest most least rank
    """.split())
    vocabulary.update(c.casefold() for c in daily.city_clean.unique())
    tokens = set(re.findall(r"[a-z]+[0-9]*", q))
    unknown = {word for word in tokens - vocabulary if not re.fullmatch(r"s[a-z]{3}\d{2}", word)}
    if unknown:
        return ("I couldn't match these terms: " + ", ".join(sorted(unknown)) +
                ". Try a suggested question or choose a city in the sidebar.", "Scope clarification")
    if has(r"weeks?\s*\d+\s*(?:and|to|or|,|\s)\s*\d+|weeks\s*\d+"):
        return "Select one week from 1 to 8 or ask for all weeks.", "Week clarification"
    if has("control") and has("free delivery|treatment"):
        return "Choose one group at a time, or ask ‘Did free delivery work?’ for the full trial.", "Group clarification"
    specific = any(has(re.escape(c.casefold())) for c in daily.city_clean.unique()) or has(
        r"s[a-z]{3}\d{2}|week\s*\d+|control|treatment group")
    if has("forecast|predict|next four weeks|next 4 weeks"):
        if specific or has("day|daytime|store|city|gmv|margin|aov|revenue|profit|free delivery"):
            return "Only the four-week forecast for night orders across all cities is available.", "Forecast scope"
        forecast = pd.read_csv(root / "outputs/bonus/04_night_forecast.csv")
        return (f"**{forecast.baseline_orders.sum():,} night deliveries** across four weeks, "
                f"or {forecast.baseline_orders.iloc[0]:,} per week. The latest week had the lowest "
                "backtest error. This assumes unchanged fees and capacity.",
                "Network forecast only · 23 Nov–20 Dec 2026 · 04_night_forecast.csv")
    if has("night users|night customers") and has("day|daytime"):
        if specific:
            return "The daytime comparison covers all customers across all eight weeks.", "Study scope"
        r = pd.read_csv(root / "outputs/bonus/02_daytime_comparisons.csv").set_index("comparison").loc["After launch"]
        return (f"Night users averaged **{r.night_mean:.3f}** daytime orders versus **{r.other_mean:.3f}** "
                f"for other customers (p = {r.p_value:.3f}). No clear difference. Customers chose whether to order at night.",
                "Full eight weeks · all registered customers · 02_daytime_comparisons.csv")
    if has("experiment|waiver|lift|treatment effect") or (has("free delivery") and has("work|help|profitable|worth|increase|impact|effect|vs|versus")):
        if specific:
            return "The experiment readout covers all cities and all eight weeks together.", "Trial scope"
        effects = pd.read_csv(root / "outputs/experiment/06_treatment_effects.csv").set_index("metric")
        freq = effects.loc["Night orders per assigned user"]
        cm = effects.loc["CM before fixed per assigned user"]
        return (f"Free delivery increased orders per assigned customer by **{freq.relative_lift_pct:.2f}%**. "
                f"Contribution before shared costs fell by **{money(-cm.absolute_effect)}** per assigned customer "
                f"(95% CI for the loss {money(-cm.ci_95_upper)}–{money(-cm.ci_95_lower)}).",
                "Full randomised night trial · all filters excluded · 06_treatment_effects.csv")

    cities = [c for c in daily.city_clean.unique() if has(re.escape(c.casefold()))]
    stores = re.findall(r"\bs[a-z]{3}\d{2}\b", q)
    weeks = re.findall(r"\bweek\s*(\d+)\b", q)
    if has("users|customers|people|buyers") and not has("repeat"):
        return "I can report repeat rate, but I cannot count unique customers from these aggregate files.", "Customer counts unavailable"
    if has("forecast|predict|future|yesterday|today|tomorrow|last month|last year"):
        return "Use a launch week from 1 to 8 or ask for the four-week forecast.", "Date outside sample"
    if has("store") and not stores and not has("all stores|store costs?"):
        return "Use a store code such as SBEN01 from the sidebar.", "Store clarification"
    if len(cities)>1 or len(stores)>1 or len(weeks)>1 or has("compare|vs|versus|rank|highest|lowest|best|worst|most|least"):
        return "Please ask about one city, store or week at a time. Use the Operations benchmark for rankings.", "Scope clarification"
    if has("all cities") or cities:
        city, store = (cities[0] if cities else "All Cities"), "All stores"
    if stores:
        store = stores[0].upper()
        found = daily.loc[daily.store_id == store, "city_clean"]
        if found.empty or (cities and found.iloc[0] != city):
            return "Check the store code and city in the sidebar.", "Unknown store or mismatched city"
        city = found.iloc[0]
    if has("all stores"):
        store = "All stores"
    if has("all hours|both bands"):
        band = "All hours"
    elif has("night|nighttime") and has("day|daytime"):
        return "Please choose Day, Night or All hours.", "Scope clarification"
    elif has("night|nighttime"):
        band = "Night"
    elif has("day|daytime"):
        band = "Day"
    if weeks:
        if weeks[0] not in list("12345678"):
            return "Historical weeks run from 1 to 8. Ask for the four-week forecast for future demand.", "Week outside sample"
        week = int(weeks[0])
    elif has("all weeks"):
        week = None
    if has("all groups"):
        group = None
    elif has("control"):
        group = "control"
    elif has("free delivery|treatment"):
        group = "free_delivery"

    scope = " · ".join([city, store, band, f"Week {week}" if week else "All weeks",
                        group.replace("_", " ") if group else "All groups"])
    if has("refund|net gmv|revenue|median|per user|per customer|conversion|discount|rider|cancelled|yesterday|today|tomorrow"):
        return "That measure is outside this chat. Try delivered orders, gross GMV, AOV, margin, repeat rate or on-time delivery.", "Supported metrics"
    for key, val in [("city_clean",city),("store_id",store),("experiment_week",week)]:
        if val not in (None, "All Cities", "All stores"):
            daily = daily[daily[key] == val]
            calendar = calendar[calendar[key] == val]
    if group:
        daily = daily[daily.experiment_group == group]
    if band != "All hours":
        daily = daily[daily.hour_band == band]
    n = daily.order_count.sum()
    if not n:
        return "No delivered orders match this selection.", scope
    fixed = 0 if band == "Day" else calendar.night_store_cost.sum() * (shares[group] if group else 1)
    contribution = daily.cm_before_fixed.sum() - fixed
    gmv = daily.gmv.sum()
    facts = []
    overview = has("summary|overview|performance|kpis")
    if overview or has("volume|number of orders|order count") or (has("how many") and has("orders|deliveries")):
        facts.append(f"Delivered orders **{n:,}**")
    if overview or has("gmv|gross merchandise value"):
        facts.append(f"GMV **{money(gmv)}**")
    if overview or has("aov|average order value|basket size"):
        facts.append(f"Average order value **{money(gmv/n)}**")
    if overview or has("margin|contribution|profit|profitable|profitability|loss|lose|cm"):
        facts.append(f"Contribution **{money(contribution/n)} per order** and **{money(contribution)} total**, including {money(fixed)} in night store costs.")
        if group and fixed:
            facts.append("Shared costs are allocated by assignment share. Ask about the experiment for incremental effects.")
    if overview or has("repeat|repeat rate"):
        rate = rates.loc[(rates.city_clean == (city if store == "All stores" else "All Cities"))
                         & (rates.store_id == store) & (rates.hour_band == band)
                         & (rates.experiment_week == (week or 0))
                         & (rates.experiment_group == (group or "All groups")), "repeat_rate"].item()
        facts.append(f"Repeat rate **{rate:.2%}** among customers in this selection.")
    if overview or has("on time|punctuality"):
        facts.append(f"On-time delivery **{daily.on_time.sum()/n:.2%}**")
    if not facts and has("orders"):
        facts.append(f"Delivered orders **{n:,}**")
    if not facts:
        return "Try ‘Show a summary for Mumbai’ or ‘What was the night margin in week 4?’", "Question outside supported patterns"
    return "\n\n".join(facts), scope + " · Dashboard aggregates"


def show_chat(data, defaults, root):
    st.subheader("Ask the Data")
    st.caption("Local, rule-based answers. Each question starts from the sidebar. Name a city, store code, hour band, week or group to override it. Trial and bonus answers always use the full network.")
    history = st.session_state.setdefault("owl_history", [])
    selected = None
    prompts = ["Show my KPI summary", "What was Bengaluru’s night margin?", "Did free delivery work?",
               "Do night users order more during the day?", "Forecast the next four weeks"]
    for col, prompt in zip(st.columns([1,1,1]), prompts[:3]):
        if col.button(prompt, width="stretch"):
            selected = prompt
    for col, prompt in zip(st.columns(2), prompts[3:]):
        if col.button(prompt, width="stretch"):
            selected = prompt
    if st.button("Clear chat"):
        history.clear()
    messages = st.container()
    typed = st.chat_input("Ask about orders, GMV, AOV, margin, repeat rate or on-time delivery", max_chars=240)
    question = typed or selected
    if question:
        reply, source = answer(question, data, defaults, root)
        history.append((question, reply, source))
        del history[:-10]
    with messages:
        for text, reply, source in history:
            st.chat_message("user").text(text)
            with st.chat_message("assistant", avatar="🦉"):
                st.markdown(reply)
                st.caption(source)

