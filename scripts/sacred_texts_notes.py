"""Original Mental Bunker notes for V-08. No modern copyrighted commentary."""

from __future__ import annotations

COLLECTION_WHY = [
    "A sacred text is a book people still open when the lights fail and when they do not. The King James Bible, the 1917 Jewish Publication Society Torah, a pre-1931 English Quran, and the older books that sat beside those canons are still the sentences a household reaches for at a birth, a funeral, a Sabbath, a fast, or a long evening. Useful when the power is out, because none of this needs a login. Fine to read on a normal Tuesday, which is the better test.",
    "This shelf is counted plainly. Sixty-six King James books. Five books of the Torah in the 1917 JPS English. The Quran in Marmaduke Pickthall’s 1930 English, The Meaning of the Glorious Koran, gathered into twelve reading parts. Then the 1611 King James Apocrypha, 1 Enoch, Jubilees, 2 Enoch, and six early Christian writings that never entered the later canon. Last, an original Mental Bunker companion on the Gospel of Judas and the Nag Hammadi library, because those modern manuscript finds are still under copyright in the translations people usually meet.",
]

COLLECTION_CANON = (
    "Work count: 66 King James books + 5 JPS 1917 Torah books + 12 Quran parts "
    "+ 12 King James Apocrypha works + 1 Enoch + Jubilees + 2 Enoch + 6 early Christian writings "
    "+ 1 original companion guide = 105. The Quran is complete, all 114 surahs, printed as twelve parts "
    "so the shelf stays readable and the PDF build stays practical. Nearby books left out: 3 and 4 Maccabees, "
    "Psalm 151, the Testaments of the Twelve Patriarchs, 3 Enoch, and the rest of the Nag Hammadi library as hosted translations. "
    "Modern copyrighted Bibles and the 2006 National Geographic Gospel of Judas translation are not here."
)

COLLECTION_SOURCE = (
    "King James Bible and 1611 Apocrypha: Project Gutenberg eBooks #10 and #124, U.S. public-domain transcriptions "
    "of the 1611/1769 English Bible, with Gutenberg headers, footers, licenses, and trademarks removed. "
    "Torah: Jewish Publication Society, The Holy Scriptures According to the Masoretic Text (Philadelphia, 1917), "
    "from the Wikisource transcription of that edition. Quran: Marmaduke Pickthall, The Meaning of the Glorious Koran (1930), "
    "taken only from the Pickthall lines in Project Gutenberg eBook #16955; the Yusuf Ali (1934) and Shakir lines in that file are not used. "
    "1 Enoch: R. H. Charles, The Book of Enoch (SPCK, 1917), Project Gutenberg eBook #77935, translation only. "
    "Jubilees: R. H. Charles, The Book of Jubilees, from the 1913 Oxford Apocrypha and Pseudepigrapha as transcribed by CCEL. "
    "2 Enoch: the complete English Secrets of Enoch as printed in The Forgotten Books of Eden (1928), a pre-1931 public-domain text "
    "in the Morfill tradition; Charles edited the 1896 and 1913 scholarly editions. "
    "Didache: Ante-Nicene Fathers, Volume VII (1886), M. B. Riddle’s translation. "
    "Epistle of Barnabas and Shepherd of Hermas: Roberts, Donaldson, and Crombie, Ante-Nicene Christian Library, Volume I (1870), "
    "Project Gutenberg eBook #77576. Gospel of Peter, Protevangelium of James, and Infancy Gospel of Thomas: M. R. James, "
    "The Apocryphal New Testament (Oxford, 1924), Wikisource transcription. "
    "The Gospel of Judas and Nag Hammadi companion is original Mental Bunker writing. No NIV, ESV, or other modern copyrighted translation is hosted. "
    "Shelf notes, page design, and this footer are original Mental Bunker writing."
)

HUB_SUBTITLE = "Five shelves · Web + print-ready PDF"
ZIP_LABEL = "Download Sacred Texts (ZIP)"
ZIP_NOTE = (
    "105 individual PDFs, a README, and a manifest. The five omnibus volumes are separate files, "
    "so the ZIP stays one copy of each work."
)

