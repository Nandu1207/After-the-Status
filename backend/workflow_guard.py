"""Deterministic workflow guards; not a government rules database."""

import re


def has(p, s):
    return bool(re.search(p, s, re.I))


NOTICE = r"notice|remark|reason|instruction|portal|రిస్పాన్స్|రిమార్క్|కారణ|నోటీసు|పోర్టల్|సందేశ|मैसेज|नोटिस|कारण|पोर्टल"
NEG = r"\b(?:no|not|none|nothing|cannot|can.t|don.t|without|only)\b|లేదు|లేవు|లేదని|చూపించలేదు|మాత్రమే|కుదరదు|नहीं|नही|सिर्फ|केवल"
ADDRESS = r"address|అడ్రస్|అడ్రెస్|అడ్రెస్స్|చిరునామా|पता|एड्रेस"
DOC = r"document|proof|rent agreement|utility bill|పత్ర|డాక్యుమెంట్|డాకుమెంట్|ప్రూఫ్|ప్రూఫు|రెంట్|बिल|दस्तावेज|प्रूफ|कागज़"
CURRENT = r"new|current|కొత్త|ఇప్పటి|नया|नए|वर्तमान"
OLD = r"old|పాత|पुराना|पुराने"

RENT_AGREEMENT = (
    r"rent(?:al)? agreement|రెంట్ అగ్రిమెంట్|కిరాయి ఒప్పందం|అద్దె ఒప్పందం|किराया समझौता"
)
OWNER = r"owner|landlord|యజమాని|ఓనర్|मकान मालिक"
CONFIRMATION = (
    r"confirmation|letter|statement|లెటర్|ధృవీకరణ|విడిగా రాసి|पुष्टि|पत्र|चिट्ठी"
)
DIFFERENCE = r"mismatch|different|differ|not match|not the same|వేరు|వేరుగా|తేడా|సరిపోల|match\s*అవ్వ|different\s*గా|अलग|मेल नहीं"
COMPARE = r"compar|match|differ|same|పోల్చ|సరిపోల|తేడా|వేరుగా|ఒకే|ఒకటే|అడ్రస్.*చెక్|मिलाएँ|मिलाएं|मिलान|मेल|अलग"
CHECK = r"check|look|read|open|see|verify|confirm|compare|చూడ|చెక్|ఓపెన్|తెరవ|పోల్చ|తెలుసుకో|देख|खोल|चेक|मिलाएँ|मिलाएं"
HOUSING = r"own house|own home|rented|rent.*house|అద్దె|సొంత|కిరाए|अपना घर"
REFUSAL = r"\b(?:refus\w*|won.t|will not|not willing|not agree|cannot|can.t|no|not|nothing|none)\b|ఒప్పుకో|ఒప్పుకోవ|ఇవ్వరు|ఇవ్వలే|లేదు|లేవు|కుదరదు|नहीं|नही|मना"


def owner_confirmation_question(style):
    return {
        "en": "Would your owner be willing to give a separate truthful address confirmation, even if they refuse a rental agreement?",
        "te-en": "Rental agreement కాకుండా, మీరు అక్కడ ఉంటున్నారని ఒక confirmation letter ఇవ్వడానికి owner ఒప్పుకుంటారా?",
        "te": "అద్దె ఒప్పందం కాకుండా, మీరు అక్కడ ఉంటున్నారని విడిగా రాసి ఇవ్వడానికి యజమాని ఒప్పుకుంటారా?",
        "hi-en": "Rental agreement के बजाय क्या owner आपके वहाँ रहने की अलग से पुष्टि देने को तैयार हैं?",
        "hi": "किराया समझौते के बजाय क्या मकान मालिक आपके वहाँ रहने की अलग से पुष्टि देंगे?",
        "te-hi": "అద్దె ఒప్పందం కాకుండా, మీరు అక్కడ ఉంటున్నారని విడిగా రాసి ఇవ్వడానికి యజమాని ఒప్పుకుంటారా?",
        "te-hi-en": "Rental agreement కాకుండా, మీరు అక్కడ ఉంటున్నారని ఒక confirmation letter ఇవ్వడానికి owner ఒప్పుకుంటారా?",
    }[style]


def unverified_document(text):
    # Conservative screen for specific unofficial document routes, not a factual verifier.
    issuer = r"ward member|panchayat|secretary|sarpanch|municipal councillor|notary|letterhead|వార్డ్|వార్డు|పంచాయితీ|పంచాయతీ|సెక్రటరీ|సర్పంచ్|లెటర్.?హెడ్|पंचायत|पार्षद|सरपंच|नोटरी|लेटरहेड"
    paper = r"letter|certificate|affidavit|endorsement|proof|లెటర్|పత్రం|ధృవీకర|సర్టిఫికెట్|पत्र|प्रमाण|हलफनामा"
    return has(issuer, text) and has(paper, text)


