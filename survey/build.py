"""Builds the Google Apps Script (Code.gs) and a readable questionnaire (questionnaire.md)
from one specification, so the two cannot differ."""
import json
from urdu import UR, TITLE_UR, INTRO_UR, CONFIRM_UR, CHOICE_HELP_UR, PETROL_UR, ev_text_ur, choice_title_ur

design = json.load(open("design.json"))

TITLE = "Car buyers in Pakistan: your views on electric cars"
INTRO = (
    "Thank you for your interest. This survey is part of a PhD research project at the University of Palermo "
    "on how Pakistani households choose cars and what they think of electric cars.\n\n"
    "It takes about 12 minutes. It is anonymous: we do not ask for your name, phone number or e-mail. "
    "Taking part is voluntary and you can stop at any time. Answers are used only for academic research "
    "and published only as totals and averages."
)

LIKERT5 = ["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]

# Each page: (key, title, help, [questions]); question = dict(type, title, help, choices, required, ...)
pages = []

pages.append(("consent", None, None, [
    dict(type="mc", key="consent", title="Do you agree to take part?",
         help="I am 18 or older, I live in Pakistan, and I have read the information above.",
         choices=["Yes, I agree", "No"], nav={"No": "SUBMIT"}),
]))

pages.append(("screen", "About your household and cars", None, [
    dict(type="mc", key="screen", title="Which best describes you?",
         choices=["My household owns a car, and we plan to buy a car (new or used) in the next 3 years",
                  "My household owns a car, but we have no plan to buy another in the next 3 years",
                  "My household does not own a car, but we plan to buy one in the next 3 years",
                  "My household does not own a car and does not plan to buy one"],
         nav={"My household does not own a car and does not plan to buy one": "SUBMIT"}),
    dict(type="mc", key="decider", title="Who decides which car your household buys?",
         choices=["I decide", "I decide together with others", "Someone else decides, but I give my opinion",
                  "Someone else decides"]),
]))

pages.append(("car", "Your car and your travel", None, [
    dict(type="mc", key="car_now", title="Which car does your household use most?",
         choices=["Suzuki Alto", "Suzuki Cultus, Swift or WagonR", "Honda City or Civic", "Toyota Corolla or Yaris",
                  "SUV (e.g. Kia Sportage, Hyundai Tucson, Haval)", "Hybrid or electric car", "Other car",
                  "We have no car"]),
    dict(type="mc", key="car_newused", title="Was it bought new or used?",
         choices=["New", "Used", "We have no car"]),
    dict(type="mc", key="km_month", title="About how many kilometres is this car driven in a month?",
         choices=["Less than 500 km", "500 to 1,000 km", "1,000 to 1,500 km", "1,500 to 2,500 km",
                  "More than 2,500 km", "Don't know / no car"]),
    dict(type="mc", key="housing", title="Where is the car parked at night?",
         choices=["Garage or driveway of our own house", "On the street outside our house",
                  "Apartment building with a parking space", "Apartment building without a fixed parking space",
                  "Other / no car"]),
    dict(type="mc", key="home_charger", title="Could you install an electric-car charger (a wall socket is enough) where the car is parked at night?",
         choices=["Yes", "Probably", "Probably not", "No", "Don't know"]),
    dict(type="mc", key="budget", title="How much would your household spend on its next car?",
         choices=["Less than Rs 3 million", "Rs 3 to 4.5 million", "Rs 4.5 to 6 million", "Rs 6 to 8 million",
                  "Rs 8 to 12 million", "More than Rs 12 million", "Don't know"]),
    dict(type="mc", key="next_newused", title="Is your next car more likely to be new or used?",
         choices=["New", "Used", "Don't know"]),
]))

pages.append(("views", "Electric cars: what you know and think", None, [
    dict(type="mc", key="ev_aware", title="How well do you know electric cars (for example BYD, Kaiyi, MG, Jaecoo)?",
         choices=["I know them well", "I have heard of them", "I know almost nothing about them"]),
    dict(type="mc", key="ev_experience", title="Have you ever been in an electric car?",
         choices=["Yes, I have driven one", "Yes, as a passenger", "No"]),
    dict(type="mc", key="ev_known_owners", title="How many people you know personally own an electric car?",
         choices=["None", "1", "2 or 3", "4 or more"]),
    dict(type="mc", key="ev_consider", title="Would you consider an electric car as your household's next car?",
         choices=["Definitely yes", "Probably yes", "Not sure", "Probably not", "Definitely not"]),
    dict(type="grid", key="att", title="How much do you agree with these statements?",
         rows=["Electric cars are cheaper to run than petrol cars",
               "Electric cars are reliable in Pakistani conditions (heat, load-shedding, roads)",
               "There are enough charging stations where I travel",
               "I believe the driving range that sellers advertise for electric cars",
               "Electric cars are good for the environment and air quality",
               "Owning an electric car would make a good impression on others",
               "To show you are reading carefully, please choose 'Disagree' in this row",
               "Electric cars will lose a lot of value when resold"],
         cols=LIKERT5),
]))

pages.append(("others", "Other people's opinions", None, [
    dict(type="mc", key="k_talk", title="Before buying a car, how many people do you usually ask for advice?",
         choices=["Nobody", "1 or 2", "3 to 5", "6 to 10", "More than 10"]),
    dict(type="mc", key="theta", title="Imagine 10 friends or relatives who own cars. How many of them would need to own an electric car and be happy with it before you would seriously consider one?",
         choices=["None: I would consider one anyway", "1 or 2", "3 or 4", "5 or 6", "7 or 8", "9 or 10",
                  "I would not consider one even then"]),
    dict(type="mc", key="owner_weight", title="Whose advice about electric cars would count more for you?",
         choices=["A friend who owns an electric car, much more", "A friend who owns an electric car, a little more",
                  "Both the same",
                  "A friend who has only read or heard about electric cars, a little more",
                  "A friend who has only read or heard about electric cars, much more"]),
    dict(type="mc", key="neg_wom", title="If a friend told you their electric car uses much more electricity than advertised, what would happen to your interest?",
         choices=["I would lose interest completely", "I would be less interested", "No change",
                  "I would want to find out more before deciding"]),
    dict(type="mc", key="tolerance", title="Suppose you bought an electric car advertised with 400 km of range. How low could the real range be before you would regret buying it?",
         choices=["380 km (5% less)", "360 km (10% less)", "320 km (20% less)", "280 km (30% less)",
                  "240 km or less (40% or more less)", "I would not regret it at all"]),
]))

pages.append(("assign", "Choosing a car", None, [
    dict(type="mc", key="birth_half", title="In which month were you born?",
         help="This only decides which set of questions you see next.",
         choices=["January to June", "July to December"],
         nav={"January to June": "blockA", "July to December": "blockB"}),
]))

CHOICE_HELP = (
    "In the next 8 questions, imagine your household is buying a new car of this size now. "
    "Each question shows a petrol car and an electric car. Assume you drive about 1,000 km a month. "
    "Apart from what is listed, the two cars are the same size and comfort. The cars change from question to question, "
    "so please read each one."
)
PETROL = "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years"


def ev_text(p, r, c, w):
    charge = ("Charge at home overnight, about Rs 7,500 a month" if c == "home"
              else "Public charging stations only, about Rs 18,000 a month")
    return f"ELECTRIC CAR: Rs {p} million | Range {r} km | {charge} | Battery warranty {w} years"


CHOICES = ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"]
for blk in ["A", "B"]:
    qs = []
    for i, (p, r, c, w) in enumerate(design[blk], 1):
        qs.append(dict(type="mc", key=f"choice_{blk}{i}", title=f"Choice {i} of 8: which would you buy?", task=(i, p, r, c, w),
                       help=PETROL + "\n" + ev_text(p, r, c, w), choices=CHOICES))
    pages.append((f"block{blk}", "Choosing a car", CHOICE_HELP, qs))

pages.append(("policy", "What would help", None, [
    dict(type="cb", key="levers", title="Which of these would most increase the chance that you buy an electric car? Choose up to 3.",
         choices=["A government subsidy on the purchase price", "Help to install a charger at home",
                  "More public charging stations", "Cheaper public charging", "A longer battery warranty",
                  "Honest real-world range and electricity-use labels", "A chance to test-drive one",
                  "Good resale value / buy-back guarantee", "Nothing would"], max=3),
    dict(type="mc", key="subsidy_needed", title="How large a government subsidy would make you choose an electric car instead of a similar petrol car?",
         choices=["None: I would choose electric without a subsidy", "Rs 0.5 million", "Rs 1 million",
                  "Rs 1.5 million", "Rs 2 million", "More than Rs 2 million", "No subsidy would make me choose electric"]),
]))

pages.append(("about", "About you", "These questions help us check that the people who answer are similar to car buyers across Pakistan.", [
    dict(type="mc", key="gender", title="Gender", choices=["Man", "Woman", "Prefer not to say"]),
    dict(type="mc", key="age", title="Age", choices=["18 to 24", "25 to 34", "35 to 44", "45 to 54", "55 to 64", "65 or older"]),
    dict(type="list", key="city", title="Where do you live?",
         choices=["Karachi", "Lahore", "Islamabad / Rawalpindi", "Faisalabad", "Multan", "Peshawar", "Hyderabad",
                  "Quetta", "Gujranwala", "Sialkot", "Other city in Punjab", "Other city in Sindh",
                  "Other city in Khyber Pakhtunkhwa", "Other city in Balochistan", "Azad Kashmir / Gilgit-Baltistan",
                  "Village or rural area"]),
    dict(type="mc", key="income", title="Your household's total monthly income",
         choices=["Less than Rs 100,000", "Rs 100,000 to 200,000", "Rs 200,000 to 350,000", "Rs 350,000 to 500,000",
                  "Rs 500,000 to 1,000,000", "More than Rs 1,000,000", "Prefer not to say"]),
    dict(type="mc", key="education", title="Highest education",
         choices=["Matric or below", "Intermediate", "Bachelor's", "Master's or higher"]),
    dict(type="mc", key="hh_cars", title="How many cars does your household have?", choices=["0", "1", "2", "3 or more"]),
    dict(type="mc", key="source", title="Where did you find this survey?",
         choices=["Instagram", "WhatsApp group or message", "Facebook car group", "PakWheels", "Sent by a friend or relative",
                  "Other"]),
]))

CONFIRM = ("Thank you! Your answers have been recorded. If you know someone who decides on car purchases in their family, "
           "please share this survey with them.")



# ----------------------------------------------------------------- bilingual helpers
missing = set()


def ur(en):
    if en in UR:
        return UR[en]
    if en.replace(",", "").isdigit():
        return en
    missing.add(en)
    return en


def bi(en):
    """One-line bilingual text for answer options, grid rows and columns."""
    u = ur(en)
    return en if u == en else f"{en} — {u}"


def q_help(q):
    """Urdu question text first, then any explanation in English and Urdu."""
    if "task" in q:
        i, p, r, c, w = q["task"]
        return (choice_title_ur(i) + "\n\n" + PETROL + "\n" + PETROL_UR + "\n\n"
                + ev_text(p, r, c, w) + "\n" + ev_text_ur(p, r, c, w))
    h = ur(q["title"])
    if q.get("help"):
        h += "\n\n" + q["help"] + "\n" + ur(q["help"])
    return h


def page_help(title, help):
    h = ur(title)
    if help:
        h += "\n\n" + help + "\n" + (CHOICE_HELP_UR if help == CHOICE_HELP else ur(help))
    return h


DESCRIPTION = INTRO + "\n\n— — —\n\n" + TITLE_UR + "\n\n" + INTRO_UR
CONFIRM_BI = CONFIRM + "\n\n" + CONFIRM_UR
OPTIONAL = ("gender", "age", "city", "income", "education", "hh_cars", "source")


# ----------------------------------------------------------------- Apps Script
def js(s):
    return json.dumps(s, ensure_ascii=False)


L = []
w = L.append
w("/**")
w(" * Creates the bilingual (English and Urdu) Google Form")
w(" * 'Car buyers in Pakistan: your views on electric cars' and a linked Google Sheet for the responses.")
w(" * How to use: go to https://script.google.com, click New project, delete the sample code,")
w(" * paste this whole file, click Save, then Run (function createSurvey). Approve the")
w(" * permissions for your own account. The links to the form appear under Execution log.")
w(" * Generated from build.py and urdu.py; edit those rather than this file if you change questions.")
w(" */")
w("function createSurvey() {")
w(f"  var form = FormApp.create({js(TITLE)});")
w(f"  form.setDescription({js(DESCRIPTION)});")
w("  form.setCollectEmail(false);")
w("  form.setLimitOneResponsePerUser(false);  // no Google sign-in needed")
w("  form.setProgressBar(true);")
w("  form.setShowLinkToRespondAgain(false);")
w("  form.setAllowResponseEdits(false);")
w("  if (typeof form.setPublished === 'function') form.setPublished(true);  // newer Google Forms need publishing")
w(f"  form.setConfirmationMessage({js(CONFIRM_BI)});")
w("  var pb = {}, nav = [];")
w("  function mc(title, help, choices, required, navMap) {")
w("    var it = form.addMultipleChoiceItem().setTitle(title).setRequired(required);")
w("    if (help) it.setHelpText(help);")
w("    if (navMap) { nav.push([it, choices, navMap]); } else { it.setChoiceValues(choices); }")
w("    return it;")
w("  }")
for pi, (key, title, help, qs) in enumerate(pages):
    if pi > 0:
        w(f"  pb[{js(key)}] = form.addPageBreakItem().setTitle({js(title)}).setHelpText({js(page_help(title, help))});")
    for q in qs:
        req = "false" if q["key"] in OPTIONAL else "true"
        t, h = js(q["title"]), js(q_help(q))
        if q["type"] == "mc":
            ch = [bi(c) for c in q["choices"]]
            navs = {bi(k): v for k, v in q["nav"].items()} if q.get("nav") else None
            w(f"  mc({t}, {h}, {js(ch)}, {req}, {js(navs) if navs else 'null'});")
        elif q["type"] == "list":
            w(f"  form.addListItem().setTitle({t}).setHelpText({h}).setChoiceValues({js([bi(c) for c in q['choices']])}).setRequired({req});")
        elif q["type"] == "cb":
            w(f"  form.addCheckboxItem().setTitle({t}).setHelpText({h}).setChoiceValues({js([bi(c) for c in q['choices']])}).setRequired(true)"
              f".setValidation(FormApp.createCheckboxValidation().requireSelectAtMost({q['max']}).build());")
        elif q["type"] == "grid":
            w(f"  form.addGridItem().setTitle({t}).setHelpText({h}).setRows({js([bi(r) for r in q['rows']])}).setColumns({js([bi(c) for c in q['cols']])}).setRequired(true);")
w("  // After choice set A, skip set B and go straight to the policy questions.")
w("  pb['blockB'].setGoToPage(pb['policy']);")
w("  // Branching choices (set after all sections exist).")
w("  nav.forEach(function (n) {")
w("    var it = n[0], choices = n[1], map = n[2];")
w("    it.setChoices(choices.map(function (c) {")
w("      if (!(c in map)) return it.createChoice(c, FormApp.PageNavigationType.CONTINUE);")
w("      if (map[c] === 'SUBMIT') return it.createChoice(c, FormApp.PageNavigationType.SUBMIT);")
w("      return it.createChoice(c, pb[map[c]]);")
w("    }));")
w("  });")
w("  var ss = SpreadsheetApp.create('Responses - ' + form.getTitle());")
w("  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());")
w("  Logger.log('Edit the form:  ' + form.getEditUrl());")
w("  Logger.log('Share this link: ' + form.getPublishedUrl());")
w("  Logger.log('Responses sheet: ' + ss.getUrl());")
w("}")
open("Create_EV_Survey_Google_Form.gs", "w").write("\n".join(L) + "\n")
if missing:
    raise SystemExit("Missing Urdu for: " + repr(sorted(missing)))

# ----------------------------------------------------------------- readable bilingual version
M = []
w = M.append
labels = {"SUBMIT": "end of survey", "blockA": "go to choice set A", "blockB": "go to choice set B"}
n = 0
for key, title, help, qs in pages:
    if key == "blockA":
        n_before = n
    if key == "blockB":
        n = n_before
    if title:
        name = {"blockA": "Choosing a car: set A (born January to June)",
                "blockB": "Choosing a car: set B (born July to December)"}.get(key, title)
        w(f"\n## {name}\n\n{ur(title)}\n")
    if help and key != "blockB":
        w(f"{help}\n\n{CHOICE_HELP_UR if help == CHOICE_HELP else ur(help)}\n")
    for q in qs:
        n += 1
        opt = " (optional)" if q["key"] in OPTIONAL else ""
        w(f"**{n}. {q['title']}**{opt}\n")
        w(q_help(q).replace("\n", "\n\n") + "\n")
        if q["type"] == "grid":
            w("Scale: " + " / ".join(bi(c) for c in q["cols"]) + "\n")
            for r in q["rows"]:
                w(f"- {bi(r)}")
        else:
            for c in q["choices"]:
                extra = f" → {labels[q['nav'][c]]}" if q.get("nav") and c in q["nav"] else ""
                w(f"- {bi(c)}{extra}")
        w("")
w("\n*" + CONFIRM + "*\n\n*" + CONFIRM_UR + "*")
open("questionnaire_bilingual.md", "w").write("\n".join(M) + "\n")
print("ok; options per question are one line: English — Urdu")