SHELVES = [
    {
        "id": "kjv",
        "title": "The Holy Bible — King James Version",
        "blurb": "All 66 canonical books, 1611/1769 King James English. One page and one PDF per book, plus Old Testament and New Testament omnibus volumes.",
    },
    {
        "id": "torah",
        "title": "The Torah — JPS 1917",
        "blurb": "Genesis through Deuteronomy in the 1917 Jewish Publication Society English, with the Hebrew book names. Torah omnibus included.",
    },
    {
        "id": "quran",
        "title": "The Quran — Pickthall 1930",
        "blurb": "All 114 surahs in Marmaduke Pickthall’s 1930 English, The Meaning of the Glorious Koran, in twelve reading parts plus a complete omnibus.",
    },
    {
        "id": "apocrypha",
        "title": "Non-Canonical & Apocryphal Scriptures",
        "blurb": "The 1611 King James Apocrypha, 1 Enoch, Jubilees, 2 Enoch, and six early Christian writings in pre-1931 English.",
    },
    {
        "id": "companion",
        "title": "Modern Manuscript Discoveries",
        "blurb": "An original Mental Bunker companion on the Gospel of Judas and the Nag Hammadi library. History and contents, not a copyrighted translation.",
    },
]


def kjv_why(title: str, testament: str) -> list[str]:
    return [
        f"{title} is one book of the King James Bible, the English text that taught generations how a sentence can sound like a vow. Read it as literature if you want. Read it as scripture if that is why you came. Either way, keep a clean copy.",
        f"This page is the complete {testament} book, King James Version, public domain in the United States. The note is ours. The verses are the 1611/1769 English.",
    ]


def torah_why(english: str, hebrew: str) -> list[str]:
    return [
        f"{english}, called {hebrew} in the synagogue reading, is one of the Five Books of Moses. The 1917 JPS English is the translation American Jewish communities carried for decades: close to the Hebrew, plain enough for a kitchen table.",
        "This page is the complete book. The weekly portion names are not printed here. The verses are.",
    ]


def quran_why(part: int, start: int, end: int) -> list[str]:
    return [
        f"Part {part} of the Quran holds surahs {start} through {end} in Marmaduke Pickthall’s 1930 English. Pickthall called the book The Meaning of the Glorious Koran, because he did not claim that English could replace the Arabic. The English is still a complete reading text.",
        "Each surah keeps its number, its traditional name, and its verses. The twelve parts are a reading convenience. The omnibus is the whole book.",
    ]