def topic(q):
    if has(OWNER, q) and has(CONFIRMATION, q):
        return "owner_confirmation"
    if has(ADDRESS, q) and has(DOC, q) and has(COMPARE, q):
        return "address_match"
    if has(ADDRESS, q) and has(DOC, q):
        return "address_proof"
    if has(HOUSING, q):
        return "housing"
    if has(NOTICE, q):
        return "notice_details"
    if has(r"pin code|pincode|postal code|పిన్|पिन", q):
        return "pin_code"
    return ""


def constraints(history, old):
    state = dict(old.get("constraints", {}))
    previous = old.get("last_question", "")
    last = history[-1]["text"]
    if history[-1].get("kind") == "notice":
        return state
    short = last.strip().strip(".!?। ").casefold()
    yes = short in ("yes", "yeah", "అవును", "हाँ", "हां")
    no = short in ("no", "nope", "లేదు", "కాదు", "నहीं", "नही")
    # The recovery prompt asks whether the addresses are the same, not for their values.
    if topic(previous) == "address_match" and (yes or no):
        same_question = has(r"same|match|ఒకటే|సరిపో|एक ही|मेल", previous) and not has(
            r"differ|different|వేరు|అलग|not match", previous
        )
        if (same_question and no) or (not same_question and yes):
            state["address_difference_reported"] = True
        else:
            state.pop("address_difference_reported", None)
            state["addresses_match_reported"] = True
        state["address_comparison_complete"] = True
    if topic(previous) == "owner_confirmation" and yes:
        state["owner_confirmation_available"] = True
        state["housing_reported"] = True
        state.pop("owner_confirmation_unavailable", None)
    if topic(previous) == "address_proof" and no:
        state["new_address_proof_unavailable"] = True
    if topic(previous) == "address_proof" and yes:
        state.pop("new_address_proof_unavailable", None)

    # Only citizen answers create constraints, never the model's proposed advice.
    if topic(previous) == "notice_details" and has(NEG, last):
        state["notice_unavailable"] = True
    if (
        has(ADDRESS, last)
        and has(NEG, last)
        and (has(NOTICE, last) or has(r"only|nothing|మాత్రమే|ఇంకేం|सिर्फ", last))
    ):
        state["notice_unavailable"] = True
    if has(DOC, last) and has(CURRENT, last) and has(NEG, last):
        state["new_address_proof_unavailable"] = True
    if has(RENT_AGREEMENT, last) and has(REFUSAL, last):
        state["rent_agreement_unavailable"] = True
    # Reported old/new records establish a difference, not the official cause.
    if (
        has(ADDRESS, last)
        and not has(
            r"whether|are (?:the |my )?addresses different|not different|no difference|not sure|don.t know|do not know|తెలియదు|తేడా లేదు|अलग नहीं|नहीं पता",
            last,
        )
        and (
            (has(CURRENT, last) and has(OLD, last) and has(DOC, last))
            or has(DIFFERENCE, last)
        )
    ):
        state["address_difference_reported"] = True
    # Only claim the application contains the current address if the direction is clear.
    app = r"application|అప్లికేషన్|దరఖాస్తు|आवेदन"
    segments = re.split(r"[.!?।,;]+|\bbut\b|కానీ|लेकिन", last, flags=re.I)
    current_app = any(
        has(app, x) and has(CURRENT, x) and has(ADDRESS, x) and not has(OLD, x)
        for x in segments
    )
    old_doc = any(
        has(DOC, x) and has(OLD, x) and has(ADDRESS, x) and not has(CURRENT, x)
        for x in segments
    )
    old_app = any(
        has(app, x) and has(OLD, x) and has(ADDRESS, x) and not has(CURRENT, x)
        for x in segments
    )
    if old_app:
        state.pop("application_current_address_reported", None)
    if current_app and old_doc and not old_app:
        state["application_current_address_reported"] = True
    if (
        has(ADDRESS, last)
        and has(
            r"addresses (?:are )?(?:the )?same|addresses match|addresses are not different|both addresses match|తేడా లేదు|addresses.*ఒకటే|पते.*एक ही",
            last,
        )
        and not has(
            r"\?|not match|do not match|don.t match|match అవ్వలేదు|मेल नहीं", last
        )
    ):
        state.pop("address_difference_reported", None)
        state.pop("application_current_address_reported", None)
        state["addresses_match_reported"] = True
        state["address_comparison_complete"] = True
    if state.get("address_difference_reported"):
        state.pop("addresses_match_reported", None)
        state["address_comparison_complete"] = True
    if has(OWNER, last) and has(REFUSAL, last):
        state["housing_reported"] = True
    if has(HOUSING, last) and not has(r"\?|whether|or a rented|లేదా|లోనా|या ", last):
        state["housing_reported"] = True
    # A clear refusal of every owner-provided document is stronger than refusal of one agreement.
    if (
        has(OWNER, last)
        and has(REFUSAL, last)
        and has(
            r"anything|nothing at all|any document|neither|both.*(?:refus|not)|ఏమీ ఇవ్వ|ఏదీ ఇవ్వ|రెండూ ఇవ్వ|कुछ भी नहीं|कोई भी कागज़ नहीं",
            last,
        )
        and (not has(RENT_AGREEMENT, last) or has(CONFIRMATION, last))
    ):
        state["rent_agreement_unavailable"] = True
        state["owner_confirmation_unavailable"] = True
    if topic(previous) == "owner_confirmation" and (
        no
        or (
            has(REFUSAL, last)
            and not has(r"don.t know|do not know|not sure|తెలియదు|नहीं पता", last)
        )
    ):
        state["owner_confirmation_unavailable"] = True
    if (
        has(OWNER, last)
        and has(CONFIRMATION, last)
        and has(REFUSAL, last)
        and not has(r"\?|whether|but.*(?:will|agreed)|కానీ.*ఒప్పుకున్నారు", last)
    ):
        state["owner_confirmation_unavailable"] = True
    if state.get("owner_confirmation_unavailable"):
        state.pop("owner_confirmation_available", None)
    # A later explicitly reported change can reopen a previously blocked option.
    obtained = r"\b(?:found|obtained|now have|got|agreed to give)\b|దొరికింది|వచ్చింది|ఒప్పుకున్నారు|मिल गया|मिल गई|मान गए"
    if (
        not has(NEG, last)
        and has(DOC, last)
        and has(CURRENT, last)
        and has(obtained, last)
    ):
        state.pop("new_address_proof_unavailable", None)
    if not has(NEG, last) and has(RENT_AGREEMENT, last) and has(obtained, last):
        state.pop("rent_agreement_unavailable", None)
        state.pop("new_address_proof_unavailable", None)
    if (
        not has(NEG, last)
        and has(OWNER, last)
        and has(CONFIRMATION, last)
        and has(obtained, last)
    ):
        state.pop("owner_confirmation_unavailable", None)
        state["owner_confirmation_available"] = True
    return state


