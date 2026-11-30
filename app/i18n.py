"""Spoken phrases in English, Hindi and Telugu.

Hindi and Telugu are drafts for native-speaker review. Keep every phrase short:
it is read aloud, not shown, so one idea per sentence.
"""

LANGS = ("en", "hi", "te")

PHRASES = {
    "greet_new": {
        "en": "Namaste, I am Bhoomi Saathi. Tell me about your crop, garden or plants in your own words.",
        "hi": "नमस्ते, मैं भूमि साथी हूँ। अपनी फसल, बगीचे या पौधों के बारे में अपने शब्दों में बताइए।",
        "te": "నమస్కారం, నేను భూమి సాథీ. మీ పంట, తోట లేదా మొక్కల గురించి మీ మాటల్లో చెప్పండి.",
    },
    "greet_back": {
        "en": "Namaste {name}. Last time we spoke about your {crop}. What is happening today?",
        "hi": "नमस्ते {name} जी। पिछली बार हमने आपकी {crop} की बात की थी। आज क्या हाल है?",
        "te": "నమస్కారం {name} గారు. పోయినసారి మీ {crop} గురించి మాట్లాడాం. ఈరోజు ఏమైంది?",
    },
    "unclear_need": {
        "en": "I can help with crop problems, what to sow, home gardens and Miyawaki forests. Which one is it?",
        "hi": "मैं फसल की समस्या, क्या बोएं, घर का बगीचा और मियावाकी जंगल में मदद कर सकती हूँ। आपको किसमें मदद चाहिए?",
        "te": "పంట సమస్య, ఏమి వేయాలి, ఇంటి తోట, మియావాకి అడవి వీటిలో సహాయం చేస్తాను. మీకు ఏది కావాలి?",
    },
    "ask_crop": {
        "en": "Which crop is it?",
        "hi": "कौन सी फसल है?",
        "te": "ఏ పంట?",
    },
    "ask_symptom": {
        "en": "What do you see on the plant? Are leaves curling, turning yellow, wilting, with holes, or with spots?",
        "hi": "पौधे पर क्या दिख रहा है? पत्तियां मुड़ रही हैं, पीली हो रही हैं, मुरझा रही हैं, छेद हैं, या धब्बे हैं?",
        "te": "మొక్క మీద ఏమి కనిపిస్తోంది? ఆకులు ముడుచుకుంటున్నాయా, పసుపు అవుతున్నాయా, వాడిపోతున్నాయా, రంధ్రాలా, మచ్చలా?",
    },
    "ask_insects": {
        "en": "Do you see small insects under the leaves? White, black, or none?",
        "hi": "क्या पत्तियों के नीचे छोटे कीड़े दिखते हैं? सफेद, काले, या कोई नहीं?",
        "te": "ఆకుల కింద చిన్న పురుగులు కనిపిస్తున్నాయా? తెల్లవా, నల్లవా, లేక లేవా?",
    },
    "ask_method": {
        "en": "Do you prefer organic methods, or chemical sprays?",
        "hi": "आप जैविक तरीका चाहते हैं, या रासायनिक दवा?",
        "te": "మీకు సేంద్రియ పద్ధతి కావాలా, రసాయన మందు కావాలా?",
    },
    "ask_slope": {
        "en": "Is the land flat, or on a slope?",
        "hi": "ज़मीन समतल है, या ढलान पर?",
        "te": "భూమి సమతలంగా ఉందా, వాలుగా ఉందా?",
    },
    "ask_area": {
        "en": "Roughly how big is the land, in square metres or feet?",
        "hi": "ज़मीन लगभग कितनी बड़ी है, वर्ग मीटर या फुट में?",
        "te": "భూమి సుమారు ఎంత ఉంది, చదరపు మీటర్లు లేదా అడుగుల్లో?",
    },
    "ask_water": {
        "en": "Who will water the plants for the first two years?",
        "hi": "पहले दो साल पौधों को पानी कौन देगा?",
        "te": "మొదటి రెండేళ్లు మొక్కలకు నీళ్లు ఎవరు పెడతారు?",
    },
    "ask_sunlight": {
        "en": "How much sun does the spot get? Full day, or only a few hours?",
        "hi": "उस जगह कितनी धूप आती है? पूरे दिन, या कुछ घंटे?",
        "te": "ఆ చోటుకి ఎంత ఎండ వస్తుంది? రోజంతా, లేక కొన్ని గంటలేనా?",
    },
    "ask_water_source": {
        "en": "Where does your water come from? Rain only, a well or borewell, or a canal?",
        "hi": "पानी कहाँ से आता है? सिर्फ बारिश, कुआं या बोरवेल, या नहर?",
        "te": "నీరు ఎక్కడి నుండి వస్తుంది? వర్షం మాత్రమేనా, బావి లేదా బోరు, లేక కాలువ?",
    },
    "confirm": {
        "en": "So: {facts}. Is that right?",
        "hi": "तो: {facts}। सही है?",
        "te": "అంటే: {facts}. సరేనా?",
    },
    "confirm_fix": {
        "en": "Sorry. Please tell me again what is wrong.",
        "hi": "माफ़ कीजिए। फिर से बताइए क्या गलत है।",
        "te": "క్షమించండి. ఏది తప్పో మళ్ళీ చెప్పండి.",
    },
    "noise": {
        "en": "Sorry, I could not hear that clearly. Please say it again slowly.",
        "hi": "माफ़ कीजिए, साफ सुनाई नहीं दिया। धीरे से फिर बोलिए।",
        "te": "క్షమించండి, స్పష్టంగా వినిపించలేదు. నెమ్మదిగా మళ్ళీ చెప్పండి.",
    },
    "noise_again": {
        "en": "It is a bit noisy. Please move closer to the phone, or away from the noise, and say it again.",
        "hi": "थोड़ा शोर है। फोन के पास आकर, या शोर से दूर जाकर, फिर बोलिए।",
        "te": "కొంచెం శబ్దం ఉంది. ఫోన్ దగ్గరగా లేదా శబ్దానికి దూరంగా వెళ్ళి మళ్ళీ చెప్పండి.",
    },
    "did_you_say": {
        "en": "Did you say {a} or {b}?",
        "hi": "आपने {a} कहा या {b}?",
        "te": "మీరు {a} అన్నారా, {b} అన్నారా?",
    },
    "did_you_say_one": {
        "en": "Did you say {a}?",
        "hi": "आपने {a} कहा?",
        "te": "మీరు {a} అన్నారా?",
    },
    "sms_offer": {
        "en": "Shall I repeat, or send this as an SMS?",
        "hi": "क्या मैं दोहराऊँ, या इसे SMS में भेज दूँ?",
        "te": "మళ్ళీ చెప్పనా, లేక SMS పంపనా?",
    },
    "sms_sent": {
        "en": "I have sent it as an SMS.",
        "hi": "मैंने SMS भेज दिया है।",
        "te": "SMS పంపించాను.",
    },
    "consent": {
        "en": "Can I remember your village and crop, so you don't have to repeat them next time?",
        "hi": "क्या मैं आपका गाँव और फसल याद रखूँ, ताकि अगली बार दोबारा न बताना पड़े?",
        "te": "మీ ఊరు, పంట గుర్తుపెట్టుకోనా, తర్వాత మళ్ళీ చెప్పక్కర్లేకుండా?",
    },
    "consent_yes": {
        "en": "Saved. I will call you in about a week to check how it went. Anything else about your farm?",
        "hi": "याद रख लिया। लगभग एक हफ्ते में हाल पूछने कॉल करूँगी। खेत के बारे में और कुछ?",
        "te": "గుర్తుపెట్టుకున్నాను. వారంలో ఎలా ఉందో అడగడానికి కాల్ చేస్తాను. పొలం గురించి ఇంకేమైనా?",
    },
    "consent_no": {
        "en": "No problem, nothing is saved. Anything else about your farm?",
        "hi": "कोई बात नहीं, कुछ सेव नहीं किया। खेत के बारे में और कुछ?",
        "te": "పర్వాలేదు, ఏమీ దాచలేదు. పొలం గురించి ఇంకేమైనా?",
    },
    "human": {
        "en": "I will connect you to {kvk}. I have noted your details, so you won't have to repeat them.",
        "hi": "मैं आपको {kvk} से जोड़ रही हूँ। आपकी जानकारी लिख ली है, दोबारा बताने की ज़रूरत नहीं।",
        "te": "మిమ్మల్ని {kvk} కి కలుపుతున్నాను. మీ వివరాలు రాసుకున్నాను, మళ్ళీ చెప్పక్కర్లేదు.",
    },
    "nothing_to_repeat": {
        "en": "I have not said anything yet. Please tell me about your plants.",
        "hi": "मैंने अभी कुछ नहीं कहा। अपने पौधों के बारे में बताइए।",
        "te": "నేను ఇంకా ఏమీ చెప్పలేదు. మీ మొక్కల గురించి చెప్పండి.",
    },
    "slower_ok": {
        "en": "Okay, I will speak slowly.",
        "hi": "ठीक है, मैं धीरे बोलूँगी।",
        "te": "సరే, నెమ్మదిగా మాట్లాడతాను.",
    },
    "lang_ok": {
        "en": "Okay, I will speak in English.",
        "hi": "ठीक है, अब मैं हिंदी में बोलूँगी।",
        "te": "సరే, ఇక తెలుగులో మాట్లాడతాను.",
    },
    "bye": {
        "en": "Thank you. Call any time. Take care of your crop.",
        "hi": "धन्यवाद। कभी भी कॉल करें। अपनी फसल का ध्यान रखें।",
        "te": "ధన్యవాదాలు. ఎప్పుడైనా కాల్ చేయండి. పంట జాగ్రత్త.",
    },
    "rain_soon": {
        "en": "Rain is expected in your area in {days} day(s), so do this today, in the evening.",
        "hi": "आपके इलाके में {days} दिन में बारिश की संभावना है, इसलिए यह आज शाम को ही करें।",
        "te": "మీ ప్రాంతంలో {days} రోజుల్లో వర్షం రావచ్చు, అందుకే ఈరోజు సాయంత్రమే చేయండి.",
    },
    "no_rain": {
        "en": "No rain is expected for the next three days, so do this in the cool of the evening.",
        "hi": "अगले तीन दिन बारिश की संभावना नहीं है, इसलिए यह शाम को ठंडक में करें।",
        "te": "వచ్చే మూడు రోజులు వర్షం లేదు, సాయంత్రం చల్లబడ్డాక చేయండి.",
    },
    "weather_unknown": {
        "en": "I could not get today's forecast, so avoid spraying if rain looks likely.",
        "hi": "आज का मौसम नहीं मिल पाया, इसलिए बारिश लगे तो छिड़काव न करें।",
        "te": "ఈరోజు వాతావరణం తెలియలేదు, వర్షం వచ్చేలా ఉంటే పిచికారీ చేయకండి.",
    },
    "steps_intro": {
        "en": "Here is what to do.",
        "hi": "यह कीजिए।",
        "te": "ఇలా చేయండి.",
    },
    "step_n": {
        "en": "{n}: {text}",
        "hi": "{n}: {text}",
        "te": "{n}: {text}",
    },
    "no_kb": {
        "en": "I am not sure about this one, and I don't want to guess. Please send a photo on WhatsApp, or I can connect you to {kvk}.",
        "hi": "इसके बारे में मुझे पक्का नहीं पता, और मैं अंदाज़ा नहीं लगाना चाहती। WhatsApp पर फोटो भेजें, या मैं आपको {kvk} से जोड़ सकती हूँ।",
        "te": "దీని గురించి నాకు ఖచ్చితంగా తెలియదు, ఊహించి చెప్పను. WhatsApp లో ఫోటో పంపండి, లేదా {kvk} కి కలుపుతాను.",
    },
    "poison": {
        "en": "This is an emergency. Wash the skin with clean water, move away from the spray, and call 108 for an ambulance now.",
        "hi": "यह आपातकाल है। त्वचा साफ पानी से धोएं, दवा से दूर हटें, और अभी 108 पर एम्बुलेंस बुलाएं।",
        "te": "ఇది అత్యవసరం. చర్మాన్ని శుభ్రమైన నీటితో కడగండి, మందు నుండి దూరంగా వెళ్ళండి, వెంటనే 108 కి అంబులెన్స్ కోసం కాల్ చేయండి.",
    },
    "miyawaki_plan": {
        "en": "For about {area} square metres you will need roughly {saplings} saplings, about three per square metre. {slope_tip} Prepare the soil with compost and mulch well. Plant native trees from your district in four layers: tall trees like {canopy}; trees like {tree}; smaller trees like {sub_tree}; and shrubs like {shrub}. Confirm the list with your forest department or a native nursery. {water_tip}",
        "hi": "लगभग {area} वर्ग मीटर के लिए करीब {saplings} पौधे चाहिए, यानी हर वर्ग मीटर में लगभग तीन। {slope_tip} मिट्टी में खाद मिलाएं और अच्छी मल्चिंग करें। अपने ज़िले के देसी पेड़ चार परतों में लगाएं: ऊँचे पेड़ जैसे {canopy}; पेड़ जैसे {tree}; छोटे पेड़ जैसे {sub_tree}; और झाड़ियां जैसे {shrub}। यह सूची वन विभाग या देसी नर्सरी से पक्की करें। {water_tip}",
        "te": "సుమారు {area} చదరపు మీటర్లకు దాదాపు {saplings} మొక్కలు కావాలి, చదరపు మీటరుకు మూడు చొప్పున. {slope_tip} మట్టిలో ఎరువు కలిపి బాగా మల్చింగ్ చేయండి. మీ జిల్లా స్థానిక చెట్లను నాలుగు వరుసల్లో నాటండి: ఎత్తైన చెట్లు {canopy}; చెట్లు {tree}; చిన్న చెట్లు {sub_tree}; పొదలు {shrub}. ఈ జాబితాను అటవీ శాఖ లేదా స్థానిక నర్సరీతో నిర్ధారించుకోండి. {water_tip}",
    },
    "slope_tip": {
        "en": "On a slope with {rain} rain, first make small contour bunds so the soil does not wash away.",
        "hi": "{rain} बारिश वाली ढलान पर पहले छोटी मेड़ें बनाएं, ताकि मिट्टी न बहे।",
        "te": "{rain} వర్షం పడే వాలు భూమిలో ముందుగా చిన్న కట్టలు వేయండి, మట్టి కొట్టుకుపోకుండా.",
    },
    "water_tip_yes": {
        "en": "Water lightly through the first two dry seasons and pull weeds every month. I will remind you.",
        "hi": "पहले दो सूखे मौसम हल्का पानी दें और हर महीने खरपतवार निकालें। मैं याद दिलाती रहूँगी।",
        "te": "మొదటి రెండు ఎండాకాలాలు కొద్దిగా నీళ్లు పెట్టండి, నెలకోసారి కలుపు తీయండి. నేను గుర్తు చేస్తాను.",
    },
    "water_tip_no": {
        "en": "Without someone to water for two years, most saplings may die. Please find a caretaker before planting.",
        "hi": "दो साल पानी देने वाला न हो तो ज़्यादातर पौधे मर सकते हैं। लगाने से पहले देखभाल करने वाला तय करें।",
        "te": "రెండేళ్లు నీళ్లు పెట్టేవారు లేకపోతే చాలా మొక్కలు చనిపోవచ్చు. నాటే ముందు చూసుకునేవారిని నిర్ణయించండి.",
    },
    "sow_plan": {
        "en": "This is the {season} season in {district}. With {soil} soil and {water}, good options are {crops}. Use seed from a trusted source and ask your Krishi Vigyan Kendra which variety suits you.",
        "hi": "{district} में यह {season} का मौसम है। {soil} मिट्टी और {water} के साथ अच्छे विकल्प हैं: {crops}। भरोसेमंद जगह से बीज लें और कृषि विज्ञान केंद्र से सही किस्म पूछें।",
        "te": "{district} లో ఇది {season} కాలం. {soil} మట్టి, {water} తో మంచి ఎంపికలు: {crops}. నమ్మకమైన చోట విత్తనం కొనండి, ఏ రకం సరిపోతుందో కృషి విజ్ఞాన కేంద్రాన్ని అడగండి.",
    },
    "garden_full": {
        "en": "With full sun you can grow tomato, chilli, brinjal and beans in pots at least a foot deep. Water in the morning, and add compost every month.",
        "hi": "पूरी धूप में टमाटर, मिर्च, बैंगन और बीन्स कम से कम एक फुट गहरे गमलों में उगा सकते हैं। सुबह पानी दें और हर महीने खाद डालें।",
        "te": "రోజంతా ఎండలో టమాటా, మిరప, వంకాయ, చిక్కుడు కనీసం అడుగు లోతు కుండీల్లో పెంచవచ్చు. ఉదయం నీళ్లు పెట్టండి, నెలకోసారి ఎరువు వేయండి.",
    },
    "garden_partial": {
        "en": "With a few hours of sun, leafy greens like spinach, coriander, mint and fenugreek grow best. Keep the soil moist, not wet.",
        "hi": "कुछ घंटे की धूप में पालक, धनिया, पुदीना और मेथी जैसी पत्तेदार सब्जियां सबसे अच्छी उगती हैं। मिट्टी नम रखें, गीली नहीं।",
        "te": "కొన్ని గంటల ఎండలో పాలకూర, కొత్తిమీర, పుదీనా, మెంతికూర బాగా పెరుగుతాయి. మట్టి తేమగా ఉంచండి, బురదగా కాదు.",
    },
}