WHY = {
    "1-esdras": [
        "1 Esdras retells the last kings of Judah, the exile, and the return, with the famous contest of the three bodyguards over what is strongest. It sat in the 1611 King James Apocrypha.",
        "Read it beside Ezra if you want the overlap. This page is the complete King James text.",
    ],
    "2-esdras": [
        "2 Esdras is a late apocalypse: visions, an eagle, a man from the sea, and a scribe who is told to write the books again. It is not the same book as canonical Ezra.",
        "The King James Apocrypha printed it. This page is that complete English.",
    ],
    "tobit": [
        "Tobit is a household story with a long road, a fish, a demon, and a marriage. It is also a book about burying the dead when that work is dangerous.",
        "The 1611 King James Apocrypha carried it. This page is the complete text.",
    ],
    "judith": [
        "Judith walks into an enemy camp with a plan and a prayer. The book is short, fierce, and still argued over.",
        "This page is the complete King James Apocrypha text.",
    ],
    "rest-of-esther": [
        "The Rest of Esther is the Greek addition the Hebrew book does not carry: prayers, edicts, and a dream. The 1611 King James Bible printed it with the Apocrypha.",
        "This page is that complete addition.",
    ],
    "wisdom-of-solomon": [
        "Wisdom of Solomon talks like Proverbs that has read Greek philosophy. It praises wisdom, mocks idols, and tells the Exodus again as a lesson.",
        "This page is the complete King James Apocrypha text.",
    ],
    "sirach": [
        "Sirach, also called Ecclesiasticus, is a long book of household and civic advice. It includes the famous praise of famous men.",
        "The prologue is printed with the book, as the King James Apocrypha printed it.",
    ],
    "baruch": [
        "Baruch is a short book of confession, wisdom, and comfort, written in the voice of Jeremiah’s scribe. The King James Apocrypha also printed the Epistle of Jeremiah, sometimes as Baruch chapter 6.",
        "This page carries both: Baruch, then the Epistle of Jeremiah.",
    ],
    "prayer-of-manasseh": [
        "The Prayer of Manasseh is a short penitential prayer put in the mouth of a king remembered for other things. It is one page if you print small, and worth the page.",
        "This is the complete King James Apocrypha text.",
    ],
    "additions-to-daniel": [
        "The Additions to Daniel are the Song of the Three Holy Children, Susanna, and Bel and the Dragon. They sat in the Greek Daniel and in the 1611 King James Apocrypha.",
        "This page carries all three, complete.",
    ],
    "1-maccabees": [
        "1 Maccabees is history with a pulse: Antiochus, the temple, the revolt, and the brothers who kept a small nation from being edited out of the map.",
        "This page is the complete King James Apocrypha text.",
    ],
    "2-maccabees": [
        "2 Maccabees covers some of the same years as 1 Maccabees and then goes its own way: martyr stories, a shorter history, and a preface that admits it is an abridgment.",
        "This page is the complete King James Apocrypha text.",
    ],
    "1-enoch": [
        "1 Enoch is the old book of watchers, calendars, and a journey through the heavens. Jude quotes it. Ethiopia kept it in the canon. Most other churches did not.",
        "This page is R. H. Charles’s complete 1917 English, chapters 1 through 108.",
    ],
    "jubilees": [
        "Jubilees retells Genesis and the opening of Exodus on a calendar of jubilees. It is sometimes called Little Genesis. It cares about Sabbath, festivals, and the claim that the law is older than Sinai.",
        "This page is R. H. Charles’s complete English, all 50 chapters.",
    ],
    "2-enoch": [
        "2 Enoch, the Secrets of Enoch, is a later Enoch book: ten heavens, a tour of creation, and a last charge to the sons. It survived in Slavonic.",
        "This page is the complete English Secrets of Enoch as printed in 1928, a pre-1931 public-domain text.",
    ],
    "didache": [
        "The Didache, the Teaching of the Twelve Apostles, is a short church manual: two ways, baptism, fasting, the meal, traveling teachers, and a warning to stay awake.",
        "This page is the complete Ante-Nicene Fathers English of 1886.",
    ],
    "gospel-of-peter": [
        "The Gospel of Peter survives as a passion fragment found at Akhmim. It is not one of the four canonical Gospels. It is still one of the earliest uncanonical passion narratives we have.",
        "This page is M. R. James’s 1924 English of the surviving fragment.",
    ],
    "protevangelium-of-james": [
        "The Protevangelium, the Book of James, tells the birth of Mary and the birth of Jesus in stories the canonical Gospels do not carry. Later art borrowed from it freely.",
        "This page is M. R. James’s 1924 English, complete.",
    ],
    "infancy-gospel-of-thomas": [
        "The Infancy Gospel of Thomas is a set of childhood stories, some of them startling. It is not the Coptic Gospel of Thomas from Nag Hammadi.",
        "This page is M. R. James’s 1924 English of Greek Text A.",
    ],
    "epistle-of-barnabas": [
        "The Epistle of Barnabas is an early Christian letter that reads the Hebrew scriptures as Christian allegory and sets out a two-ways teaching. Ancient writers knew it. The later canon did not keep it.",
        "This page is the complete 1870 Ante-Nicene English.",
    ],
    "shepherd-of-hermas": [
        "The Shepherd of Hermas is a long book of visions, commandments, and similitudes. Some early churches read it as scripture. It is a window on second-century repentance and church life.",
        "This page is the complete 1870 Ante-Nicene English.",
    ],
    "gospel-of-judas-companion": [
        "The Gospel of Judas and the Nag Hammadi books are famous because they were lost, found, and then argued over. The popular translations people buy are modern and copyrighted. This page is an original Mental Bunker companion: dates, contents, and why the shelf stays copyright-clean.",
        "No modern translation is copied here. If you want the Coptic wording in English, you will need a licensed edition. If you want the history, start here.",
    ],
}