def exhausted_address_options(s):
    return bool(
        s.get("address_difference_reported")
        and s.get("new_address_proof_unavailable")
        and s.get("rent_agreement_unavailable")
        and s.get("owner_confirmation_unavailable")
    )


def answered_question(q, s):
    k = topic(q)
    return bool(
        (k == "notice_details" and s.get("notice_unavailable"))
        or (k == "address_match" and s.get("address_comparison_complete"))
        or (k == "housing" and s.get("housing_reported"))
        or (
            k == "owner_confirmation"
            and (
                s.get("owner_confirmation_unavailable")
                or s.get("owner_confirmation_available")
            )
        )
        or (k == "address_proof" and s.get("new_address_proof_unavailable"))
    )


def blocked(text, s):
    # Semantic category, not exact string matching: rephrased compare advice is stale.
    if (
        s.get("address_comparison_complete")
        and has(ADDRESS, text)
        and has(CHECK, text)
        and (
            has(COMPARE, text)
            or (
                has(r"portal|application status|పోర్టల్|पोर्टल", text)
                and has(
                    r"which address|what address|address.*(?:shown|displayed|appears)|ఏ address|ఏ చిరునామా|कौन सा पता",
                    text,
                )
                and not has(
                    r"notice|remark|reason|instruction|కారణ|రిమార్క్|నోటీసు|कारण|निर्देश",
                    text,
                )
            )
        )
    ):
        return True
    if (
        s.get("notice_unavailable")
        and has(NOTICE, text)
        and has(r"check|look|read|open|see|చూడ|చెక్|ఓపెన్|తెరవ|देख|खोल|चेक", text)
    ):
        return True
    if (
        s.get("new_address_proof_unavailable")
        and has(DOC, text)
        and has(
            r"upload|submit|attach|provide|use|అప్.?లోడ్|అప్లోడ్|అప్లోడ్|సబ్మిట్|సబ్.?మిట్|జత|अपलोड|जमा|लगाएं",
            text,
        )
    ):
        return True
    if (
        s.get("rent_agreement_unavailable")
        and has(RENT_AGREEMENT, text)
        and has(
            r"upload|submit|attach|use|obtain|get|ask|request|తీసుకో|అడగ|పొంద|అప్.?లోడ్|అప్లోడ్|సబ్మిట్|अपलोड|जमा|मांग|प्राप्त",
            text,
        )
    ):
        return True
    if (
        s.get("owner_confirmation_unavailable")
        and has(OWNER, text)
        and has(CONFIRMATION, text)
    ):
        return True
    if (
        has(OWNER, text)
        and has(CONFIRMATION, text)
        and has(
            r"get|obtain|take|submit|upload|తీసుకో|పొంద|ఇవ్వమని|అప్.?లోడ్|जमा|प्राप्त",
            text,
        )
    ):
        return True
    if (
        s.get("application_current_address_reported")
        and has(ADDRESS, text)
        and has(
            r"edit|update|change|correct|అప్.?డేట్|అప్డేట్|అప్డేట్|మార్చ|बदल|अपडेट|सुधार",
            text,
        )
        and has(r"application|అప్లికేషన్|దరఖాస్తు|आवेदन", text)
    ):
        return True
    return False


