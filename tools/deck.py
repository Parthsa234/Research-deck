"""
Shared page content: who we are, what we deliver, client results.

Every figure here comes from the SparqLabs Case Study, Company and Pilot decks.
Two clients in those decks asked for their names to be withheld: keep them withheld.
"""

# One place to change who the pages are from.
BRAND = {
    "name": "SparqLabs",
    "email": "nishkarsh@getsparq.ai",
    "phone": "+91 95115 01112",
    "site": "getsparq.ai",
}

DISCLAIMER = ("Source: client sending dashboards and SparqLabs client reports. Results are specific to each "
              "engagement and are not a promise of future performance.")

# title, what it leaves you with, what's included, tools, which account "flow" steps make it concrete
DELIVERABLES = [
    ("Buyer lists and signals", "A verified, prioritised list of accounts, rebuilt every week.",
     ["Your market mapped by segment and geography", "Contact details checked across several data providers",
      "Every email address verified before a send", "Accounts scored on fit and on what just changed"],
     "Clay, Apollo, LinkedIn Sales Navigator, Prospeo, Store Leads, BuiltWith", (0, 1)),
    ("Sending infrastructure", "Reliable inbox placement, with no risk to your own domain.",
     ["Separate domains and mailboxes under a neutral brand", "SPF, DKIM and DMARC configured",
      "Mailboxes warmed up before any campaign", "Deliverability monitored while we send"],
     "Instantly, EmailBison, MillionVerifier, Debounce", ()),
    ("Personalised campaigns", "Conversations, not just opens.",
     ["Openers written around the signal, not a template", "A different angle for each segment",
      "A/B tests on every step", "Weak angles retired weekly, winners get the volume"],
     "Claude, Perplexity, Octave, Trigify", (3,)),
    ("LinkedIn and multichannel", "The same buyer reached in more than one place.",
     ["Sender profiles set up and optimised", "Connection and message sequences in step with email",
      "Follow-ups based on engagement", "Loom videos and AI voice where they earn a reply"],
     "LinkedIn, PhantomBuster, Loom", (2,)),
    ("Reply handling", "Every reply answered while it's warm.",
     ["An AI agent reads and sorts each reply within minutes", "A person follows up with qualifying questions",
      "Anything outside your criteria is filtered out", "Calls booked straight onto the calendar"],
     "n8n, Claude, GoHighLevel", (4,)),
    ("Handoff and reporting", "You always know what is running and what it produced.",
     ["The lead, the signal and the full thread in one place", "A live dashboard and a shared Slack channel",
      "A one-page weekly report and a monthly review", "CRM sync if you want it, never required"],
     "Slack, GoHighLevel or your CRM, n8n", (5,)),
]

