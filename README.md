# Predicting humans

Interactive 15-minute talk on behavior world models: what can JEPA, VLMs, LLMs and we ourselves see coming in a social scene?
LaTIM, Inserm UMR 1101, Brest.

- `index.html`: the deck. Open it from the GitHub Pages address, then click **Open the audience vote** to show the QR code.
- Keys: space and arrows to move (or swipe on a touch screen), **V** audience vote, **N** notes, **M** method and sources, **F** full screen.
- `join.html`: the page that phones open from the QR code.
- `local_server.py`: backup without internet. Run `python local_server.py`, with phones on the same Wi-Fi.

**Votes.** No name, no account. Each phone sends a random number and a letter through public MQTT relays (shiftr.io, HiveMQ, EMQX). They are kept only in the presenter's browser.

**Limits.** The five scenes and the profiles are fictional and were written for this talk. Autistic people have yet to review them. Model results come from a single run on ten predictions: a lead to follow, not a ranking. Details are in the deck: press **M**.

Third-party components are listed in `THIRD-PARTY.txt`. The Inserm and LaTIM logos belong to their owners.
