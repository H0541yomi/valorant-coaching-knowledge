"""Find ranks explicitly tied to a coached or analyzed player in public metadata."""
import re

TIER = r"(?:iron|bronze|silver|gold|plat(?:inum)?|diamond|asc(?:endant)?|imm(?:ortal)?)(?:\s*[123])?|radiant"
PLACEMENT = r"rank\s*#?\s*[1-9]\d{0,3}"
LABEL = rf"(?P<label>\b(?:{PLACEMENT}|{TIER})\b)"
SUBJECT = r"(?:player|student|duelist|initiator|controller|sentinel|smokes|jett|raze|reyna|neon|yoru|clove|omen|chamber|viper|fade|sova|cypher|sage|killjoy|phoenix|waylay|iso|skye|kayo|breach|brimstone|astra|deadlock|tejo|gekko|harbor|vyse|veto|hush|main)"
CONTEXTS = [
    rf"\b(?:he|she)(?:'s| is)\s+{LABEL}",
    rf"\b(?:review(?:ing|ed)?|coaching|coached|coach|vod review of|(?:private )?coaching session with)\s+(?:(?:a|an|this|the)\s+)?(?:\d+ year old )?{LABEL}(?=\s+(?:{SUBJECT}|radiant|who|na player|on\b|game\b))",
    rf"\b(?:review(?:ing|ed)?|coached|coaching)\s+(?:a |an )?{SUBJECT}\s+{LABEL}\s+game\b",
    rf"\bthis\s+{LABEL}\s+(?:has|does|doesn't|plays|thinks|needs|is|was|can't|wants|{SUBJECT}\s+(?:thinks|wants|needs|can't|has|is|was|could))\b",
    rf"{LABEL}\s+(?:valorant\s+)?(?:{SUBJECT}\s+)?vod review\b",
    rf"\b(?:student(?:'s)? gameplay|(?:new )?{SUBJECT} player|student|player)\s+(?:is (?:a |an )?|in |stuck in ){LABEL}",
    rf"\b(?:my |this )?(?:student|player)\s+(?:ranked up|climbed) from .{{1,24}}? to {LABEL}",
    rf"\b(?:he|she|they) ranked up from .{{1,24}}? to {LABEL}",
    rf"\b(?:i )?coached (?:this |a |an )?player from {LABEL} to\b",
    rf"^{LABEL}\s+(?:player|radiant)\s+(?:could|gets|struggles|wants|needs)\b",
    rf"\b(?:coaching|reviewing|coached)\s+(?:an? )?{LABEL}(?:\s*$|\s+leaderboard\b)",
    rf"\b(?:my |this )?student (?:is |currently |reached |has reached )(?:in )?{LABEL}\b",
]
PATTERNS = [re.compile(pattern, re.I) for pattern in CONTEXTS]
REJECT_BEFORE = re.compile(r"\b(?:would be|could be|should be|used to be|would hit|aspiring|goal is|trying to reach|rank up to|journey to|road to|how to be|to hit|like|last act's|former|if)\s+(?:a |an )?$", re.I)
REJECT_AFTER = re.compile(r"^\s*(?:coach(?:ing)?\b|guide\b|tips?\b|if\b|or\b|and (?:an? )?(?:iron|bronze|silver|gold|plat|diamond|ascendant|immortal|radiant)\b)", re.I)


def normalize_rank(label):
    """Spell out abbreviations, retain divisions and distinguish leaderboard positions."""
    number = re.search(r"\d+",label)
    if label.lower().startswith("rank"):
        return "Rank " + number.group() + " leaderboard"
    tier = re.match(r"[A-Za-z]+",label).group().title()
    tier = {"Plat":"Platinum","Asc":"Ascendant","Imm":"Immortal"}.get(tier,tier)
    return tier + (" " + number.group() if number else "")


def parse_subject_rank(text):
    """Accept a rank only in a subject-specific phrase and defer ambiguous ranks."""
    cleaned = re.sub(r"https?://\S+|#\w*[a-zA-Z]\w*", " ",text.replace("’","'"))
    cleaned = " ".join(cleaned.split())
    found = []
    for pattern in PATTERNS:
        for match in pattern.finditer(cleaned):
            before = cleaned[:match.start("label")]
            after = cleaned[match.end("label"):]
            if REJECT_BEFORE.search(before) or REJECT_AFTER.search(after):
                continue
            found.append(normalize_rank(match["label"]))
    placements = {label for label in found if label.endswith(" leaderboard")}
    if len(placements)==1 and all(label=="Radiant" or label in placements for label in found):
        return next(iter(placements))
    return found[0] if len(set(found))==1 else None


def player_rank(title, description):
    """Prefer a subject-specific title, using the description for added precision."""
    if re.search(r"analy[sz]ing my gameplay|guess (?:your|the) rank|reverse coaching",description,re.I):
        return "unknown","none"
    title_rank = parse_subject_rank(title)
    description_rank = parse_subject_rank(description)
    if title_rank and description_rank and description_rank.startswith(title_rank+" "):
        return description_rank,"description"
    if title_rank and description_rank and title_rank!=description_rank and not (
            title_rank.startswith(description_rank+" ") or title_rank.endswith(" leaderboard") and description_rank=="Radiant"):
        return "unknown","none"
    if title_rank:
        return title_rank,"title"
    if description_rank:
        return description_rank,"description"
    return "unknown","none"