# kind "bars": rows = (label, detail, value, highlighted). kind "ba": before/after.
CASES = {
    "mz": {
        "client": "MZ Media", "sector": "Video agency selling to funded SaaS companies",
        "big": "115", "big_label": "interested leads in five months",
        "chart": "Reply rate by lane", "unit": "%",
        "rows": [("YouTube channel growth", "1,656 contacted", 7.79, 0), ("Recently funded SaaS, reload", "7,020 contacted", 6.11, 1),
                 ("Growth engine for SaaS", "5,681 contacted", 5.05, 0), ("Venture capital firms", "3,510 contacted", 3.53, 0),
                 ("White-label SEO and SEM", "3,443 contacted", 2.50, 0), ("Recently funded SaaS", "2,926 contacted", 1.98, 0),
                 ("Accelerator batches", "3,170 contacted", 1.60, 0)],
        "facts": [("121.5K", "emails sent"), ("43,858", "people contacted"), ("1,340", "replies")],
    },
    "sufix": {
        "client": "Sufix Tech", "sector": "Virtual-assistant staffing, selling to US agencies",
        "big": "267", "big_label": "replies from 6,015 agency leaders",
        "chart": "Reply rate by lane", "unit": "%",
        "rows": [("Runs HubSpot today", "1,554 contacted", 7.21, 1), ("Agency owners, general list", "3,113 contacted", 3.92, 0),
                 ("Hiring for GoHighLevel", "587 contacted", 2.90, 0), ("3-day trial offer", "761 contacted", 2.10, 0)],
        "facts": [("6,015", "agency leaders contacted"), ("4", "lanes tested side by side")],
    },
    "own": {
        "client": "Our own pipeline", "sector": "The same system, run for ourselves",
        "big": "874", "big_label": "opportunities from one workspace",
        "chart": "Reply rate by campaign", "unit": "%",
        "rows": [("2.7K list", "2,743 contacted", 15.2, 1), ("5.6K list", "5,602 contacted", 14.9, 1), ("C-suite and directors", "1,185 contacted", 11.6, 0),
                 ("1.6K list", "1,565 contacted", 10.2, 0), ("Every send, all campaigns", "996.3K emails", 1.7, 0)],
        "facts": [("996.3K", "emails sent"), ("1.7%", "reply rate overall"), ("15.2%", "best campaign")],
    },
    "invoicing": {
        "client": "Invoicing API platform", "sector": "Fintech, name withheld at the client's request",
        "big": "212", "big_label": "opportunities in under three months",
        "chart": "Opportunities per period", "unit": "",
        "rows": [("Before", "about 9K emails", 7, 0), ("With us", "97.7K emails", 212, 1)],
        "facts": [],
    },
    "filterking": {
        "client": "FilterKing", "sector": "Industrial air filtration",
        "big": "76", "big_label": "opportunities from one campaign",
        "chart": "Replies and opportunities, same copy on a rebuilt list", "unit": "",
        "rows": [("Replies", "20,636 emails sent", 161, 0), ("Became opportunities", "47% of replies", 76, 1)],
        "facts": [],
    },
    "wisemango": {
        "client": "WiseMango", "sector": "Founder-branding agency, selling to founders",
        "big": "40+", "big_label": "founder meetings in the first 14 days",
        "chart": "Share of replies that were positive", "unit": "%",
        "rows": [("Free resource as the opener", "39 replies", 61.5, 1), ("Follow-on campaign", "24 replies", 29.2, 0)],
        "facts": [],
    },
    "leap": {
        "client": "Leap", "sector": "Content agency, selling to creators",
        "big": "10.98%", "big_label": "reply rate with their own number in line one",
        "chart": "Reply rate by campaign", "unit": "%",
        "rows": [("YouTube creators", "264 contacted", 10.98, 1), ("US medical clinics", "1,164 contacted", 2.41, 0)],
        "facts": [],
    },
    "letsunbound": {
        "client": "LetsUnbound", "sector": "EdTech in India and the UAE",
        "big": "18", "big_label": "school meetings in the first two weeks",
        "chart": "Reply rate by campaign", "unit": "%",
        "rows": [("Tightly sized list", "366 contacted", 6.28, 1), ("Broader list", "1,995 contacted", 1.90, 0)],
        "facts": [],
    },
    "happyfolks": {
        "client": "HappyFolks", "sector": "HR software, later acquired by Kula",
        "big": "25", "big_label": "opportunities from 549 contacts",
        "chart": "Reply rate", "unit": "%",
        "rows": [("Eight test campaigns", "about 23K emails", 0.3, 0, "under 0.3%"), ("Refined campaign", "549 contacted", 6.7, 1)],
        "facts": [],
    },
    "salesvantage": {
        "client": "Sales Vantage", "sector": "Sales recruitment, four markets",
        "big": "~30", "big_label": "positive replies in month one from companies hiring salespeople",
        "chart": "", "unit": "", "rows": [],
        "facts": [("~1,000", "validated phone numbers"), ("4", "industries tested before scaling")],
    },
}

QUOTES = {
    "routeelite": ("Partnering with SparqLabs was a pivotal step in our growth journey. Their experience in B2B lead generation channels opened new avenues for us…",
                   "Steven, VP Operations, RouteElite"),
    "happyfolks": ("…they helped us immensely in product positioning, GTM strategy, at time of initial user acquisition, fund raising and even during acquisition.",
                   "Vimal Ramakrishnan, ex-founder, HappyFolks"),
    "filterking": ("We didn't change a word of our messaging. SparqLabs rebuilt who we were sending it to, and the same campaign produced 76 sales opportunities.",
                   "FilterKing"),
}

# Terms from the pilot deck ("The offer" and "Who it's for").
PILOT_FAQ = [
    ("What happens after the 14 days?", "You've seen the targeting and every conversation, so you decide. If you carry on, we agree a price that suits your market, deal size and how hard your buyers are to reach. Infrastructure is passed through at cost, with no markup."),
    ("Do you guarantee a number of meetings?", "No. It depends on your market, and a promised number would only be a guess. The free pilot shows you what's realistic before you pay for anything."),
]

# Where the internal library page lives. It lists every prospect, so never link to it from an offer page.
# To change the address: edit this, delete the old folder, rebuild.
LIBRARY_PATH = "library-4342f3a9b00a4b99"

CLIENTS = ["RouteElite", "HappyFolks", "MZ Media", "Zaap.ai", "WiseMango", "LetsUnbound", "FilterKing", "Workscape Designs",
           "Sufix Tech", "Sales Vantage", "Think Macro", "Leap", "byeHotelier"]

TEAM_LEADS = [("nishkarsh", "Nishkarsh Agarwal", "Founder and GTM Director"),
              ("dai", "Daï Bamenou", "COO and Operating Partner"),
              ("mubarak", "Mubarak Olanrewaju", "GTM Engineer, Delivery")]
TEAM_REST = [("parth", "Parth Sain"), ("abhishek", "Abhishek Mishra"), ("debangan", "Debangan"), ("anish", "Anish Kumar Soni"),
             ("lakshika", "Lakshika Nahar"), ("diya", "Diya Agarwal"), ("vineet", "Vineet Kumar"), ("mohit", "Mohit")]

