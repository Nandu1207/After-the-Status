"""Evidence-based guard for reported bank verification failures, not scheme rules.
Only citizen text establishes checks. NPCI explanation is based on NPCI APB SOP:
https://www.npci.org.in/pdf/nach/notofied-document/aadhaar_payments_bridge_%28apb%29_system-sop_v3_0_1.pdf
Applicability to the citizen's particular scheme is NOT established here.
"""

import re
from .workflow_guard import has

BANK = r"bank|బ్యాంక్|బ్యాంకు|బాంక్|बैंक"
VERIFY = r"verification|verify|వెరిఫికేషన్|పరిశీలన|सत्यापन|वेरिफिकेशन"
FAIL = r"fail|failed|failure|విఫల|फेल|असफल"
SCHOLAR = r"scholarship|స్కాలర్.?షిప్|छात्रवृत्ति|स्कॉलरशिप"
NAME = r"\bname(?:s)?\b|పేరు|పేర్లు|नाम"
ACTIVE = r"\bactive\b|యాక్టివ్|సక్రియ|एक्टिव|सक्रिय"
IFSC = r"\bifsc\b|ఐఎఫ్.?ఎస్.?సీ|आईएफएससी"
NPCI = r"\bnpci\b|ఎన్.?పీ.?సీ.?ఐ|एनपीसीआई"
MATCH = r"\bsame\b|\bmatch(?:es|ing)?\b|\bcorrect\b|\bokay\b|సేమ్|మ్యాచ్|కరెక్ట్|ఒకే|సరైన|సరిగ్గా|సరిపోత|सही|एक ही|मेल|मैच"
NEG = r"\b(?:no|not|never|wrong|different|inactive|closed|mismatch|incorrect|don.t|haven.t|didn.t)\b|లేదు|లేవు|కాదు|తప్పు|వేరు|అవ్వలేదు|సరిపోలలేదు|చేయలేదు|చేయించలేదు|नहीं|गलत|अलग|बंद"
UNKNOWN = r"not checked|haven.t checked|didn.t check|not sure|don.t know|do not know|not sure|don.t understand|what (?:is|does)|meaning|తెలియదు|చెక్ చేయలేదు|check చేయలేదు|check చేయించలేదు|అర్థం కాలేదు|అంటే ఏం|అంటే ఏంటి|అంటే ఏంటో|नहीं पता|समझ नहीं|क्या मतलब|क्या है"
DETAIL_NONE = r"only|nothing else|no (?:other |further |exact )?(?:reason|details|message)|మాత్రమే|ఇంకేం|ఇంకా ఏమీ|reason ఇవ్వలేదు|सिर्फ|केवल|और कुछ नहीं|कारण नहीं"
YES = r"^\s*(?:yes|yeah|yep|అవును|हाँ|हां|जी हाँ)[.!। ]*$"
NO = r"^\s*(?:no|nope|లేదు|కాదు|नहीं|नही)[.!। ]*$"
TOPICS = {
    "bank_name": NAME,
    "bank_active": ACTIVE,
    "bank_ifsc": IFSC,
    "bank_npci": NPCI,
}


def is_bank_case(history):
    return any(
        has(BANK, t["text"]) and has(VERIFY, t["text"]) and has(FAIL, t["text"])
        for t in history
    )


def bank_topic(q):
    return next(
        (k for k, p in reversed(list(TOPICS.items())) if has(p, q)),
        "bank_reason" if has(r"reason|detail|కారణ|రిజన్|कारण|वजह", q) else "",
    )


