import random

NAME_DATABASES = {
    "usa": {
        "first": [
            "aiden", "caleb", "elijah", "isaac", "jacob", "logan", "mason",
            "noah", "owen", "benjamin", "carter", "daniel", "ethan", "gavin",
            "hunter", "ian", "jason", "kyle", "liam", "nathan", "oliver",
            "parker", "quinn", "ryan", "samuel", "tristan", "ulysses",
            "vincent", "william", "xavier", "yosef", "zachary", "abigail",
            "brenda", "carolyn", "diana", "elaine", "faith", "gina",
            "heather", "irene", "julie", "karen", "linda", "megan",
            "nicole", "olga", "patricia", "rachel", "susan", "tamara",
            "ursula", "vanessa", "wendy", "yolanda", "zara",
        ],
        "last": [
            "anderson", "bennett", "collins", "davis", "edwards", "foster",
            "graham", "harris", "irving", "jenkins", "kennedy", "lawson",
            "murphy", "nelson", "ortiz", "powell", "quinn", "roberts",
            "simmons", "tucker", "underwood", "vaughn", "wallace", "young",
            "abbott", "barker", "caldwell", "dunn", "ellis", "fletcher",
            "goodman", "hayes", "ingram", "johnston", "knight", "lambert",
            "mccoy", "newman", "obrien", "patterson", "riley", "sutton",
            "thorn", "valdez", "webb", "xavier", "yates", "zimmerman",
        ],
    },
    "uk": {
        "first": [
            "alfie", "archie", "billy", "callum", "darren", "elliot",
            "finley", "grayson", "harvey", "isaiah", "jenson", "kian",
            "lewis", "muhammad", "neil", "oscar", "piers", "ralph",
            "sebastian", "toby", "ulric", "victor", "winston", "xander",
            "yannick", "zayn", "alana", "bethany", "caitlin", "demi",
            "emma", "faye", "georgia", "hollie", "india", "jasmine",
            "kayleigh", "leanne", "megan", "naomi", "olivia", "poppy",
            "rebecca", "sian", "tanya", "una", "victoria", "whitney",
            "xena", "yasmin", "zoe",
        ],
        "last": [
            "adams", "baker", "clarke", "davies", "edwards", "foster",
            "graham", "hall", "irvine", "jenkins", "kelly", "lawrence",
            "mitchell", "nelson", "oliver", "palmer", "quincy", "roberts",
            "stevens", "turner", "underwood", "vaughn", "ward", "young",
            "armstrong", "barclay", "campbell", "duncan", "ellis", "fraser",
            "gibson", "harrison", "ingram", "jackson", "kerr", "lynch",
            "mackenzie", "nash", "oakley", "patterson", "reid", "sinclair",
            "thomson", "urquhart", "valentine", "wallace", "wilson", "york",
        ],
    },
    "canada": {
        "first": [
            "adrien", "benoit", "chloe", "dominique", "emilie", "felix",
            "gabrielle", "hugo", "isabelle", "jacques", "katherine", "louis",
            "manon", "nicolas", "olivier", "pierre", "remy", "sophie",
            "theo", "ulysse", "victor", "william", "xavier", "yannick",
            "zoe", "alexis", "bianca", "celeste", "danika", "elodie",
            "francois", "genevieve", "henri", "inez", "juliette", "kiara",
            "leon", "marc", "noemie", "odele", "pascale", "raoul", "simone",
            "tristan", "ursule", "vivienne", "yves", "zacharie",
        ],
        "last": [
            "tremblay", "gagnon", "roy", "bouchard", "gauthier", "morin",
            "lavoie", "fortin", "gagne", "belanger", "pelletier", "cote",
            "dubois", "levesque", "bergeron", "cloutier", "desjardins",
            "poulin", "caron", "dion", "lacroix", "michaud", "paquet",
            "riviere", "simard", "tardif", "verret", "allard", "beaudoin",
            "charron", "dumont", "emond", "frenette", "girard", "hubert",
            "jolin", "lambert", "martin", "nadeau", "ouellet", "provencher",
            "rocheleau", "savard", "therrien", "vaillancourt", "abel",
            "bisson", "champagne", "duval", "etienne",
        ],
    },
    "europe": {
        "first": [
            "alexander", "beatrice", "carlo", "daria", "elias", "federico",
            "greta", "hans", "ingrid", "johannes", "katarina", "lennart",
            "matteo", "niklas", "olivia", "philipp", "quentin", "raphael",
            "sofia", "thomas", "ulrike", "viktoria", "walter", "xenia",
            "yannick", "zara", "andreas", "brigitte", "christian", "daniela",
            "emil", "frank", "gabriela", "heinrich", "isabella", "jonas",
            "karl", "laura", "martin", "natalia", "olaf", "petra", "rainer",
            "sabine", "tobias", "ursula", "verena", "werner", "yasmin",
            "annika", "bernhard", "claudia", "dietrich", "elena", "friedrich",
            "gerhard", "helga", "ilona", "jens", "karin", "ludwig", "marie",
            "norbert", "ottilie", "paul", "renate", "stefan", "ulrich",
            "waltraud", "yvonne",
        ],
        "last": [
            "schmidt", "muller", "weber", "fischer", "meyer", "wagner",
            "becker", "schulz", "hoffmann", "schafer", "koch", "bauer",
            "richter", "klein", "wolf", "schroder", "neumann", "schwarz",
            "zimmermann", "braun", "kruger", "hofmann", "hartmann", "lange",
            "schmitt", "werner", "schmitz", "krause", "meier", "lehmann",
            "maier", "hass", "hermann", "konig", "walter", "mayer", "huber",
            "kaiser", "fuchs", "peters", "lang", "scholz", "moller", "weiss",
            "jung", "hahn", "vogel", "friedrich", "gross", "berger",
        ],
    },
    "asia": {
        "first": [
            "akiko", "bao", "chen", "daiki", "emi", "fang", "gita", "haruki",
            "indra", "jiaxing", "kaori", "li", "min", "naomi", "oishi",
            "prajakta", "qi", "raj", "sakura", "takeshi", "ume", "varun",
            "wei", "xia", "yuki", "zhang", "aman", "bishal", "chitra",
            "devi", "eren", "farah", "gaurav", "hina", "ishan", "jaya",
            "kiran", "lina", "manju", "niraj", "ojas", "preeti", "ravi",
            "sana", "tanvi", "umesh", "vani", "wan", "xinyi", "zara",
        ],
        "family": [
            "wang", "zhang", "kim", "park", "singh", "chen", "yang",
            "huang", "zhou", "wu", "xu", "sun", "ma", "zhu", "hu", "guo",
            "lin", "he", "gao", "luo", "zheng", "liang", "song", "tang",
            "deng", "feng", "zeng", "xiao", "cheng", "cai", "pan", "yuan",
            "yu", "wei", "dong", "shen", "qiu", "jiang", "qin", "fang",
            "gu", "shi", "jiao", "wen", "ren", "xiang", "bai", "meng",
            "long", "mei", "qian", "lei", "dai", "du", "shao", "zhan",
            "ruan", "qiao", "yan", "zhao", "cao",
        ],
    },
}

