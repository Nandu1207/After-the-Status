"""V6: bounded Andhra Pradesh pilot rules from the final research report (2026-11-28).
No live lookups. A source describes a process, not acceptance of a particular case.
"""

import re

SOURCES = {
    "ap_seva": {
        "label": "AP Seva — citizen services SOP",
        "url": "https://apseva.ap.gov.in/assets/User-Manuals/EoDB%20SOP%20final.pdf",
    },
    "ap_manual": {
        "label": "AP Seva — application manual",
        "url": "https://apseva.ap.gov.in/assets/User-Manuals/CSP-User-Manual.pdf",
    },
    "jnana": {
        "label": "Jnanabhumi — official portal",
        "url": "https://jnanabhumi.ap.gov.in/",
    },
    "student": {
        "label": "Jnanabhumi — student manual",
        "url": "https://jnanabhumi.ap.gov.in/downloads/User_manual_Student_login_ver01.pdf",
    },
    "go": {
        "label": "Jnanabhumi — G.O. Ms. 18 (2022)",
        "url": "https://jnanabhumi.ap.gov.in/GOs/2022SW_MS18.pdf",
    },
    "uidai": {
        "label": "UIDAI — DBT and bank-seeding guidance",
        "url": "https://uidai.gov.in/en/about-uidai/legal-framework/regulations/277-english-uk/faqs.html?start=300",
    },
    "my": {
        "label": "MyAadhaar — official service",
        "url": "https://myaadhaar.uidai.gov.in/",
    },
    "npci": {
        "label": "NPCI — Aadhaar Payments Bridge SOP",
        "url": "https://www.npci.org.in/pdf/nach/notofied-document/aadhaar_payments_bridge_%28apb%29_system-sop_v3_0_1.pdf",
    },
}
# English, everyday Telugu-English, everyday Hindi-English. Pure-language variants below.
COPY = {
    "address_docs": (
        "For AP income certificates, the official document list includes Ration Card, EPIC or Aadhaar and income evidence. This does not establish which proof will clear your deficiency.",
        "AP income certificate కి official list లో ration card, voter ID లేదా Aadhaar, income proof ఉన్నాయి. వీటిలో ఏది మీ deficiency కి సరిపోతుందో ఇంకా తెలియదు.",
        "AP income certificate की official list में ration card, voter ID या Aadhaar और income proof हैं। इनमें से कौन सा आपकी deficiency दूर करेगा, अभी पता नहीं।",
        "ఆంధ్రప్రదేశ్ ఆదాయ ధృవపత్రానికి రేషన్ కార్డు, ఓటరు గుర్తింపు కార్డు లేదా ఆధార్, ఆదాయ పత్రం అధికారిక జాబితాలో ఉన్నాయి. మీ సమస్యకు ఏది సరిపోతుందో ఇంకా తెలియదు.",
        "आंध्र प्रदेश के आय प्रमाणपत्र की सूची में राशन कार्ड, मतदाता पहचानपत्र या आधार और आय का प्रमाण हैं। आपकी कमी किससे दूर होगी, अभी पता नहीं।",
    ),
    "address_notice": (
        "If the notice names a field or document, note that item privately. Do not change a correct address or collect unlisted proof on a guess.",
        "Notice లో ఏ field లేదా document చెప్పారో మీ దగ్గర note చేసుకోండి. Correct address మార్చకండి; ఊహించి కొత్త proof తెచ్చుకోకండి.",
        "Notice में जिस field या document का नाम है उसे अपने पास note करें। सही address न बदलें, अंदाज़े से नया proof न जुटाएँ।",
        "సందేశంలో ఏ వివరాన్ని లేదా పత్రాన్ని పేర్కొన్నారో మీ దగ్గర రాసుకోండి. సరైన చిరునామా మార్చకండి; ఊహతో పత్రాలు సేకరించకండి.",
        "सूचना में बताए गए विवरण या कागज़ को अपने पास लिख लें। सही पता न बदलें, अनुमान से नया प्रमाण न जुटाएँ।",
    ),
    "address_field": (
        "AP Revenue verification can include a VRO field visit when necessary. The issuing office must confirm whether it is available for your case; a public post-submission edit route is not verified.",
        "AP Revenue process లో అవసరమైతే VRO field verification చేయవచ్చు. మీ case కి అది possible అవుతుందో issuing office confirm చేయాలి. Submit చేసిన application edit route verify కాలేదు.",
        "AP Revenue process में ज़रूरत पर VRO field verification कर सकता है। आपके case में यह संभव है या नहीं, issuing office बताएगा। Submit किए application का edit route verify नहीं है।",
        "ఆంధ్రప్రదేశ్ రెవెన్యూ ప్రక్రియలో అవసరమైతే గ్రామ రెవెన్యూ అధికారి స్థల పరిశీలన చేయవచ్చు. మీ దరఖాస్తుకు అది వర్తిస్తుందో కార్యాలయం నిర్ధారించాలి. సమర్పించిన దరఖాస్తు సవరణ మార్గం నిర్ధారణ కాలేదు.",
        "आंध्र प्रदेश की राजस्व प्रक्रिया में जरूरत पर ग्राम राजस्व अधिकारी स्थल जाँच कर सकता है। आपके मामले में यह संभव है या नहीं, कार्यालय बताएगा। जमा आवेदन में सुधार का तरीका सत्यापित नहीं है।",
    ),
    "address_target": (
        "Which exact address field or submitted document must be corrected? Can the Revenue verifier consider field verification in my case, and what is the approved correction route?",
        "ఏ address field లేదా document correct చేయాలి? నా case లో Revenue field verification possible అవుతుందా? Official correction route ఏంటి?",
        "कौन सा address field या document ठीक करना है? मेरे case में Revenue field verification संभव है? Official correction route क्या है?",
        "ఏ చిరునామా వివరాన్ని లేదా పత్రాన్ని సరిచేయాలి? నా విషయంలో రెవెన్యూ స్థల పరిశీలన సాధ్యమా? సవరణ విధానం ఏమిటి?",
        "कौन सा पता या कागज़ सुधारना है? मेरे मामले में राजस्व स्थल जाँच संभव है? सुधार का सही तरीका क्या है?",
    ),
    "address_unknown": (
        "If this is an Andhra Pradesh income certificate, the AP Seva SOP allows a Revenue field visit when necessary. Confirm whether that applies to your case; no public deficiency-edit route was verified.",
        "ఇది AP income certificate అయితే AP Seva process లో అవసరమైతే Revenue field verification ఉంది. మీ case కి వర్తిస్తుందో confirm చేయాలి; deficiency edit route verify కాలేదు.",
        "अगर यह AP income certificate है, तो AP Seva process में जरूरत पर Revenue field verification है। आपके case में लागू है या नहीं, confirm करें; deficiency edit route verify नहीं है।",
        "ఇది ఆంధ్రప్రదేశ్ ఆదాయ ధృవపత్రం అయితే అవసరమైతే రెవెన్యూ స్థల పరిశీలన ఉంది. మీ విషయంలో వర్తిస్తుందో నిర్ధారించాలి.",
        "यदि यह आंध्र प्रदेश आय प्रमाणपत्र है, तो जरूरत पर राजस्व स्थल जाँच संभव है। अपने मामले में इसकी पुष्टि करें।",
    ),
    "mapping_check": (
        "If your benefit uses Aadhaar-based DBT, open the official MyAadhaar service and check Bank Seeding Status for the intended recipient. This is a separate check, not proof of the failure cause.",
        "మీ benefit Aadhaar-based DBT అయితే MyAadhaar official site లో డబ్బు రావాల్సిన వారి Bank Seeding Status check చేయండి. ఇది వేరే check; ఇదే failure reason అని కాదు.",
        "अगर benefit Aadhaar-based DBT से आता है, तो official MyAadhaar पर सही लाभार्थी का Bank Seeding Status check करें। इससे failure का कारण साबित नहीं होता।",
        "మీ పథకం ఆధార్ ద్వారా నేరుగా నగదు చెల్లిస్తే, అధికారిక MyAadhaar సేవలో డబ్బు అందుకోవాల్సిన వ్యక్తి బ్యాంకు అనుసంధానం స్థితి చూడండి. ఇదే వైఫల్యానికి కారణమని కాదు.",
        "यदि लाभ आधार आधारित प्रत्यक्ष भुगतान से आता है, तो आधिकारिक MyAadhaar पर सही लाभार्थी के बैंक जुड़ाव की स्थिति देखें। इससे विफलता का कारण सिद्ध नहीं होता।",
    ),
    "mapping_fix": (
        "If the benefit requires Aadhaar-based DBT and the official status is missing or wrong, ask the recipient’s bank to correct NPCI seeding with their consent. Do not change a working mapping on a guess.",
        "DBT అవసరమై official status లో mapping లేకపోతే లేదా తప్పుగా ఉంటే, డబ్బు రావాల్సిన వారి bank లో consent తో NPCI seeding correct చేయమని అడగండి. ఊహించి మార్చకండి.",
        "DBT ज़रूरी है और official status में mapping नहीं है या गलत है, तो लाभार्थी का bank सहमति लेकर NPCI seeding ठीक कर सकता है। अंदाज़े से न बदलें।",
        "ఆధార్ ఆధారిత చెల్లింపు అవసరమై అధికారిక స్థితిలో అనుసంధానం లేకపోతే లేదా తప్పుగా ఉంటే, లబ్ధిదారుడి బ్యాంకులో వారి సమ్మతితో అనుసంధానం సరిచేయమని అడగండి.",
        "यदि आधार आधारित भुगतान जरूरी है और आधिकारिक स्थिति में जुड़ाव गलत या गायब है, तो लाभार्थी के बैंक से सहमति देकर इसे ठीक कराएँ।",
    ),
    "fresh": (
        "For a fresh Jnanabhumi application at the verification stage, the official workflow allows review and correction of faulty details through Mee Seva before biometric confirmation. If already confirmed, ask the college about the current correction route.",
        "Fresh Jnanabhumi application verification stage లో Mee Seva ద్వారా తప్పు details correct చేసి biometric confirm చేయొచ్చు. Already confirm అయితే college లో correction route అడగండి.",
        "Fresh Jnanabhumi application में verification stage पर Mee Seva से गलत details ठीक करके biometric confirmation कर सकते हैं। पहले confirm हो चुका है तो college से correction route पूछें।",
        "కొత్త జ్ఞానభూమి దరఖాస్తు పరిశీలన దశలో మీ సేవ ద్వారా తప్పు వివరాలను సరిచేసి జీవమాపన నిర్ధారణ చేయవచ్చు. ఇప్పటికే నిర్ధారిస్తే కళాశాలలో సవరణ మార్గం అడగండి.",
        "नए ज्ञानभूमि आवेदन की जाँच के दौरान मी सेवा से गलत विवरण सुधारकर बायोमेट्रिक पुष्टि की जा सकती है। पहले पुष्टि हो चुकी हो तो कॉलेज से सुधार का तरीका पूछें।",
    ),
    "payment": (
        "For a failed payment transaction (not initial account verification), Jnanabhumi documents updating bank details and re-uploading failed transactions. Ask the college or scheme support to identify the transaction and correction route.",
        "Payment transaction fail అయితే (initial verification కాదు), Jnanabhumi లో bank details update తర్వాత failed transaction re-upload process ఉంది. College లేదా scheme support లో ఏ transaction, ఏ correction route అని అడగండి.",
        "Payment transaction fail हुआ है (initial verification नहीं), तो Jnanabhumi में bank details update के बाद failed transaction re-upload का process है। College या scheme support से सही route पूछें।",
        "చెల్లింపు విఫలమైతే, ప్రారంభ ఖాతా పరిశీలన కాకపోతే, జ్ఞానభూమి ప్రక్రియలో బ్యాంకు వివరాలు సరిచేసిన తర్వాత విఫల చెల్లింపులను మళ్లీ పంపే విధానం ఉంది. కళాశాలలో సరైన మార్గం అడగండి.",
        "भुगतान लेनदेन विफल होने पर, प्रारंभिक खाता जाँच से अलग, ज्ञानभूमि में बैंक विवरण सुधारकर विफल लेनदेन फिर भेजने की प्रक्रिया है। कॉलेज से सही रास्ता पूछें।",
    ),
    "payment_target": (
        "Which payment transaction failed, and which recorded detail must be corrected before it can be reprocessed?",
        "ఏ payment transaction fail అయింది? మళ్లీ process చేయడానికి ఏ detail correct చేయాలి?",
        "कौन सा payment transaction fail हुआ? फिर process करने से पहले कौन सी detail ठीक करनी है?",
        "ఏ చెల్లింపు విఫలమైంది? మళ్లీ పంపడానికి ఏ వివరాన్ని సరిచేయాలి?",
        "कौन सा भुगतान विफल हुआ? दोबारा भेजने से पहले कौन सा विवरण सुधारना है?",
    ),
    "payment_meaning": (
        "You reported a failed payment transaction. This is distinct from initial bank-account verification; the precise error is not confirmed.",
        "మీరు payment transaction fail అయిందని చెప్పారు. ఇది initial bank verification కి వేరు; exact error ఇంకా తెలియదు.",
        "आपने payment transaction fail बताया। यह initial bank verification से अलग है; exact error अभी पता नहीं।",
        "చెల్లింపు విఫలమైందని చెప్పారు. ఇది ప్రారంభ ఖాతా పరిశీలనకు వేరు. అసలు కారణం తెలియదు.",
        "आपने भुगतान विफल होने की बात बताई। यह प्रारंभिक खाता जाँच से अलग है; सही कारण पता नहीं।",
    ),
}