LABELS = {
    "crop": {
        "chilli": {"en": "chilli", "hi": "मिर्च", "te": "మిరప"},
        "tomato": {"en": "tomato", "hi": "टमाटर", "te": "టమాటా"},
        "paddy": {"en": "paddy", "hi": "धान", "te": "వరి"},
        "cotton": {"en": "cotton", "hi": "कपास", "te": "పత్తి"},
        "brinjal": {"en": "brinjal", "hi": "बैंगन", "te": "వంకాయ"},
    },
    "symptom": {
        "leaf_curl": {"en": "leaves curling", "hi": "पत्तियां मुड़ रही हैं", "te": "ఆకులు ముడుచుకుంటున్నాయి"},
        "yellowing": {"en": "leaves turning yellow", "hi": "पत्तियां पीली हो रही हैं", "te": "ఆకులు పసుపు అవుతున్నాయి"},
        "wilting": {"en": "plants wilting", "hi": "पौधे मुरझा रहे हैं", "te": "మొక్కలు వాడిపోతున్నాయి"},
        "holes": {"en": "holes in leaves or fruit", "hi": "पत्तियों या फल में छेद", "te": "ఆకులు, కాయల్లో రంధ్రాలు"},
        "spots": {"en": "spots on leaves", "hi": "पत्तियों पर धब्बे", "te": "ఆకులపై మచ్చలు"},
    },
    "insects": {
        "yes_white": {"en": "small white insects", "hi": "छोटे सफेद कीड़े", "te": "చిన్న తెల్ల పురుగులు"},
        "yes_black": {"en": "small black insects", "hi": "छोटे काले कीड़े", "te": "చిన్న నల్ల పురుగులు"},
        "yes": {"en": "insects seen", "hi": "कीड़े दिखे", "te": "పురుగులు కనిపించాయి"},
        "no": {"en": "no insects seen", "hi": "कीड़े नहीं दिखे", "te": "పురుగులు కనిపించలేదు"},
    },
    "method": {
        "organic": {"en": "organic", "hi": "जैविक", "te": "సేంద్రియ"},
        "chemical": {"en": "chemical", "hi": "रासायनिक", "te": "రసాయన"},
    },
    "slope": {
        "slope": {"en": "on a slope", "hi": "ढलान पर", "te": "వాలు భూమి"},
        "flat": {"en": "flat land", "hi": "समतल ज़मीन", "te": "సమతల భూమి"},
    },
    "water": {
        "yes": {"en": "someone will water it", "hi": "पानी देने वाला है", "te": "నీళ్లు పెట్టేవారు ఉన్నారు"},
        "no": {"en": "no one to water it", "hi": "पानी देने वाला नहीं", "te": "నీళ్లు పెట్టేవారు లేరు"},
    },
    "sunlight": {
        "full": {"en": "full sun", "hi": "पूरी धूप", "te": "రోజంతా ఎండ"},
        "partial": {"en": "a few hours of sun", "hi": "कुछ घंटे धूप", "te": "కొన్ని గంటలు ఎండ"},
    },
    "water_source": {
        "rain": {"en": "rain only", "hi": "सिर्फ बारिश", "te": "వర్షం మాత్రమే"},
        "well": {"en": "a well or borewell", "hi": "कुआं या बोरवेल", "te": "బావి లేదా బోరు"},
        "canal": {"en": "canal water", "hi": "नहर का पानी", "te": "కాలువ నీరు"},
    },
    "rain_level": {
        "low": {"en": "low", "hi": "कम", "te": "తక్కువ"},
        "medium": {"en": "moderate", "hi": "मध्यम", "te": "మధ్యస్థ"},
        "high": {"en": "heavy", "hi": "भारी", "te": "భారీ"},
    },
    "season": {
        "kharif": {"en": "kharif", "hi": "खरीफ", "te": "ఖరీఫ్"},
        "rabi": {"en": "rabi", "hi": "रबी", "te": "రబీ"},
        "zaid": {"en": "zaid (summer)", "hi": "ज़ायद", "te": "వేసవి"},
    },
}


def say(key: str, lang: str, **kwargs) -> str:
    """Return a phrase in the given language, falling back to English."""
    table = PHRASES[key]
    text = table.get(lang) or table["en"]
    return text.format(**kwargs) if kwargs else text


def label(slot: str, value: str, lang: str) -> str:
    """Human label for a slot value, e.g. ('crop', 'chilli', 'hi') -> 'मिर्च'."""
    entry = LABELS.get(slot, {}).get(value)
    if not entry:
        return str(value)
    return entry.get(lang) or entry["en"]
