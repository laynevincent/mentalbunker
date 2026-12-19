"""Original Mental Bunker notes for V-07. Not part of the historical texts."""

COLLECTION_WHY = [
    "These are the papers a country keeps in the drawer marked important. A breakup letter with twenty-seven complaints. A first constitution that could not collect a tax. A second constitution that could, plus a Bill of Rights and seventeen later repairs. Eighty-five newspaper essays arguing for the new frame, and three essays arguing against it, because a shelf that only keeps the winning side is a pamphlet. Then Washington saying goodbye, Lincoln drawing a line, a two-minute speech at a cemetery, a compact signed on a ship, and a 1215 charter that English barons used to remind a king he was not the weather.",
    "Useful when the power is out, because none of this needs a login. Enjoyable on a normal Tuesday, because the sentences are still doing work. The notes on each page are ours. The documents are the documents: spelling left alone, clauses later amended still printed, grievances not trimmed for modern comfort. V-01 already carries the Declaration and the Constitution as one Vault sheet. This collection is the longer shelf around them, with a page and a PDF for each piece.",
]

COLLECTION_CANON = (
    "Work count: 8 charters and addresses + 85 Federalist essays + 3 Anti-Federalist counterpoints = 96. "
    "The Constitution page includes the Preamble, Articles I–VII, the Bill of Rights, and Amendments XI–XXVII with ratification dates. "
    "The Federalist is complete, Nos. 1 through 85. The Anti-Federalist shelf is three papers only: Brutus No. 1, Cato No. 3, and Federal Farmer Letter I. "
    "Nearby essays from those series are not on this shelf."
)

COLLECTION_SOURCE = (
    "Declaration, Constitution, Bill of Rights, Amendments XI–XXVII, Articles of Confederation, and the Emancipation Proclamation follow National Archives transcriptions, which are United States government works. "
    "The Federalist Papers follow Project Gutenberg eBook #1404, a U.S. public-domain text, with the Gutenberg header, footer, license, and trademark removed. "
    "Articles-era companions from the Avalon Project at Yale Law School supply the Mayflower Compact, Washington’s Farewell Address, and the Avalon English translation of Magna Carta (1215). "
    "Brutus No. 1 and Federal Farmer Letter I follow the Constitution Society transcriptions of the 1787–88 essays. Cato No. 3 follows the Documentary History transcription of the New-York Journal text, with the modern editorial insertion removed. "
    "The Gettysburg Address is the Bliss copy, the last copy in Lincoln’s hand and the one he signed and dated. "
    "No modern copyrighted commentary is included. Shelf notes, page design, and this footer are original Mental Bunker writing."
)

