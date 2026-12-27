# -*- coding: utf-8 -*-
"""Urdu translations, keyed by the exact English text used in build.py.
Amounts use lakh/crore, as Pakistani readers expect; they equal the English amounts."""

TITLE_UR = "پاکستان میں گاڑی خریدنے والے: الیکٹرک گاڑیوں کے بارے میں آپ کی رائے"

INTRO_UR = (
    "آپ کی دلچسپی کا شکریہ۔ یہ سروے یونیورسٹی آف پالیرمو (اٹلی) میں پی ایچ ڈی تحقیق کا حصہ ہے، جس کا موضوع یہ ہے کہ "
    "پاکستانی گھرانے گاڑی کیسے منتخب کرتے ہیں اور الیکٹرک گاڑیوں کے بارے میں کیا سوچتے ہیں۔\n\n"
    "اس میں تقریباً 12 منٹ لگتے ہیں۔ یہ سروے گمنام ہے: ہم آپ کا نام، فون نمبر یا ای میل نہیں پوچھتے۔ "
    "حصہ لینا آپ کی مرضی پر ہے اور آپ کسی بھی وقت چھوڑ سکتے ہیں۔ جوابات صرف تعلیمی تحقیق کے لیے استعمال ہوں گے "
    "اور صرف مجموعی اعداد و شمار کی صورت میں شائع ہوں گے۔\n\n"
    "سوالات کے لیے رابطہ: زین نعیم، یونیورسٹی آف پالیرمو: [your e-mail]"
)

CONFIRM_UR = ("شکریہ! آپ کے جوابات محفوظ ہو گئے ہیں۔ اگر آپ کسی ایسے شخص کو جانتے ہیں جو اپنے گھر میں گاڑی خریدنے کا "
              "فیصلہ کرتا ہے، تو براہِ کرم یہ سروے اس کے ساتھ شیئر کریں۔")

CHOICE_HELP_UR = (
    "اگلے 8 سوالات میں فرض کریں کہ آپ کا گھرانہ ابھی اس سائز کی نئی گاڑی خرید رہا ہے۔ ہر سوال میں ایک پیٹرول گاڑی اور "
    "ایک الیکٹرک گاڑی دکھائی گئی ہے۔ فرض کریں آپ مہینے میں تقریباً 1,000 کلومیٹر گاڑی چلاتے ہیں۔ جو باتیں لکھی ہیں ان کے "
    "علاوہ دونوں گاڑیاں سائز اور آرام میں ایک جیسی ہیں۔ ہر سوال میں گاڑیاں بدلتی ہیں، اس لیے ہر سوال غور سے پڑھیں۔"
)

PETROL_UR = "پیٹرول گاڑی: 41 لاکھ روپے | رینج 600 کلومیٹر | پیٹرول تقریباً 19,000 روپے ماہانہ | کسی بھی پیٹرول پمپ سے | وارنٹی 3 سال"


def ev_text_ur(p, r, c, w):
    lakh = int(round(p * 10))
    charge = ("گھر پر رات بھر چارجنگ، تقریباً 7,500 روپے ماہانہ" if c == "home"
              else "صرف پبلک چارجنگ اسٹیشن، تقریباً 18,000 روپے ماہانہ")
    return f"الیکٹرک گاڑی: {lakh} لاکھ روپے | رینج {r} کلومیٹر | {charge} | بیٹری وارنٹی {w} سال"


def choice_title_ur(i):
    return f"انتخاب {i} از 8: آپ کون سی گاڑی خریدیں گے؟"


