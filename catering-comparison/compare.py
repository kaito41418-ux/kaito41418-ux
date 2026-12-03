"""Catering comparison demo, using fictional messages. Run with Python 3.11+.

The input is the contact list and the parts of each reply relevant to the brief.
Every reported value refers to a verbatim passage in a particular vendor email.
No messages are sent. No vendor or customer is real.
"""
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass(frozen=True)
class Reply:
    reference: str
    when: datetime
    text: str
    excerpts: dict[str, str] = field(default_factory=dict)
    event_confirmed: bool | None = None
    stop: bool = False


def comparison(brief, contacts, replies, cutoff):
    if cutoff.tzinfo is None:
        raise ValueError("The deadline needs a time zone")
    if len(contacts) != len(set(contacts)):
        raise ValueError("Duplicate vendor in the contact list")
    rows = []
    keys = ["price", "minimum", "deposit", "cancellation", *brief["diet"]]
    for vendor in contacts:
        facts = {}
        seen = set()
        available = "not confirmed"
        stopped = False
        for reply in sorted(replies.get(vendor, []), key=lambda r: (r.when, r.reference)):
            if reply.when > cutoff or reply.reference in seen:
                continue
            seen.add(reply.reference)
            stopped = stopped or reply.stop
            for key, excerpt in reply.excerpts.items():
                if key not in [*keys, "availability"] or not excerpt or excerpt not in reply.text:
                    raise ValueError(f"Unverified excerpt: {vendor}, {reply.reference}, {key}")
                facts[key] = {"wording": excerpt, "source": reply.reference}
            if "availability" in reply.excerpts:
                available = {True: "confirmed", False: "declined", None: "not confirmed"}[reply.event_confirmed]
            elif reply.event_confirmed is not None:
                raise ValueError("Availability requires quoted evidence")
        missing = [need for need in brief["diet"] if need not in facts]
        question = None
        if missing and seen and not stopped and available != "declined":
            question = ("I'm collecting options on behalf of a customer for "
                        + brief["event"] + ". Could you confirm whether you can cover "
                        + " and ".join(missing) + ", including any preparation limits?")
        rows.append({"vendor": vendor, "replied": bool(seen), "availability": available,
                     "availability_evidence": facts.get("availability"),
                     "terms": {k: facts.get(k, "not confirmed") for k in keys},
                     "follow_up_draft": question})
    return rows


def sample():
    ts = datetime.fromisoformat
    brief = {"event": "a January 14 lunch for 40 in downtown Oakland", "diet": ["vegan", "gluten-free"]}
    contacts = ["East Kitchen", "Harbor Table", "Hill Catering", "Market Bakery"]
    terms = {"availability": "We can deliver on January 14 at noon for 40.",
             "price": "$19 per person plus delivery", "minimum": "$600 food minimum",
             "vegan": "Two vegan meals are available."}
    first = Reply("east-01", ts("2027-01-05T09:10:00-08:00"), " ".join(terms.values()), terms, True)
    late = Reply("east-02", ts("2027-01-07T10:01:00-08:00"), "Gluten-free is available.",
                 {"gluten-free": "Gluten-free is available."})
    decline = "We are booked out for the requested lunch."
    other = Reply("harbor-01", ts("2027-01-05T10:01:00-08:00"), decline, {"availability": decline}, False)
    partial = Reply("market-01", ts("2027-01-06T12:00:00-08:00"),
                    "Packages start at $22 per person. Please do not contact us again.",
                    {"price": "Packages start at $22 per person."}, stop=True)
    inbox = {"East Kitchen": [late, first, first], "Harbor Table": [other], "Market Bakery": [partial]}
    cutoff = ts("2027-01-07T10:00:00-08:00")
    rows = comparison(brief, contacts, inbox, cutoff)
    east, harbor, hill, market = rows
    assert east["availability"] == "confirmed" and east["terms"]["gluten-free"] == "not confirmed"
    assert east["terms"]["price"]["wording"] == "$19 per person plus delivery"
    assert east["follow_up_draft"] and "gluten-free" in east["follow_up_draft"]
    assert harbor["availability"] == "declined" and harbor["follow_up_draft"] is None
    assert not hill["replied"] and hill["availability"] == "not confirmed"
    assert market["availability"] == "not confirmed" and market["follow_up_draft"] is None
    assert comparison(brief, contacts, {"East Kitchen": [first], "Harbor Table": [other],
                      "Market Bakery": [partial]}, cutoff) == rows
    invented = Reply("bad-example", cutoff, "Rates depend on the menu.", {"price": "$720"})
    try:
        comparison(brief, ["East Kitchen"], {"East Kitchen": [invented]}, cutoff)
    except ValueError as error:
        assert "Unverified excerpt" in str(error)
    else:
        raise AssertionError("Accepted a price the vendor never supplied")
    return rows


if __name__ == "__main__":
    print(json.dumps(sample(), indent=2))