# Small recovery prompts for known workflow states, not a fixed catalogue of all diagnoses.
Q = {
    "en": (
        "Do the addresses on your application and documents match?",
        "Do you live in your own home or a rented home?",
        "Can you obtain a genuine record showing your current address?",
    ),
    "te-en": (
        "మీ application లో address, documents లో address ఒకటేనా?",
        "మీరు సొంత ఇంట్లో ఉంటున్నారా, rented house లోనా?",
        "మీ కొత్త address ఉన్న document ఏదైనా నిజంగా తెచ్చుకునే అవకాశం ఉందా?",
    ),
    "te": (
        "దరఖాస్తులో, పత్రాల్లో ఉన్న చిరునామాలు ఒకటేనా?",
        "మీరు సొంత ఇంట్లో ఉంటున్నారా, అద్దె ఇంట్లోనా?",
        "కొత్త చిరునామా ఉన్న పత్రం ఏదైనా పొందగలరా?",
    ),
    "hi-en": (
        "Application और documents में address एक ही है?",
        "आप अपने घर में रहते हैं या rented house में?",
        "क्या current address वाला कोई असली document मिल सकता है?",
    ),
    "hi": (
        "आवेदन और कागज़ों में पता एक ही है?",
        "आप अपने घर में रहते हैं या किराए के घर में?",
        "क्या नए पते वाला कोई असली कागज़ मिल सकता है?",
    ),
}
Q["te-hi"] = Q["te"]
Q["te-hi-en"] = Q["te-en"]
F = {
    "en": (
        "Keep the correct current address. Write down which record still has the old address.",
        "Check whether you can obtain or update a genuine record of your current address through its authorized process. Do not upload anything until its acceptance is verified.",
        "My application has my current address but my records have my old address. What alternative address verification is accepted for this application?",
    ),
    "te-en": (
        "Application లో correct address మార్చకండి. ఏ document లో old address ఉందో note చేసుకోండి.",
        "కొత్త address ఉన్న నిజమైన document పొందే లేదా update చేసే అవకాశం ఉందేమో చూడండి. అది accept చేస్తారో తెలిసే వరకు upload చేయకండి.",
        "నా application లో కొత్త address ఉంది, documents లో పాత address ఉంది. ఈ application కోసం address verify చేయడానికి ఇంకే option ఉంది?",
    ),
    "te": (
        "దరఖాస్తులో సరైన చిరునామా మార్చకండి. ఏ పత్రంలో పాత చిరునామా ఉందో గుర్తించండి.",
        "కొత్త చిరునామా ఉన్న నిజమైన పత్రం పొందగలరా చూడండి. అది అంగీకరిస్తారో తెలిసే వరకు పంపకండి.",
        "నా దరఖాస్తులో కొత్త చిరునామా ఉంది, పత్రాల్లో పాతది ఉంది. చిరునామా నిర్ధారణకు మరో మార్గం ఉందా?",
    ),
    "hi-en": (
        "Application में सही address न बदलें। किस document में पुराना address है, note करें।",
        "देखें कि current address वाला असली record बनवा या update कर सकते हैं। उसकी acceptance जाने बिना upload न करें।",
        "मेरे application में नया address है, documents में पुराना। इस application में address verification का दूसरा option क्या है?",
    ),
    "hi": (
        "आवेदन में सही पता न बदलें। किस कागज़ में पुराना पता है, लिख लें।",
        "देखें कि नए पते वाला असली कागज़ प्राप्त कर सकते हैं। उसकी स्वीकृति जाने बिना उसे जमा न करें।",
        "मेरे आवेदन में नया पता है, कागज़ों में पुराना। पते की पुष्टि का दूसरा तरीका क्या है?",
    ),
}
F["te-hi"] = F["te"]
F["te-hi-en"] = F["te-en"]