# Look and proof per account. Flat colours only, and none of SparqLabs' own (blue, teal, navy).
#   accent/on: buttons and the text on them. hi: links and highlights on the dark page.
#   sky/sun/hills: the landscape, back to front.
LOOK = {
    "formidium": {
        "hero": "Meet new funds the week they file",
        "accent": "#56752f", "on": "#ffffff", "hi": "#bcd088", "sky": "#e8cf9b", "sun": "#f8eed4", "hills": ["#a9b56a", "#7c9447", "#4f6c31", "#2c4420"],
        "glyph": "doc", "world": "fund managers", "mark": "fund",
        "proof_title": "Reaching firms right after they raise is something we've already done.",
        "cases": [("mz", "Funding was the trigger, as a Form D is for you. One lane went straight to investment firms."),
                  ("invoicing", "A finance product sold to people who read the small print."),
                  ("filterking", "Proof that the list decides the result. Yours is rebuilt from filings every week.")],
        "quote": "filterking",
    },
    "vcp": {
        "hero": "Meet founders before the round",
        "accent": "#f0b429", "on": "#17130a", "hi": "#f3c55c", "sky": "#f6c67a", "sun": "#ffe9bd", "hills": ["#dc9140", "#ab6229", "#703e1d", "#3b2214"],
        "glyph": "person", "world": "founders and operators", "mark": "founder",
        "proof_title": "Founders do reply, when the first line is about them.",
        "cases": [("mz", "43,858 founders and leaders contacted, with the funding round as the reason to write."),
                  ("wisemango", "The same buyer you want: founders. Opened with something useful, not a pitch."),
                  ("leap", "Creators, on their own terms: line one was their own subscriber count.")],
        "quote": "happyfolks",
    },
    "lucidya": {
        "hero": "Meet Gulf CX buyers when it counts",
        "accent": "#b94a2a", "on": "#ffffff", "hi": "#f0a68a", "sky": "#f3c6b3", "sun": "#fff1e4", "hills": ["#e09a7c", "#c4694f", "#8f3f38", "#4f2226"],
        "glyph": "bubble", "world": "Gulf brands", "mark": "brand",
        "proof_title": "Knowing which tool a buyer already runs nearly doubled the replies.",
        "cases": [("sufix", "The tool in use was the signal: 7.21% against 3.92% for the general list. We'd do the same with Western listening tools."),
                  ("letsunbound", "Schools and consulting agencies across India and the UAE, from a small and careful list."),
                  ("happyfolks", "B2B software in a crowded category. Eight tests, then one message that worked.")],
        "quote": "happyfolks",
    },
    "creware": {
        "hero": "International clients, booked for you",
        "accent": "#7d479a", "on": "#ffffff", "hi": "#d2abe2", "sky": "#dcc3e8", "sun": "#f7eafb", "hills": ["#b184c4", "#83509b", "#553068", "#2e1a3a"],
        "glyph": "wave", "world": "US, UK and Canadian companies", "mark": "company",
        "proof_title": "We've sold services on hiring, funding and tool signals.",
        "cases": [("mz", "Funded founders, the buyers for your product builds. The reworked funded lane replied at 6.11%."),
                  ("sufix", "Outsourced services sold to US companies, which is your position too."),
                  ("salesvantage", "Hiring as the signal, the same trigger as your voice-agent lane.")],
        "quote": "routeelite",
    },
}

# Touches 4 and 5 of the ten-day sequence (touches 1 to 3 are in accounts.py "messages").
LATE_TOUCHES = {
    "formidium": [
        "If it's easier, here's the short version of the checklist: the NAV timetable, investor onboarding, K-1 dates, and five fee lines to ask any administrator about.<br><br>Should I send it over?",
        "Last note from me, <v>Name</v>. If the administrator decision is still open, I can set up 20 minutes with someone who does this for funds your size. Useful, or already sorted?"],
    "vcp": [
        "Short one. If it's too early to talk, what has to be true first: a product, a first customer, a co-founder?<br><br>I'll check back then instead.",
        "Last note from me, <v>Name</v>. If you're still deciding how to fund this, I'm happy to make one introduction. If not, good luck with the build."],
    "lucidya": [
        "I can send just the page on <v>Topic</v>: what customers said, in which dialect, and how it moved month by month.<br><br>Two minutes to read. Want it?",
        "Last note from me, <v>Name</v>. If listening in Arabic is on your list this quarter, I can set up 20 minutes with someone who does it every day. Worth it, or not now?"],
    "creware": [
        "One question, <v>Name</v>: of the calls your team makes in a week, how many reach a person?<br><br>That's the number a one-queue pilot would test first. Want to compare notes?",
        "Last note from me, <v>Name</v>. If you've filled the setter roles, good luck with them. If one queue is still open next month, the pilot offer stands."],
}
