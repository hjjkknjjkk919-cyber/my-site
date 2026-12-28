---
id: 46
title: "Data missing in one connected source was reported to the user as data that does not exist yet"
status: open
type: open-source
skill: []
proposes_skill: []
target_file: ["/home/user/my-site/sims/PUBLISH.md"]
siblings_checked: "none — no skill family registered in this workspace"
area: "reading the user's own statistics through a connected tool"
date: 2026-12-28
session_context: "answering which parts of a freshly published video were watched and where viewers left"
parked_until:
resolved:
resolution:
reference: "/home/user/my-site/sims/PUBLISH.md"
commands_verified: "none"
next_actor: review
use_evidence:
escalated:
---

**Issue:** The user asked for the retention graph of the newest video. The connected analytics tool returned no rows for it, because its data end two days back. The answer to the user said that the graph would not exist before a date two days ahead, and the same sentence went into the project notes. The user then sent a photo of that very graph from the platform's own app, where it had been visible about twenty hours after the upload. The question stayed without an answer for about an hour that a request for one photo would have saved.

**Suggested improvement:** When a connected source returns nothing, name the source and its lag in the answer ("my access ends on the 26th") and ask in the same message for a photo or a click path from the place where the user can look directly. Never turn "I see no rows" into "it does not exist yet". The project notes now carry both facts, the lag of the tool and the time after which the app shows the graph.

**Principle:** An empty result describes the source that was asked, not the world. Say which source is empty and where else the thing could be seen, before saying that it is not there.