# Geographic term per region (used instead of a person's name)
GEO_TERMS = {
    "usa": ["USA", "United States", "American"],
    "uk": ["UK", "United Kingdom", "British"],
    "canada": ["Canada", "Canadian"],
    "europe": ["Europe", "European"],
    "asia": ["Asia", "Asian"],
}

# Query templates that reliably land on pages publishing many emails.
# {geo} is replaced with a geographic term.
QUERY_TEMPLATES = [
    "{geo} member directory",
    "{geo} association member directory",
    "{geo} chamber of commerce directory",
    "{geo} business directory contact",
    "{geo} staff directory",
    "{geo} contact directory email",
    "{geo} association members list",
    "{geo} organization directory contact",
    "{geo} supplier directory",
    "{geo} partner directory",
    "{geo} board of directors contact",
    "{geo} committee members email",
    "{geo} trade association members",
    "{geo} professional association directory",
    "{geo} nonprofit directory contact",
    "{geo} government directory email",
    "{geo} university staff directory",
    "{geo} chamber member list",
]


def make_name_query(region: str, mode: str = "full") -> dict:
    """
    Pick a geographic term for the region and build a directory-focused
    search query. 'mode' is kept for API compatibility and does not affect
    the query (names are no longer used to build the query).
    """
    region_key = (region or "usa").lower()
    geo = random.choice(GEO_TERMS.get(region_key, GEO_TERMS["usa"]))
    template = random.choice(QUERY_TEMPLATES)
    query = template.format(geo=geo)
    return {
        "region": region_key,
        "mode": mode,
        "query": query,
    }