def text(key, style):
    return COPY[key][
        {
            "en": 0,
            "te-en": 1,
            "hi-en": 2,
            "te": 3,
            "hi": 4,
            "te-hi": 3,
            "te-hi-en": 1,
        }.get(style, 0)
    ]


def ap_scope(history):
    s = " ".join(x["text"] for x in history)
    if re.search(
        r"telangana|tamil nadu|karnataka|kerala|maharashtra|odisha|delhi|తెలంగాణ|तेलंगाना",
        s,
        re.I,
    ):
        return False
    return bool(
        re.search(
            r"andhra\s*pradesh|ఆంధ్ర\s*ప్రదేశ్|ఆంధ్రప్రదేశ్|आंध्र\s*प्रदेश|\bAP\b|jnanabhumi|జ్ఞానభూమి|ज्ञानभूमि",
            s,
            re.I,
        )
    )


def payment_case(history):
    s = " ".join(x["text"] for x in history)
    return (
        ap_scope(history)
        and bool(
            re.search(r"scholarship|స్కాలర్.?షిప్|छात्रवृत्ति|jnanabhumi", s, re.I)
        )
        and bool(
            re.search(
                r"payment\s+(?:transaction\s+)?(?:failed|failure)|failed\s+(?:payment|transaction)|transaction\s+failed|payment\s+fail|చెల్లింపు విఫల|भुगतान विफल",
                s,
                re.I,
            )
        )
    )