def recovery_question(style, s, field, asked):
    if not has(ADDRESS, field):
        return ""
    options = []
    if not s.get("address_comparison_complete"):
        options.append(("address_match", Q[style][0]))
    if (
        s.get("new_address_proof_unavailable")
        and s.get("rent_agreement_unavailable")
        and not s.get("owner_confirmation_unavailable")
        and not s.get("owner_confirmation_available")
    ):
        options.append(("owner_confirmation", owner_confirmation_question(style)))
    if (
        s.get("new_address_proof_unavailable")
        and not s.get("housing_reported")
        and not exhausted_address_options(s)
    ):
        options.append(("housing", Q[style][1]))
    return next((q for k, q in options if k not in asked), "")


# Safe handoff when the citizen has exhausted the available proof options.
# No claim about which document, office procedure or verification will be accepted.
HANDOFF = {
    "en": (
        "You have already confirmed the address difference. You have no new address proof, and the owner will not provide either document. Ask the issuing office which alternative verification or correction process, if any, is accepted in your case before obtaining or submitting anything.",
        "The addresses in my application and records differ. I have no current address proof and the owner will not give a rental agreement or confirmation letter. What alternative verification or correction process can I use?",
    ),
    "te-en": (
        "Addresses different అని మీరు already check చేశారు. కొత్త address proof లేదు, owner agreement లేదా confirmation letter కూడా ఇవ్వడం లేదు. ఇప్పుడు ఏ alternative verification లేదా correction option accept చేస్తారో issuing office లో అడగండి. Confirm కాకుండా ఏ document submit చేయకండి.",
        "నా application, documents లో addresses వేరుగా ఉన్నాయి. కొత్త address proof లేదు. Owner agreement, confirmation letter రెండూ ఇవ్వడం లేదు. నా case లో ఇంకే verification లేదా correction option ఉందో చెప్పగలరా?",
    ),
    "te": (
        "చిరునామాలు వేర్వేరని ఇప్పటికే చెప్పారు. కొత్త చిరునామా పత్రాలు లేవు. యజమాని అద్దె ఒప్పందం లేదా ధృవీకరణ కూడా ఇవ్వడం లేదు. మరో నిర్ధారణ లేదా సవరణ మార్గం ఉందో సంబంధిత కార్యాలయంలో అడగండి. నిర్ధారణ లేకుండా పత్రాలు పంపకండి.",
        "నా దరఖాస్తులో, పత్రాల్లో చిరునామాలు వేర్వేరుగా ఉన్నాయి. కొత్త చిరునామా పత్రాలు లేవు. యజమాని అద్దె ఒప్పందం లేదా ధృవీకరణ ఇవ్వడం లేదు. నా పరిస్థితిలో మరో నిర్ధారణ లేదా సవరణ మార్గం ఉందా?",
    ),
    "hi-en": (
        "आप address difference पहले ही check कर चुके हैं। नया address proof नहीं है और owner agreement या confirmation letter भी नहीं दे रहे हैं। Issuing office से पूछें कि आपके case में कौन सा alternative verification या correction option स्वीकार है। Confirm किए बिना कोई document submit न करें।",
        "मेरे application और documents में addresses अलग हैं। नया address proof नहीं है और owner agreement या confirmation letter नहीं दे रहे। मेरे case में कौन सा alternative verification या correction option है?",
    ),
    "hi": (
        "आपने पतों का अंतर पहले ही बता दिया है। नए पते का प्रमाण नहीं है और मकान मालिक किराया समझौता या पुष्टि भी नहीं देंगे। संबंधित कार्यालय से पूछें कि कोई वैकल्पिक सत्यापन या सुधार का तरीका है या नहीं। पुष्टि के बिना कागज़ जमा न करें।",
        "मेरे आवेदन और कागज़ों में पते अलग हैं। नए पते का प्रमाण नहीं है और मकान मालिक किराया समझौता या पुष्टि नहीं देंगे। मेरे मामले में कोई दूसरा सत्यापन या सुधार का तरीका है?",
    ),
}
HANDOFF["te-hi"] = HANDOFF["te"]
HANDOFF["te-hi-en"] = HANDOFF["te-en"]
