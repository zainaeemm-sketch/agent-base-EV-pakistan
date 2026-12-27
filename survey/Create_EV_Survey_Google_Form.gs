/**
 * Creates the Google Form 'Car buyers in Pakistan: your views on electric cars'
 * and a linked Google Sheet for the responses.
 * How to use: go to https://script.google.com, click New project, delete the sample code,
 * paste this whole file, click Save, then Run (function createSurvey). Approve the
 * permissions for your own account. The links to the form appear under Execution log.
 * Generated from build.py; edit build.py rather than this file if you change questions.
 */
function createSurvey() {
  var form = FormApp.create("Car buyers in Pakistan: your views on electric cars");
  form.setDescription("Thank you for your interest. This survey is part of a PhD research project at the University of Palermo on how Pakistani households choose cars and what they think of electric cars.\n\nIt takes about 12 minutes. It is anonymous: we do not ask for your name, phone number or e-mail. Taking part is voluntary and you can stop at any time. Answers are used only for academic research and published only as totals and averages.\n\nQuestions? Contact Zain Naeem, University of Palermo: [your e-mail].");
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);  // no Google sign-in needed
  form.setProgressBar(true);
  form.setShowLinkToRespondAgain(false);
  form.setAllowResponseEdits(false);
  form.setConfirmationMessage("Thank you! Your answers have been recorded. If you know someone who decides on car purchases in their family, please share this survey with them.");
  var pb = {}, nav = [];
  function mc(title, help, choices, required, navMap) {
    var it = form.addMultipleChoiceItem().setTitle(title).setRequired(required);
    if (help) it.setHelpText(help);
    if (navMap) { nav.push([it, choices, navMap]); } else { it.setChoiceValues(choices); }
    return it;
  }
  mc("Do you agree to take part?", "I am 18 or older, I live in Pakistan, and I have read the information above.", ["Yes, I agree", "No"], true, {"No": "SUBMIT"});
  pb["screen"] = form.addPageBreakItem().setTitle("About your household and cars");
  mc("Which best describes you?", "", ["My household owns a car, and we plan to buy a car (new or used) in the next 3 years", "My household owns a car, but we have no plan to buy another in the next 3 years", "My household does not own a car, but we plan to buy one in the next 3 years", "My household does not own a car and does not plan to buy one"], true, {"My household does not own a car and does not plan to buy one": "SUBMIT"});
  mc("Who decides which car your household buys?", "", ["I decide", "I decide together with others", "Someone else decides, but I give my opinion", "Someone else decides"], true, null);
  pb["car"] = form.addPageBreakItem().setTitle("Your car and your travel");
  mc("Which car does your household use most?", "", ["Suzuki Alto", "Suzuki Cultus, Swift or WagonR", "Honda City or Civic", "Toyota Corolla or Yaris", "SUV (e.g. Kia Sportage, Hyundai Tucson, Haval)", "Hybrid or electric car", "Other car", "We have no car"], true, null);
  mc("Was it bought new or used?", "", ["New", "Used", "We have no car"], true, null);
  mc("About how many kilometres is this car driven in a month?", "", ["Less than 500 km", "500 to 1,000 km", "1,000 to 1,500 km", "1,500 to 2,500 km", "More than 2,500 km", "Don't know / no car"], true, null);
  mc("Where is the car parked at night?", "", ["Garage or driveway of our own house", "On the street outside our house", "Apartment building with a parking space", "Apartment building without a fixed parking space", "Other / no car"], true, null);
  mc("Could you install an electric-car charger (a wall socket is enough) where the car is parked at night?", "", ["Yes", "Probably", "Probably not", "No", "Don't know"], true, null);
  mc("How much would your household spend on its next car?", "", ["Less than Rs 3 million", "Rs 3 to 4.5 million", "Rs 4.5 to 6 million", "Rs 6 to 8 million", "Rs 8 to 12 million", "More than Rs 12 million", "Don't know"], true, null);
  mc("Is your next car more likely to be new or used?", "", ["New", "Used", "Don't know"], true, null);
  pb["views"] = form.addPageBreakItem().setTitle("Electric cars: what you know and think");
  mc("How well do you know electric cars (for example BYD, Kaiyi, MG, Jaecoo)?", "", ["I know them well", "I have heard of them", "I know almost nothing about them"], true, null);
  mc("Have you ever been in an electric car?", "", ["Yes, I have driven one", "Yes, as a passenger", "No"], true, null);
  mc("How many people you know personally own an electric car?", "", ["None", "1", "2 or 3", "4 or more"], true, null);
  mc("Would you consider an electric car as your household's next car?", "", ["Definitely yes", "Probably yes", "Not sure", "Probably not", "Definitely not"], true, null);
  form.addGridItem().setTitle("How much do you agree with these statements?").setRows(["Electric cars are cheaper to run than petrol cars", "Electric cars are reliable in Pakistani conditions (heat, load-shedding, roads)", "There are enough charging stations where I travel", "I believe the driving range that sellers advertise for electric cars", "Electric cars are good for the environment and air quality", "Owning an electric car would make a good impression on others", "To show you are reading carefully, please choose 'Disagree' in this row", "Electric cars will lose a lot of value when resold"]).setColumns(["Strongly disagree", "Disagree", "Neutral", "Agree", "Strongly agree"]).setRequired(true);
  pb["others"] = form.addPageBreakItem().setTitle("Other people's opinions");
  mc("Before buying a car, how many people do you usually ask for advice?", "", ["Nobody", "1 or 2", "3 to 5", "6 to 10", "More than 10"], true, null);
  mc("Imagine 10 friends or relatives who own cars. How many of them would need to own an electric car and be happy with it before you would seriously consider one?", "", ["None: I would consider one anyway", "1 or 2", "3 or 4", "5 or 6", "7 or 8", "9 or 10", "I would not consider one even then"], true, null);
  mc("Whose advice about electric cars would count more for you?", "", ["A friend who owns an electric car, much more", "A friend who owns an electric car, a little more", "Both the same", "A friend who has only read or heard about electric cars, a little more", "A friend who has only read or heard about electric cars, much more"], true, null);
  mc("If a friend told you their electric car uses much more electricity than advertised, what would happen to your interest?", "", ["I would lose interest completely", "I would be less interested", "No change", "I would want to find out more before deciding"], true, null);
  mc("Suppose you bought an electric car advertised with 400 km of range. How low could the real range be before you would regret buying it?", "", ["380 km (5% less)", "360 km (10% less)", "320 km (20% less)", "280 km (30% less)", "240 km or less (40% or more less)", "I would not regret it at all"], true, null);
  pb["assign"] = form.addPageBreakItem().setTitle("Choosing a car");
  mc("In which month were you born?", "This only decides which set of questions you see next.", ["January to June", "July to December"], true, {"January to June": "blockA", "July to December": "blockB"});
  pb["blockA"] = form.addPageBreakItem().setTitle("Choosing a car").setHelpText("In the next 8 questions, imagine your household is buying a new car of this size now. Each question shows a petrol car and an electric car. Assume you drive about 1,000 km a month. Apart from what is listed, the two cars are the same size and comfort. The cars change from question to question, so please read each one.");
  mc("Choice 1 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 4.5 million | Range 350 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 2 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 6.5 million | Range 350 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 3 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 5.5 million | Range 250 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 4 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 5.5 million | Range 250 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 5 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 4.5 million | Range 450 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 6 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 4.5 million | Range 250 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 7 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 6.5 million | Range 450 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 8 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 5.5 million | Range 350 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  pb["blockB"] = form.addPageBreakItem().setTitle("Choosing a car").setHelpText("In the next 8 questions, imagine your household is buying a new car of this size now. Each question shows a petrol car and an electric car. Assume you drive about 1,000 km a month. Apart from what is listed, the two cars are the same size and comfort. The cars change from question to question, so please read each one.");
  mc("Choice 1 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 6.5 million | Range 250 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 2 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 4.5 million | Range 450 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 3 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 5.5 million | Range 450 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 4 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 6.5 million | Range 250 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 5 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 5.5 million | Range 350 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 3 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 6 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 4.5 million | Range 350 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 7 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 5.5 million | Range 450 km | Charge at home overnight, about Rs 7,500 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  mc("Choice 8 of 8: which would you buy?", "PETROL CAR: Rs 4.1 million | Range 600 km | Fuel about Rs 19,000 a month | Refuel at any petrol pump | Warranty 3 years\nELECTRIC CAR: Rs 6.5 million | Range 450 km | Public charging stations only, about Rs 18,000 a month | Battery warranty 8 years", ["Petrol car", "Electric car", "Neither: I would keep my current car or buy a used one"], true, null);
  pb["policy"] = form.addPageBreakItem().setTitle("What would help");
  form.addCheckboxItem().setTitle("Which of these would most increase the chance that you buy an electric car? Choose up to 3.").setChoiceValues(["A government subsidy on the purchase price", "Help to install a charger at home", "More public charging stations", "Cheaper public charging", "A longer battery warranty", "Honest real-world range and electricity-use labels", "A chance to test-drive one", "Good resale value / buy-back guarantee", "Nothing would"]).setRequired(true).setValidation(FormApp.createCheckboxValidation().requireSelectAtMost(3).build());
  mc("How large a government subsidy would make you choose an electric car instead of a similar petrol car?", "", ["None: I would choose electric without a subsidy", "Rs 0.5 million", "Rs 1 million", "Rs 1.5 million", "Rs 2 million", "More than Rs 2 million", "No subsidy would make me choose electric"], true, null);
  pb["about"] = form.addPageBreakItem().setTitle("About you").setHelpText("These questions help us check that the people who answer are similar to car buyers across Pakistan.");
  mc("Gender", "", ["Man", "Woman", "Prefer not to say"], false, null);
  mc("Age", "", ["18 to 24", "25 to 34", "35 to 44", "45 to 54", "55 to 64", "65 or older"], false, null);
  form.addListItem().setTitle("Where do you live?").setChoiceValues(["Karachi", "Lahore", "Islamabad / Rawalpindi", "Faisalabad", "Multan", "Peshawar", "Hyderabad", "Quetta", "Gujranwala", "Sialkot", "Other city in Punjab", "Other city in Sindh", "Other city in Khyber Pakhtunkhwa", "Other city in Balochistan", "Azad Kashmir / Gilgit-Baltistan", "Village or rural area"]).setRequired(false);
  mc("Your household's total monthly income", "", ["Less than Rs 100,000", "Rs 100,000 to 200,000", "Rs 200,000 to 350,000", "Rs 350,000 to 500,000", "Rs 500,000 to 1,000,000", "More than Rs 1,000,000", "Prefer not to say"], false, null);
  mc("Highest education", "", ["Matric or below", "Intermediate", "Bachelor's", "Master's or higher"], false, null);
  mc("How many cars does your household have?", "", ["0", "1", "2", "3 or more"], false, null);
  mc("Where did you find this survey?", "", ["Instagram", "WhatsApp group or message", "Facebook car group", "PakWheels", "Sent by a friend or relative", "Other"], false, null);
  // After block A, skip block B and go straight to the policy questions.
  pb['blockB'].setGoToPage(pb['policy']);
  // Branching choices (set after all sections exist).
  nav.forEach(function (n) {
    var it = n[0], choices = n[1], map = n[2];
    it.setChoices(choices.map(function (c) {
      if (!(c in map)) return it.createChoice(c, FormApp.PageNavigationType.CONTINUE);
      if (map[c] === 'SUBMIT') return it.createChoice(c, FormApp.PageNavigationType.SUBMIT);
      return it.createChoice(c, pb[map[c]]);
    }));
  });
  var ss = SpreadsheetApp.create('Responses - ' + form.getTitle());
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  Logger.log('Edit the form:  ' + form.getEditUrl());
  Logger.log('Share this link: ' + form.getPublishedUrl());
  Logger.log('Responses sheet: ' + ss.getUrl());
}