def guidance(
    history, style, guard, bank, service, field, steps, final, meaning, officer
):
    """Only deterministic source-backed actions for the scoped AP pilot.
    Unknown jurisdiction uses generic V5 unless explicitly labelled conditional.
    """
    from .workflow_guard import has, ADDRESS

    s = " ".join(x["text"] for x in history)
    sources = []
    if payment_case(history) and not bank:
        return (
            [text("payment", style)],
            text("payment_target", style),
            text("payment_meaning", style),
            True,
            ["go", "jnana"],
        )
    if bank and ap_scope(history):
        checks = bank["checks"]
        val = lambda k: checks.get(k, {}).get("value")
        issue = any(
            val(k) == "not_confirmed" for k in ("bank_name", "bank_active", "bank_ifsc")
        )
        if issue:
            # Only a confirmed wrong entered field makes the fresh correction relevant; the step is conditional.
            if (
                val("bank_name") == "not_confirmed"
                or val("bank_ifsc") == "not_confirmed"
            ):
                steps = [text("fresh", style), *steps]
                sources += ["jnana", "student"]
        elif val("bank_npci") != "confirmed" and (
            all(
                val(k) == "confirmed" for k in ("bank_name", "bank_active", "bank_ifsc")
            )
            or bank["explain"]
            or val("bank_npci") == "missing"
        ):
            # Missing mapping must be explicitly reported; a bare 'no' is unknown in V5.
            missing = val("bank_npci") == "missing"
            steps = [
                text("mapping_fix" if missing else "mapping_check", style),
                steps[0],
            ]
            sources += ["uidai", "my", "npci", "go", "jnana"]
        else:
            sources += ["go", "jnana"]
        return steps, final, meaning, officer, list(dict.fromkeys(sources))
    if has(ADDRESS, field) and re.search(
        r"income certificate|income\s*certificate|ఆదాయ\s*(?:ధృవ|సర్టిఫి)|आय प्रमाण",
        s,
        re.I,
    ):
        # AP pilot, explicitly conditional if no jurisdiction given; avoid borrowing rules for other named states.
        if not ap_scope(history) and re.search(
            r"telangana|tamil nadu|karnataka|kerala|maharashtra|odisha|delhi|తెలంగాణ|तेलंगाना",
            s,
            re.I,
        ):
            return steps, final, meaning, officer, []
        if ap_scope(history):
            # No generated procedural claims in the AP address workflow.
            if guard.get("address_difference_reported"):
                if guard.get("new_address_proof_unavailable"):
                    from .workflow_guard import HANDOFF

                    steps = [
                        (
                            HANDOFF[style][0]
                            if guard.get("owner_confirmation_unavailable")
                            and guard.get("rent_agreement_unavailable")
                            else text("address_field", style)
                        )
                    ]
                    if steps[0] != text("address_field", style):
                        steps.append(text("address_field", style))
                else:
                    steps = [text("address_docs", style), text("address_field", style)]
            else:
                steps = [
                    text("address_notice", style),
                    text("address_docs", style),
                    text("address_field", style),
                ]
            sources = ["ap_seva", "ap_manual"]
            officer = True
            # Keep the V5 personalized handoff only where it is deterministic; otherwise use a safe target.
            if not guard.get("new_address_proof_unavailable") or not guard.get(
                "owner_confirmation_unavailable"
            ):
                final = text("address_target", style)
        elif guard.get("address_difference_reported"):
            # Helpful source link for the pilot without asserting that the citizen is in AP.
            steps = [*steps[:2], text("address_unknown", style)]
            sources = ["ap_seva", "ap_manual"]
    return steps, final, meaning, officer, sources