COMPANION_SECTIONS = [
    {
        "id": "why-a-guide",
        "label": "Why this is a guide",
        "paragraphs": [
            "Mental Bunker hosts complete public-domain texts when the English is old enough to be free in the United States. The Gospel of Judas, as the world met it in 2006, is not in that lane. The National Geographic translation and the scholarly editions around Codex Tchacos are modern copyrighted work. The same is true of the standard English versions of the Nag Hammadi library. Copying those pages would make this shelf unclean. So this work is a companion: original writing about the finds, the contents, and the early arguments, with no borrowed modern translation.",
            "That choice is practical. A reader can still learn what was found, when, and why Irenaeus spent ink on books he wanted rejected. A reader who needs the Coptic wording in English can buy or borrow a licensed edition. The Vault keeps the history without pretending a 2006 translation is a 1611 Bible.",
        ],
    },
    {
        "id": "nag-hammadi",
        "label": "Nag Hammadi, 1945",
        "paragraphs": [
            "In December 1945, near the town of Nag Hammadi in Upper Egypt, farmers looking for fertilizer uncovered a sealed jar. Inside were thirteen papyrus books, bound as codices, written in Coptic. The pages had been copied in the fourth century. The works themselves are older, many of them second- and third-century writings that circulated among Christians who did not all share one canon.",
            "The find mattered because it was a library, not a single lucky scrap. Before 1945, several of these titles were known mainly because opponents quoted them. After 1945, readers could see whole books. The codices moved through dealers, museums, and scholarly projects. A complete English edition of the library appeared in the later twentieth century. That edition, and the translations that followed, remain copyrighted. The discovery date and the list of titles do not.",
        ],
    },
    {
        "id": "thomas-philip-truth",
        "label": "Thomas, Philip, and Truth",
        "paragraphs": [
            "The Coptic Gospel of Thomas is a sayings book, not a birth-to-resurrection narrative. It opens by claiming secret sayings of the living Jesus, then strings logia: short teachings, riddles, and kingdom sayings. Some lines sit close to the canonical Gospels. Others do not. It is a different book from the Infancy Gospel of Thomas on the apocrypha shelf, which is a childhood narrative in Greek and Latin.",
            "The Gospel of Philip is a Valentinian teaching text. It talks about sacraments, names, bridal imagery, and the difference between appearance and reality. It is not a continuous life of Jesus. Readers who come looking for a lost biography usually leave with a theology notebook instead.",
            "The Gospel of Truth is a sermon or meditation, often linked with the school of Valentinus. It speaks of ignorance as a fog, of the Father as the one who makes that fog lift, and of joy when a person recognizes where they belong. Irenaeus knew a Gospel of Truth by name. The Nag Hammadi copy gave later readers a full text to set beside that notice.",
        ],
    },
    {
        "id": "judas",
        "label": "The Gospel of Judas",
        "paragraphs": [
            "The Gospel of Judas is a second-century dialogue in which Judas Iscariot is treated as the disciple who understands a private teaching. Irenaeus, writing around A.D. 180 in Against Heresies, already knew a Gospel of Judas and rejected it. For most of later history that notice was almost all anyone had.",
            "The modern story begins with Codex Tchacos, a Coptic papyrus codex that surfaced on the antiquities market in the late twentieth century. The manuscript was damaged by handling, humidity, and years in a safe-deposit box. Conservators and scholars reconstructed pages. In 2006 the National Geographic Society published an English translation and a documentary account of the recovery. That 2006 English is copyrighted. Mental Bunker does not host it.",
            "What a careful reader can say without copying that translation is still useful. The book presents conversations between Jesus and the disciples, with Judas as the figure who receives a cosmological teaching. It is not a fifth canonical Gospel. It is a window on one second-century Christian group’s reading of Judas, the stars, and salvation. The papyrus is a physical object with a chain of custody. The 2006 book is a modern edition of that object.",
        ],
    },
    {
        "id": "irenaeus",
        "label": "How Irenaeus answered",
        "paragraphs": [
            "Irenaeus of Lyons wrote Against Heresies because he believed some teachers were using secret books to redraw the Christian story. He listed titles, summarized teachings, and argued that the church’s public rule of faith was older and safer than a private revelation. He named a Gospel of Judas. He also discussed groups he called Gnostic, and he treated their cosmologies as inventions.",
            "His tone is not gentle. He was a bishop arguing for a canon and a creed in a century when both were still being settled in practice. Later readers can dislike his heat and still use his book as evidence: these other gospels existed, they had readers, and they were contested in real time. The Nag Hammadi jar did not invent that argument. It supplied the missing books.",
        ],
    },
    {
        "id": "how-to-read",
        "label": "How to use this shelf",
        "paragraphs": [
            "Read the King James Bible, the JPS Torah, and Pickthall’s Quran as complete texts. Read the Apocrypha and the early Christian writings as books that real communities kept, even when later lists closed. Read this companion when a headline says a lost gospel has rewritten history. Headlines like that sentence. Manuscripts are slower, and more interesting.",
            "If a page on this site ever offers you a modern copyrighted scripture translation, it does not belong here. The rule is simple because the shelf is public. Pre-1931 English, or original Mental Bunker writing. Nothing in between.",
        ],
    },
]