def progress(history, old):
    """Maintain check outcomes and originating turns; never infer failure cause."""
    state = {k: dict(v) for k, v in old.get("bank_checks", {}).items()}
    last = history[-1]["text"]
    n = len(history)
    if old.get("bank_last_processed") == n:
        return state

    def set_(key, value):
        state[key] = {"value": value, "turn": n}

    if has(DETAIL_NONE, last) and (
        has(VERIFY, last) or has(r"reason|కారణ|రిజన్|कारण|वजह", last)
    ):
        set_("bank_reason", "unavailable")
    prev = bank_topic(old.get("last_question", ""))
    if has(YES, last) and prev in TOPICS:
        set_(prev, "confirmed")
    if has(NO, last) and prev in TOPICS:
        set_(prev, "not_confirmed" if prev != "bank_npci" else "unknown")
    if (
        prev in TOPICS
        and has(UNKNOWN, last)
        and not any(has(p, last) for p in TOPICS.values())
    ):
        set_(prev, "unknown")
    if has(NO, last) and prev == "bank_reason":
        set_(prev, "unavailable")
    # Split contrasting clauses so a failed status cannot negate a confirmed check.
    for part in re.split(
        r"[.!?।,;\n]+|\bbut\b|\band\b|కానీ|అయినా|అలాగే|लेकिन|फिर भी|और",
        last,
        flags=re.I,
    ):
        for key, pattern in TOPICS.items():
            if not has(pattern, part) or (key == "bank_active" and has(NPCI, part)):
                continue
            if has(UNKNOWN, part):
                set_(key, "unknown")
                continue
            if has(NEG, part):
                set_(key, "unknown" if key == "bank_npci" else "not_confirmed")
                continue
            if (
                (key == "bank_active" and not has(NPCI, part) and has(ACTIVE, part))
                or (key != "bank_active" and has(MATCH, part))
                or (key == "bank_npci" and has(ACTIVE, part))
            ):
                set_(key, "confirmed")
    if (
        has(NPCI, last)
        and not has(UNKNOWN, last)
        and has(
            r"(?:mapping|seeding).{0,35}(?:missing|not seeded|not linked|wrong bank|inactive)|(?:missing|wrong bank).{0,30}(?:mapping|seeding)|mapping లేదు|mapping తప్పు|मैपिंग नहीं है",
            last,
        )
    ):
        set_("bank_npci", "missing")
    # Explicit requests to explain NPCI must not be treated as a positive answer.
    if has(NPCI, last) and has(UNKNOWN, last):
        set_("bank_npci", "unknown")
    return state