CORE = {
    "declaration-of-independence": {
        "why": [
            "The Declaration is a breakup letter with a bill of particulars. Twenty-seven grievances, then a promise, then the names. People quote the second sentence and skip the list. The list is the point: a government that forgets why it exists eventually gets a written complaint.",
            "Keep a clean copy. Paraphrase drifts, and so do uncles. The spelling is 1776. “Harrass” is not a typo we are allowed to fix.",
        ],
        "source": "National Archives transcription of the Stone engraving of the parchment Declaration. Spelling and punctuation follow that transcription. The document and the transcription are United States government works.",
    },
    "constitution-of-the-united-states": {
        "why": [
            "This is the chassis, the wiring, and twenty-seven field modifications. Articles I through VII are the 1787 machine. The Bill of Rights is the first set of limits the ratifying states asked for. Amendments XI through XXVII are later repairs, including the ones that ended slavery, widened the vote, and told Congress it could not give itself a raise before the next election.",
            "Clauses later changed are still printed, with the Archives notes left in place. A reference that quietly updates 1787 is not a reference. Searchers looking for the Bill of Rights will find it here, Amendments I through X, ratified December 15, 1791.",
        ],
        "source": "National Archives transcriptions of the 1787 parchment Constitution, the 1789 joint resolution and the Bill of Rights, and Amendments XI–XXVII, including the Archives’ notes on clauses later amendments changed. United States government works.",
    },
    "articles-of-confederation": {
        "why": [
            "Before the Constitution there was this: thirteen states in a league, a Congress that could ask for money and not compel it, and no president to blame. It won a war and then could not pay for one. Reading it is the fastest way to see what the 1787 convention was actually replacing.",
            "The National Archives transcript is the reading copy here. Articles I through XIII, complete.",
        ],
        "source": "National Archives transcript of the Articles of Confederation. United States government work.",
    },
    "washingtons-farewell-address": {
        "why": [
            "Washington’s last public letter to the country is a retirement notice with a warning label. Parties, permanent alliances, and the habit of treating the Union as optional. He had already done the hard part, which was leaving office when he could have stayed.",
            "The Avalon Project text is the 1796 address as printed, signed Geo. Washington.",
        ],
        "source": "Avalon Project transcription of Washington’s Farewell Address, 1796. The address is a U.S. public-domain work; this transcription follows the Avalon Project text.",
    },
    "emancipation-proclamation": {
        "why": [
            "On January 1, 1863, Lincoln declared free the enslaved people in the states still in rebellion, and opened the Union army to Black soldiers. It did not finish the job. The Thirteenth Amendment did. The Proclamation is the wartime hinge: after it, every Union advance enlarged the free country.",
            "The National Archives transcript is the complete proclamation, including the list of excepted places.",
        ],
        "source": "National Archives transcript of the Emancipation Proclamation, January 1, 1863. United States government work.",
    },
    "gettysburg-address": {
        "why": [
            "Two hundred seventy-two words, give or take a comma, depending on which copy you trust. This page uses the Bliss copy: the last one in Lincoln’s hand, the only one he signed and dated, and the text carved toward the Lincoln Memorial.",
            "It is short enough to read while the kettle boils. It is also the speech people still reach for when they need to say what a republic is for.",
        ],
        "source": "Bliss copy of the Gettysburg Address, November 19, 1863, as transcribed from Lincoln’s signed manuscript. The address is a U.S. public-domain work.",
    },
    "mayflower-compact": {
        "why": [
            "Forty-one men on a ship that had missed Virginia wrote a short agreement to live under laws they would make together. It is not a constitution. It is a promise not to fly apart on a cold coast. Later Americans kept treating it as a beginning, which is a compliment a paragraph can earn.",
            "The Avalon text includes the signers’ names as printed in Thorpe’s 1909 collection.",
        ],
        "source": "Avalon Project text of the Mayflower Compact, from Thorpe, Federal and State Constitutions (GPO, 1909). U.S. public domain, pre-1931.",
    },
    "magna-carta": {
        "why": [
            "Magna Carta is not an American document. It is on this shelf because American arguments about law, juries, and limits on power keep walking back to Runnymede, 1215. King John sealed a list of promises he did not enjoy making. Later generations kept the useful clauses and built habits on them.",
            "The English here is the Avalon Project translation, complete through clause 63.",
        ],
        "source": "Avalon Project English translation of Magna Carta, 1215, clauses 1–63 plus the preamble and closing. The translation as published by the Avalon Project is used here as a public-domain reading text. No modern copyrighted commentary is included.",
    },
    "brutus-no-1": {
        "why": [
            "Brutus did not trust a republic stretched across a continent. Letter I is the long Anti-Federalist brief: representation will thin out, the necessary-and-proper clause will grow teeth, and a distant Congress will not feel like your own. Read it next to Federalist 10 and 51. The argument is better when both sides are in the room.",
        ],
        "source": "Brutus No. 1, New-York Journal, 18 October 1787, from the Constitution Society transcription of the Anti-Federalist papers. U.S. public domain, pre-1931.",
    },
    "cato-no-3": {
        "why": [
            "Cato No. 3 asks whether one government can cover climates, economies, and habits this unalike without a standing army to hold the seams. It is a sharp, uneasy essay. It belongs on the shelf because the Federalists were answering someone, and Cato was one of the someones.",
        ],
        "source": "Cato No. 3, New-York Journal, 25 October 1787. Text from the Center for the Study of the American Constitution transcription of the newspaper essay. A modern bracketed gloss has been removed. The essay is U.S. public domain, pre-1931.",
    },
    "federal-farmer-letter-i": {
        "why": [
            "The Federal Farmer writes like a neighbor who has actually read the plan. Letter I is cautious rather than theatrical: keep what works in the state governments, do not trade a known constitution for a consolidated one without looking at the parts. A good companion to the louder essays.",
        ],
        "source": "Letters from the Federal Farmer to the Republican, Letter I, 8 October 1787, from the Constitution Society transcription. U.S. public domain, pre-1931.",
    },
}


def federalist_why(number: int, title: str, author: str) -> list[str]:
    who = {
        "HAMILTON": "Hamilton",
        "MADISON": "Madison",
        "JAY": "Jay",
        "MADISON, with HAMILTON": "Madison, with Hamilton",
    }.get(author, author.title())
    hooks = {
        1: "The opening shot: if the Union fails, it will be because people chose badly, not because self-government was impossible.",
        10: "The famous one about faction. A large republic, Madison argues, makes it harder for one interest to swallow the rest.",
        39: "Madison tries to say, in plain terms, whether the new plan is federal, national, or a hybrid with a pulse.",
        51: "Federalist 51 is the line people quote when they talk about ambition checking ambition. The machinery is supposed to run even when the operators are ordinary.",
        70: "Hamilton wants one executive, not a committee, so somebody can be praised or blamed when the work is done or dropped.",
        78: "The judiciary, Hamilton says, has neither purse nor sword. Its job is judgment, and judgment needs independence.",
        84: "Hamilton argues a bill of rights is unnecessary. The states disagreed, which is why Amendments I–X exist. Read this, then read the Bill of Rights.",
        85: "The last paper. Publius asks for a decision, not another year of circular argument.",
    }
    hook = hooks.get(number, f"No. {number} takes up {title[0].lower() + title[1:] if title else 'the next piece of the argument'}.")
    return [
        f"{hook} {who} wrote it for the New York papers under the name Publius.",
        "The essay is complete. The note is ours. Useful when the power is out; short enough for a Tuesday.",
    ]