UR = {
    # section titles and help
    "About your household and cars": "آپ کا گھرانہ اور گاڑیاں",
    "Your car and your travel": "آپ کی گاڑی اور سفر",
    "Electric cars: what you know and think": "الیکٹرک گاڑیاں: آپ کیا جانتے اور سوچتے ہیں",
    "Other people's opinions": "دوسروں کی رائے",
    "Choosing a car": "گاڑی کا انتخاب",
    "What would help": "کس چیز سے مدد ملے گی",
    "About you": "آپ کے بارے میں",
    "These questions help us check that the people who answer are similar to car buyers across Pakistan.":
        "ان سوالات سے ہم دیکھ سکتے ہیں کہ جواب دینے والے پورے پاکستان کے گاڑی خریداروں سے کتنے ملتے جلتے ہیں۔",
    # consent
    "Do you agree to take part?": "کیا آپ اس سروے میں حصہ لینے پر رضامند ہیں؟",
    "I am 18 or older, I live in Pakistan, and I have read the information above.":
        "میری عمر 18 سال یا اس سے زیادہ ہے، میں پاکستان میں رہتا/رہتی ہوں، اور میں نے اوپر دی گئی معلومات پڑھ لی ہیں۔",
    "Yes, I agree": "جی ہاں، میں رضامند ہوں",
    "No": "نہیں",
    # screening
    "Which best describes you?": "آپ کی صورتحال کو کون سا جواب بہترین بیان کرتا ہے؟",
    "My household owns a car, and we plan to buy a car (new or used) in the next 3 years":
        "ہمارے گھر میں گاڑی ہے، اور ہم اگلے 3 سال میں گاڑی (نئی یا استعمال شدہ) خریدنے کا ارادہ رکھتے ہیں",
    "My household owns a car, but we have no plan to buy another in the next 3 years":
        "ہمارے گھر میں گاڑی ہے، لیکن اگلے 3 سال میں دوسری گاڑی خریدنے کا ارادہ نہیں",
    "My household does not own a car, but we plan to buy one in the next 3 years":
        "ہمارے گھر میں گاڑی نہیں ہے، لیکن ہم اگلے 3 سال میں گاڑی خریدنے کا ارادہ رکھتے ہیں",
    "My household does not own a car and does not plan to buy one":
        "ہمارے گھر میں گاڑی نہیں ہے اور خریدنے کا ارادہ بھی نہیں",
    "Who decides which car your household buys?": "آپ کے گھر میں کون سی گاڑی خریدنی ہے، یہ فیصلہ کون کرتا ہے؟",
    "I decide": "میں فیصلہ کرتا/کرتی ہوں",
    "I decide together with others": "میں دوسروں کے ساتھ مل کر فیصلہ کرتا/کرتی ہوں",
    "Someone else decides, but I give my opinion": "کوئی اور فیصلہ کرتا ہے، لیکن میں اپنی رائے دیتا/دیتی ہوں",
    "Someone else decides": "کوئی اور فیصلہ کرتا ہے",
    # car and travel
    "Which car does your household use most?": "آپ کا گھرانہ سب سے زیادہ کون سی گاڑی استعمال کرتا ہے؟",
    "Suzuki Alto": "سوزوکی آلٹو",
    "Suzuki Cultus, Swift or WagonR": "سوزوکی کلٹس، سوئفٹ یا ویگن آر",
    "Honda City or Civic": "ہونڈا سٹی یا سوک",
    "Toyota Corolla or Yaris": "ٹویوٹا کرولا یا یارس",
    "SUV (e.g. Kia Sportage, Hyundai Tucson, Haval)": "ایس یو وی (مثلاً کیا اسپورٹیج، ہنڈائی ٹوسان، ہوال)",
    "Hybrid or electric car": "ہائبرڈ یا الیکٹرک گاڑی",
    "Other car": "کوئی اور گاڑی",
    "We have no car": "ہمارے پاس گاڑی نہیں",
    "Was it bought new or used?": "یہ گاڑی نئی خریدی گئی تھی یا استعمال شدہ؟",
    "New": "نئی",
    "Used": "استعمال شدہ",
    "About how many kilometres is this car driven in a month?": "یہ گاڑی ایک مہینے میں تقریباً کتنے کلومیٹر چلتی ہے؟",
    "Less than 500 km": "500 کلومیٹر سے کم",
    "500 to 1,000 km": "500 سے 1,000 کلومیٹر",
    "1,000 to 1,500 km": "1,000 سے 1,500 کلومیٹر",
    "1,500 to 2,500 km": "1,500 سے 2,500 کلومیٹر",
    "More than 2,500 km": "2,500 کلومیٹر سے زیادہ",
    "Don't know / no car": "معلوم نہیں / گاڑی نہیں",
    "Where is the car parked at night?": "رات کو گاڑی کہاں کھڑی کی جاتی ہے؟",
    "Garage or driveway of our own house": "اپنے گھر کے گیراج یا پورچ میں",
    "On the street outside our house": "گھر کے باہر گلی میں",
    "Apartment building with a parking space": "اپارٹمنٹ بلڈنگ میں اپنی پارکنگ کی جگہ پر",
    "Apartment building without a fixed parking space": "اپارٹمنٹ بلڈنگ میں، مگر پارکنگ کی مقررہ جگہ نہیں",
    "Other / no car": "کوئی اور جگہ / گاڑی نہیں",
    "Could you install an electric-car charger (a wall socket is enough) where the car is parked at night?":
        "جہاں رات کو گاڑی کھڑی ہوتی ہے، کیا وہاں الیکٹرک گاڑی کا چارجر لگ سکتا ہے؟ (دیوار کا ساکٹ بھی کافی ہے)",
    "Yes": "جی ہاں",
    "Probably": "شاید ہاں",
    "Probably not": "شاید نہیں",
    "Don't know": "معلوم نہیں",
    "How much would your household spend on its next car?": "آپ کا گھرانہ اگلی گاڑی پر کتنی رقم خرچ کرے گا؟",
    "Less than Rs 3 million": "30 لاکھ روپے سے کم",
    "Rs 3 to 4.5 million": "30 سے 45 لاکھ روپے",
    "Rs 4.5 to 6 million": "45 سے 60 لاکھ روپے",
    "Rs 6 to 8 million": "60 سے 80 لاکھ روپے",
    "Rs 8 to 12 million": "80 لاکھ سے 1 کروڑ 20 لاکھ روپے",
    "More than Rs 12 million": "1 کروڑ 20 لاکھ روپے سے زیادہ",
    "Is your next car more likely to be new or used?": "آپ کی اگلی گاڑی کے نئی ہونے کا امکان زیادہ ہے یا استعمال شدہ ہونے کا؟",
    # EV views
    "How well do you know electric cars (for example BYD, Kaiyi, MG, Jaecoo)?":
        "آپ الیکٹرک گاڑیوں (مثلاً BYD، Kaiyi، MG، Jaecoo) کے بارے میں کتنا جانتے ہیں؟",
    "I know them well": "اچھی طرح جانتا/جانتی ہوں",
    "I have heard of them": "ان کے بارے میں سنا ہے",
    "I know almost nothing about them": "تقریباً کچھ نہیں جانتا/جانتی",
    "Have you ever been in an electric car?": "کیا آپ کبھی الیکٹرک گاڑی میں بیٹھے ہیں؟",
    "Yes, I have driven one": "جی ہاں، خود چلائی ہے",
    "Yes, as a passenger": "جی ہاں، مسافر کے طور پر",
    "How many people you know personally own an electric car?":
        "آپ کے ذاتی جاننے والوں میں سے کتنے لوگوں کے پاس الیکٹرک گاڑی ہے؟",
    "None": "کوئی نہیں",
    "2 or 3": "2 یا 3",
    "4 or more": "4 یا زیادہ",
    "Would you consider an electric car as your household's next car?":
        "کیا آپ اپنے گھرانے کی اگلی گاڑی کے طور پر الیکٹرک گاڑی لینے پر غور کریں گے؟",
    "Definitely yes": "یقیناً ہاں",
    "Probably yes": "شاید ہاں",
    "Not sure": "یقین نہیں",
    "Definitely not": "یقیناً نہیں",
    "How much do you agree with these statements?": "آپ ان باتوں سے کس حد تک متفق ہیں؟",
    "Electric cars are cheaper to run than petrol cars": "الیکٹرک گاڑی چلانا پیٹرول گاڑی سے سستا ہے",
    "Electric cars are reliable in Pakistani conditions (heat, load-shedding, roads)":
        "الیکٹرک گاڑیاں پاکستانی حالات (گرمی، لوڈ شیڈنگ، سڑکیں) میں قابلِ بھروسہ ہیں",
    "There are enough charging stations where I travel": "جہاں میں سفر کرتا/کرتی ہوں وہاں کافی چارجنگ اسٹیشن موجود ہیں",
    "I believe the driving range that sellers advertise for electric cars":
        "مجھے کمپنیوں کی بتائی گئی رینج (ایک چارج میں طے ہونے والا فاصلہ) پر یقین ہے",
    "Electric cars are good for the environment and air quality": "الیکٹرک گاڑیاں ماحول اور ہوا کے معیار کے لیے اچھی ہیں",
    "Owning an electric car would make a good impression on others": "الیکٹرک گاڑی رکھنے سے دوسروں پر اچھا تاثر پڑے گا",
    "To show you are reading carefully, please choose 'Disagree' in this row":
        "یہ دکھانے کے لیے کہ آپ غور سے پڑھ رہے ہیں، اس قطار میں 'متفق نہیں' منتخب کریں",
    "Electric cars will lose a lot of value when resold": "الیکٹرک گاڑی دوبارہ بیچنے پر بہت کم قیمت ملے گی",
    "Strongly disagree": "بالکل متفق نہیں",
    "Disagree": "متفق نہیں",
    "Neutral": "غیر جانبدار",
    "Agree": "متفق",
    "Strongly agree": "مکمل متفق",
    # others
    "Before buying a car, how many people do you usually ask for advice?":
        "گاڑی خریدنے سے پہلے آپ عام طور پر کتنے لوگوں سے مشورہ کرتے ہیں؟",
    "Nobody": "کسی سے نہیں",
    "1 or 2": "1 یا 2",
    "3 to 5": "3 سے 5",
    "6 to 10": "6 سے 10",
    "More than 10": "10 سے زیادہ",
    "Imagine 10 friends or relatives who own cars. How many of them would need to own an electric car and be happy with it before you would seriously consider one?":
        "فرض کریں آپ کے 10 دوست یا رشتہ دار ہیں جن کے پاس گاڑیاں ہیں۔ ان میں سے کتنوں کے پاس الیکٹرک گاڑی ہو اور وہ اس سے مطمئن ہوں، تب آپ سنجیدگی سے الیکٹرک گاڑی لینے کا سوچیں گے؟",
    "None: I would consider one anyway": "کوئی نہیں: میں ویسے بھی سوچوں گا/گی",
    "3 or 4": "3 یا 4",
    "5 or 6": "5 یا 6",
    "7 or 8": "7 یا 8",
    "9 or 10": "9 یا 10",
    "I would not consider one even then": "تب بھی نہیں سوچوں گا/گی",
    "Whose advice about electric cars would count more for you?":
        "الیکٹرک گاڑی کے بارے میں آپ کے لیے کس کا مشورہ زیادہ اہم ہوگا؟",
    "A friend who owns an electric car, much more": "جس دوست کے پاس الیکٹرک گاڑی ہے، اس کا مشورہ بہت زیادہ",
    "A friend who owns an electric car, a little more": "جس دوست کے پاس الیکٹرک گاڑی ہے، اس کا مشورہ تھوڑا زیادہ",
    "Both the same": "دونوں کا برابر",
    "A friend who has only read or heard about electric cars, a little more":
        "جس دوست نے صرف پڑھا یا سنا ہے، اس کا مشورہ تھوڑا زیادہ",
    "A friend who has only read or heard about electric cars, much more":
        "جس دوست نے صرف پڑھا یا سنا ہے، اس کا مشورہ بہت زیادہ",
    "If a friend told you their electric car uses much more electricity than advertised, what would happen to your interest?":
        "اگر کوئی دوست بتائے کہ اس کی الیکٹرک گاڑی بتائے گئے سے کہیں زیادہ بجلی خرچ کرتی ہے، تو آپ کی دلچسپی پر کیا اثر پڑے گا؟",
    "I would lose interest completely": "میری دلچسپی بالکل ختم ہو جائے گی",
    "I would be less interested": "دلچسپی کم ہو جائے گی",
    "No change": "کوئی فرق نہیں پڑے گا",
    "I would want to find out more before deciding": "فیصلے سے پہلے مزید معلومات لینا چاہوں گا/گی",
    "Suppose you bought an electric car advertised with 400 km of range. How low could the real range be before you would regret buying it?":
        "فرض کریں آپ نے ایسی الیکٹرک گاڑی خریدی جس کی بتائی گئی رینج 400 کلومیٹر ہے۔ اصل رینج کتنی کم ہو تو آپ کو خریدنے پر پچھتاوا ہوگا؟",
    "380 km (5% less)": "380 کلومیٹر (5% کم)",
    "360 km (10% less)": "360 کلومیٹر (10% کم)",
    "320 km (20% less)": "320 کلومیٹر (20% کم)",
    "280 km (30% less)": "280 کلومیٹر (30% کم)",
    "240 km or less (40% or more less)": "240 کلومیٹر یا اس سے کم (40% یا زیادہ کم)",
    "I would not regret it at all": "مجھے بالکل پچھتاوا نہیں ہوگا",
    # assignment
    "In which month were you born?": "آپ کس مہینے میں پیدا ہوئے؟",
    "This only decides which set of questions you see next.": "اس سے صرف یہ طے ہوتا ہے کہ آپ کو اگلے سوالات کا کون سا سیٹ دکھایا جائے۔",
    "January to June": "جنوری سے جون",
    "July to December": "جولائی سے دسمبر",
    # choice answers
    "Petrol car": "پیٹرول گاڑی",
    "Electric car": "الیکٹرک گاڑی",
    "Neither: I would keep my current car or buy a used one":
        "کوئی نہیں: موجودہ گاڑی رکھوں گا/گی یا استعمال شدہ خریدوں گا/گی",
    # policy
    "Which of these would most increase the chance that you buy an electric car? Choose up to 3.":
        "ان میں سے کون سی چیزیں آپ کے الیکٹرک گاڑی خریدنے کا امکان سب سے زیادہ بڑھائیں گی؟ زیادہ سے زیادہ 3 منتخب کریں۔",
    "A government subsidy on the purchase price": "قیمت پر حکومتی سبسڈی",
    "Help to install a charger at home": "گھر پر چارجر لگوانے میں مدد",
    "More public charging stations": "زیادہ پبلک چارجنگ اسٹیشن",
    "Cheaper public charging": "سستی پبلک چارجنگ",
    "A longer battery warranty": "بیٹری کی لمبی وارنٹی",
    "Honest real-world range and electricity-use labels": "اصل رینج اور بجلی کے خرچ کی درست معلومات",
    "A chance to test-drive one": "ٹیسٹ ڈرائیو کا موقع",
    "Good resale value / buy-back guarantee": "دوبارہ فروخت پر اچھی قیمت / واپس خریدنے کی ضمانت",
    "Nothing would": "کچھ بھی نہیں",
    "How large a government subsidy would make you choose an electric car instead of a similar petrol car?":
        "کتنی حکومتی سبسڈی ملنے پر آپ ملتی جلتی پیٹرول گاڑی کی بجائے الیکٹرک گاڑی لیں گے؟",
    "None: I would choose electric without a subsidy": "کوئی نہیں: سبسڈی کے بغیر بھی الیکٹرک لوں گا/گی",
    "Rs 0.5 million": "5 لاکھ روپے",
    "Rs 1 million": "10 لاکھ روپے",
    "Rs 1.5 million": "15 لاکھ روپے",
    "Rs 2 million": "20 لاکھ روپے",
    "More than Rs 2 million": "20 لاکھ روپے سے زیادہ",
    "No subsidy would make me choose electric": "کسی بھی سبسڈی پر الیکٹرک نہیں لوں گا/گی",
    # about you
    "Gender": "جنس",
    "Man": "مرد",
    "Woman": "عورت",
    "Prefer not to say": "بتانا نہیں چاہتا/چاہتی",
    "Age": "عمر",
    "18 to 24": "18 سے 24",
    "25 to 34": "25 سے 34",
    "35 to 44": "35 سے 44",
    "45 to 54": "45 سے 54",
    "55 to 64": "55 سے 64",
    "65 or older": "65 یا زیادہ",
    "Where do you live?": "آپ کہاں رہتے ہیں؟",
    "Karachi": "کراچی",
    "Lahore": "لاہور",
    "Islamabad / Rawalpindi": "اسلام آباد / راولپنڈی",
    "Faisalabad": "فیصل آباد",
    "Multan": "ملتان",
    "Peshawar": "پشاور",
    "Hyderabad": "حیدرآباد",
    "Quetta": "کوئٹہ",
    "Gujranwala": "گوجرانوالہ",
    "Sialkot": "سیالکوٹ",
    "Other city in Punjab": "پنجاب کا کوئی اور شہر",
    "Other city in Sindh": "سندھ کا کوئی اور شہر",
    "Other city in Khyber Pakhtunkhwa": "خیبر پختونخوا کا کوئی اور شہر",
    "Other city in Balochistan": "بلوچستان کا کوئی اور شہر",
    "Azad Kashmir / Gilgit-Baltistan": "آزاد کشمیر / گلگت بلتستان",
    "Village or rural area": "گاؤں یا دیہی علاقہ",
    "Your household's total monthly income": "آپ کے گھرانے کی کل ماہانہ آمدنی",
    "Less than Rs 100,000": "1 لاکھ روپے سے کم",
    "Rs 100,000 to 200,000": "1 سے 2 لاکھ روپے",
    "Rs 200,000 to 350,000": "2 سے 3.5 لاکھ روپے",
    "Rs 350,000 to 500,000": "3.5 سے 5 لاکھ روپے",
    "Rs 500,000 to 1,000,000": "5 سے 10 لاکھ روپے",
    "More than Rs 1,000,000": "10 لاکھ روپے سے زیادہ",
    "Highest education": "اعلیٰ ترین تعلیم",
    "Matric or below": "میٹرک یا اس سے کم",
    "Intermediate": "انٹرمیڈیٹ",
    "Bachelor's": "بیچلرز",
    "Master's or higher": "ماسٹرز یا اس سے زیادہ",
    "How many cars does your household have?": "آپ کے گھرانے کے پاس کتنی گاڑیاں ہیں؟",
    "3 or more": "3 یا زیادہ",
    "Where did you find this survey?": "آپ کو یہ سروے کہاں سے ملا؟",
    "Instagram": "انسٹاگرام",
    "WhatsApp group or message": "واٹس ایپ گروپ یا میسج",
    "Facebook car group": "فیس بک کار گروپ",
    "PakWheels": "پاک ویلز",
    "Sent by a friend or relative": "کسی دوست یا رشتہ دار نے بھیجا",
    "Other": "کوئی اور",
}