# Each question requests a comparison/outcome, never an actual identifier.
TEXT = {
    "en": {
        "qs": [
            "Does the message give a specific reason for the bank verification failure, or only say it failed?",
            "Does the name entered in the application match the name in your bank records?",
            "Is the account active, as far as you know?",
            "Does the IFSC in your application match your current bank record?",
        ],
        "meaning": "Your application reports a bank verification failure. The exact cause is not established.",
        "checked": "You have already checked the name, account status and IFSC. The exact cause is still unknown.",
        "npci": "NPCI mapping helps route certain government payments using Aadhaar to the linked bank. It may not apply to your scheme; we do not know that it caused the failure.",
        "step": "Ask the scholarship support team for the specific bank verification error and whether NPCI mapping is relevant to your application. Do not change details until they confirm what failed.",
        "bank": "If the scheme confirms NPCI mapping is relevant, ask your bank to check the mapping status; do not share account identifiers here.",
        "final": "My application reports bank verification failed. Can you tell me which check failed, whether NPCI mapping applies to this scheme, and how to correct the issue or request re-verification?",
        "issue": "Ask the scholarship support team how to correct the reported detail through the official process; confirm before making changes.",
        "issues": {
            "bank_name": "The name comparison is not confirmed.",
            "bank_active": "The account status is not confirmed.",
            "bank_ifsc": "The IFSC comparison is not confirmed.",
        },
    },
    "te-en": {
        "qs": [
            "Bank verification failed అని మాత్రమే చూపిస్తుందా? ఏదైనా specific reason ఇచ్చారా?",
            "Application లో name, bank record లో name ఒకటేనా?",
            "మీకు తెలిసినంత వరకు bank account active గా ఉందా?",
            "Application లో IFSC code, bank record లో ఉన్న IFSC ఒకటేనా?",
        ],
        "meaning": "మీ scholarship application లో bank verification failed అని చూపిస్తోంది. అసలు కారణం ఇంకా తెలియదు.",
        "checked": "Name, account active status, IFSC మీరు ఇప్పటికే check చేశారు. అసలు కారణం ఇంకా తెలియదు.",
        "npci": "NPCI mapping అంటే కొన్ని government payments కోసం Aadhaar ద్వారా డబ్బు ఏ bank కి వెళ్లాలో గుర్తించే link. మీ scholarship కి ఇది వర్తిస్తుందో, ఇదే సమస్యో ఇంకా తెలియదు.",
        "step": "Scholarship helpdesk లో exact bank verification error ఏంటో, మీ scheme కి NPCI mapping వర్తిస్తుందో అడగండి. వాళ్లు confirm చేసే వరకు details మార్చకండి.",
        "bank": "మీ scheme కి NPCI mapping అవసరమని confirm చేస్తే, bank లో mapping status check చేయమని అడగండి. ఇక్కడ account numbers చెప్పొద్దు.",
        "final": "నా scholarship application లో bank verification failed అని చూపిస్తోంది. ఏ check fail అయింది? మా scheme కి NPCI mapping వర్తిస్తుందా? ఎలా correct చేయాలి లేదా మళ్లీ verify చేయించాలి?",
        "issue": "మీరు చెప్పిన detail ఎలా correct చేయాలో scholarship helpdesk లో అడగండి. Official process confirm అయ్యాకే మార్చండి.",
        "issues": {
            "bank_name": "Name match అయ్యిందో confirm కాలేదు.",
            "bank_active": "Account active గా ఉందో confirm కాలేదు.",
            "bank_ifsc": "IFSC match అయ్యిందో confirm కాలేదు.",
        },
    },
    "te": {
        "qs": [
            "బ్యాంకు పరిశీలన విఫలమైందని మాత్రమే ఉందా? కారణం కూడా ఇచ్చారా?",
            "దరఖాస్తులో పేరు, బ్యాంకు పత్రంలో పేరు ఒకటేనా?",
            "మీకు తెలిసినంత వరకు ఖాతా పనిచేస్తోందా?",
            "దరఖాస్తులో ఐఎఫ్‌ఎస్‌సీ కోడ్, బ్యాంకు పత్రంలో ఉన్న కోడ్ ఒకటేనా?",
        ],
        "meaning": "మీ ఉపకారవేతన దరఖాస్తులో బ్యాంకు పరిశీలన విఫలమైందని ఉంది. అసలు కారణం ఇంకా తెలియదు.",
        "checked": "పేరు, ఖాతా స్థితి, ఐఎఫ్‌ఎస్‌సీ కోడ్ ఇప్పటికే పరిశీలించారు. అసలు కారణం ఇంకా తెలియదు.",
        "npci": "ఎన్‌పీసీఐ మ్యాపింగ్ అంటే కొన్ని ప్రభుత్వ చెల్లింపులు ఆధార్ ద్వారా ఏ బ్యాంకుకు వెళ్లాలో గుర్తించే అనుసంధానం. మీ పథకానికి ఇది వర్తిస్తుందో, ఇదే సమస్యో ఇంకా తెలియదు.",
        "step": "ఉపకారవేతన సహాయ కేంద్రంలో ఏ పరిశీలన విఫలమైందో, మీ పథకానికి ఈ అనుసంధానం వర్తిస్తుందో అడగండి. నిర్ధారణ లేకుండా వివరాలు మార్చకండి.",
        "bank": "ఇది మీ పథకానికి వర్తిస్తే బ్యాంకులో అనుసంధానం స్థితి అడగండి. ఇక్కడ ఖాతా సంఖ్యలు చెప్పకండి.",
        "final": "నా ఉపకారవేతన దరఖాస్తులో బ్యాంకు పరిశీలన విఫలమైంది. ఏ పరిశీలన విఫలమైంది? ఈ అనుసంధానం మా పథకానికి వర్తిస్తుందా? ఎలా సరిచేయాలి లేదా మళ్లీ పరిశీలించాలి?",
        "issue": "మీరు తెలిపిన వివరాన్ని సరిచేసే అధికారిక విధానం గురించి ఉపకారవేతన సహాయ కేంద్రంలో అడగండి.",
        "issues": {
            "bank_name": "పేర్లు సరిపోతున్నాయో నిర్ధారణ కాలేదు.",
            "bank_active": "ఖాతా స్థితి నిర్ధారణ కాలేదు.",
            "bank_ifsc": "కోడ్ సరిపోతుందో నిర్ధారణ కాలేదు.",
        },
    },
    "hi-en": {
        "qs": [
            "सिर्फ bank verification failed दिख रहा है या कोई specific reason भी है?",
            "Application और bank record में name एक ही है?",
            "आपके हिसाब से bank account active है?",
            "Application का IFSC और bank record का IFSC एक ही है?",
        ],
        "meaning": "आपके scholarship application में bank verification failed दिख रहा है। सही कारण अभी पता नहीं है।",
        "checked": "आप name, account status और IFSC पहले ही check कर चुके हैं। सही कारण अभी पता नहीं है।",
        "npci": "NPCI mapping कुछ सरकारी payments के लिए Aadhaar के ज़रिए सही bank तक पैसे भेजने का link है। यह आपकी scheme पर लागू है या failure का कारण है, अभी पता नहीं।",
        "step": "Scholarship helpdesk से exact verification error और पूछें कि NPCI mapping इस scheme पर लागू है या नहीं। Confirm किए बिना details न बदलें।",
        "bank": "अगर scheme में NPCI mapping लागू है, तो bank से mapping status check करवाएँ। यहाँ account number न बताएं।",
        "final": "मेरे scholarship application में bank verification failed है। कौन सा check fail हुआ? क्या NPCI mapping लागू है? Correction या re-verification कैसे कराऊँ?",
        "issue": "Scholarship helpdesk से बताई गई detail को correct करने का official तरीका पूछें।",
        "issues": {
            "bank_name": "Name match confirm नहीं है।",
            "bank_active": "Account status confirm नहीं है।",
            "bank_ifsc": "IFSC match confirm नहीं है।",
        },
    },
    "hi": {
        "qs": [
            "क्या सिर्फ बैंक सत्यापन विफल लिखा है या कोई कारण भी दिया है?",
            "आवेदन और बैंक के रिकॉर्ड में नाम एक ही है?",
            "आपके अनुसार बैंक खाता चालू है?",
            "आवेदन और बैंक रिकॉर्ड में आईएफएससी कोड एक ही है?",
        ],
        "meaning": "आपके छात्रवृत्ति आवेदन में बैंक सत्यापन विफल दिख रहा है। सही कारण अभी पता नहीं है।",
        "checked": "आप नाम, खाते की स्थिति और आईएफएससी जाँच चुके हैं। सही कारण अभी पता नहीं है।",
        "npci": "एनपीसीआई मैपिंग कुछ सरकारी भुगतान आधार के ज़रिए सही बैंक तक पहुँचाने की व्यवस्था है। यह आपकी योजना पर लागू है या समस्या का कारण है, अभी पता नहीं।",
        "step": "छात्रवृत्ति सहायता केंद्र से सत्यापन विफल होने का सही कारण और इस व्यवस्था की आवश्यकता पूछें। पुष्टि के बिना जानकारी न बदलें।",
        "bank": "अगर यह व्यवस्था आपकी योजना पर लागू है, तो बैंक से उसकी स्थिति पूछें। यहाँ खाता संख्या न बताएं।",
        "final": "मेरे छात्रवृत्ति आवेदन में बैंक सत्यापन विफल है। कौन सी जाँच विफल हुई? क्या यह व्यवस्था लागू है? सुधार या दोबारा जाँच कैसे करवाऊँ?",
        "issue": "छात्रवृत्ति सहायता केंद्र से बताई गई जानकारी सुधारने का आधिकारिक तरीका पूछें।",
        "issues": {
            "bank_name": "नाम का मिलान निश्चित नहीं है।",
            "bank_active": "खाते की स्थिति निश्चित नहीं है।",
            "bank_ifsc": "कोड का मिलान निश्चित नहीं है।",
        },
    },
}
TEXT["te-hi"] = TEXT["te"]
TEXT["te-hi-en"] = TEXT["te-en"]
KEYS = ("bank_reason", "bank_name", "bank_active", "bank_ifsc")


def bank_decision(history, old, style, force=False):
    """One bounded investigation; handoff with specific questions, not invented fixes."""
    checks = progress(history, old)
    c = TEXT[style]
    last = history[-1]["text"]
    asked = set(old.get("bank_questions", []))
    last_topic = bank_topic(old.get("last_question", ""))
    if last_topic:
        asked.add(last_topic)
    is_scholar = any(has(SCHOLAR, t["text"]) for t in history)
    # This guard is scoped to the tested scholarship workflow.
    if not is_scholar:
        return None
    wants_explain = has(NPCI, last) and (has(UNKNOWN, last) or has(NEG, last))
    issue = next(
        (k for k in KEYS[1:] if checks.get(k, {}).get("value") == "not_confirmed"), None
    )
    ready = all(checks.get(k, {}).get("value") == "confirmed" for k in KEYS[1:])
    question = ""
    qkey = ""
    if not (force or ready or wants_explain or issue or old.get("plan_snapshot")):
        for k, q in zip(KEYS, c["qs"]):
            if k not in checks and k not in asked:
                question = q
                qkey = k
                asked.add(k)
                break
    meaning = c["checked"] if ready else c["meaning"]
    if issue:
        meaning += " " + c["issues"][issue]
    # NPCI is an optional possibility only, not a diagnosis or scheme requirement.
    if ready or wants_explain:
        meaning += " " + c["npci"]
    steps = [c["issue"]] if issue else [c["step"], c["bank"]]
    # Avoid falsely claiming a check failed if the citizen merely did not know.
    final = c["final"]
    if ready:
        checked_script = {
            "en": "My name, account status and IFSC have already been checked. ",
            "te-en": "Name, account active status, IFSC అన్నీ already check చేశాను. ",
            "te": "పేరు, ఖాతా స్థితి, ఐఎఫ్‌ఎస్‌సీ ఇప్పటికే పరిశీలించాను. ",
            "hi-en": "Name, account status और IFSC पहले ही check कर चुका/चुकी हूँ। ",
            "hi": "नाम, खाते की स्थिति और आईएफएससी पहले ही जाँच लिए हैं। ",
        }
        final = (
            checked_script.get(
                style,
                (
                    checked_script["te-en"]
                    if style == "te-hi-en"
                    else checked_script["te"]
                ),
            )
            + final
        )
    if checks.get("bank_npci", {}).get("value") == "confirmed" and not issue:
        steps = [c["step"]]
        done = {
            "en": "NPCI mapping was also reported active. ",
            "te-en": "NPCI mapping కూడా active అని మీరు చెప్పారు. ",
            "te": "ఎన్‌పీసీఐ అనుసంధానం పనిచేస్తోందని కూడా చెప్పారు. ",
            "hi-en": "आपने NPCI mapping भी active बताई है। ",
            "hi": "आपने एनपीसीआई व्यवस्था भी चालू बताई है। ",
        }
        meaning = (
            done.get(style, done["te-en"] if style == "te-hi-en" else done["te"])
            + meaning
        )
    return {
        "checks": checks,
        "asked": sorted(asked),
        "question": question,
        "qkey": qkey,
        "meaning": meaning,
        "steps": steps,
        "final": final,
        "explain": wants_explain,
        "explanation": c["npci"],
    }
