# Search every hotel source

<!-- non-cvm-only:start -->
- Use this guide for a stay request once the destination, dates, rooms and guests are settled, as [hotel comparison](hotels.md) describes. It covers choosing the sources, the step that runs them, the connectors' cards and the Google Hotels follow-up.

## Plan the sources

<!-- hotel-search-command-off-only:start -->
- Confirm the lodging connectors this session has with one `muse.connector_search` for hotels, and read each one's doc before running it. Choose from them for this stay:
  - every lodging connector whose entry under the skill's **Available connectors** shows its hotels as cards and that covers the stay; whether its cards share the merged list or make their own is settled under **Show the connectors' cards**. `muse.connector_search` lists only the connectors available where this user books from, so each one it lists runs for whatever destination it sells. A connector that covers part of the request, such as one room of a multi-room stay, still runs for that part. A connector whose results are text runs only when the user names it, as **A named seller** says.
<!-- hotel-search-command-off-only:end -->
<!-- hotel-search-command-only:start -->
- Choose the sources for this stay:
  - every lodging connector this session has, which `hotels search` runs.
<!-- hotel-search-command-only:end -->
<!-- google-hotels-beside-connectors-only:start -->
  - the Google Hotels read beside them, whatever they are, as [Google Hotels read](google-hotels-read.md) describes. It lists hotels and sellers no connector has, the property's own site among them, and the connectors' cards show as soon as they return, so it delays nothing. Leave it out only when the user named the seller to search (**A named seller** below), when the stay has more than one room, or when no browser is available.
<!-- google-hotels-beside-connectors-only:end -->
<!-- google-hotels-beside-connectors-off-only:start -->
  - the Google Hotels read, as [Google Hotels read](google-hotels-read.md) describes, only where no connector covers the stay: none of this session's lodging connectors searches the destination, or every one that ran returned nothing or failed. Where a connector covers the stay, its cards are the search, and Google Hotels stays out of it unless the user asks for it. Leave the read out as well when the stay has more than one room or when no browser is available.
<!-- google-hotels-beside-connectors-off-only:end -->

<!-- hotel-search-command-off-only:start -->
- Settle the stay's currency before searching: the currency the user named, else the currency of the country they book from. Every source that takes a currency gets it, and totals are compared only in it.

- Give every source the same stay: the destination as the user named it, check-in and check-out, each room's adults and each child's exact age.
<!-- hotel-search-command-off-only:end -->

## A named seller

- When the user names the seller to search, such as a stay "on Booking.com" or on a connector's own site, that seller is the search plan: its lodging connector when this session has one, else, for a booking site, a browser read of that site. The other connectors and the Google Hotels read stay out. The reply says the results are that seller's and offers the wider search in one sentence; when the user takes it, or when the seller returned nothing, run the sources that have not run yet. A booking site's stays stay in the reply as text with their links.

- A named connector whose doc gives its hotels as cards makes the cards from its file alone, so each stay books through it. A named connector that returns text runs from its own doc, and its deals are the reply, with their links. A booking site with no connector is read in a browser task, as **Websites** in the skill describes: report its stays in text with their links, and a pick books there in a browser task.
<!-- hotel-booking-flow-only:start -->
- For a one-room stay on a named booking site, `hotels seller-read --site SITE` is that read, and its report alone goes through `hotels compare --report`, so each card's Book opens that seller. When the search widens, the same report joins the comparison beside the other sources' files.
<!-- hotel-booking-flow-only:end -->

- A hotel the user names is a property rather than a seller, so it keeps the named-hotel search below. A brand, "a Marriott in Paris" or "Hilton hotels near the airport", is a filter on the full plan, its hotels chosen from every source; a brand with a connector of its own is searched alone when the user asks for that brand's hotels. When they name a property and a seller, that seller's search prices it.

## Run the sources at once

<!-- hotel-search-command-off-only:start -->
- Run the chosen connector searches in one `exec` call, each in the background into its own file with a `timeout` of 75 seconds, then `wait`, so the slowest source bounds the wait once. Each source's search command, flags and output file come from its connector doc, and the pattern is the same for all of them. Write the files into one directory for the stay under `~/workspace/travel/`, created first with `mkdir -p`: the cards, the comparison and the booking read them in later turns, and `/tmp` can lose them between turns.
<!-- hotel-search-command-off-only:end -->
<!-- hotel-search-command-only:start -->
- Run `/opt/hatch/bin/hotels search` once for the stay, with the user's preferences and the lead guest's loyalty programmes as the flags its `--help` lists.
<!-- hotel-search-command-only:end -->
<!-- trip-plan-flow-only:start -->
<!-- hotel-search-command-off-only:start -->
- With the trip flow in play (the trip table posted for this trip, as [the trip plan](/opt/muse/assets/booking/references/trip-plan.md) describes), run those searches as one `exec` with `background: true` instead, each into its own file with the same `timeout`, then `wait` inside that command: the runtime hands you the result as a handoff when it finishes, so poll nothing and end the turn once the table's stay row reads Searching. A hotel request on its own has no table yet and runs the searches as above.
<!-- hotel-search-command-off-only:end -->
<!-- hotel-search-command-only:start -->
- With the trip table posted ([trip plan](/opt/muse/assets/booking/references/trip-plan.md)), run it as an `exec` with `background: true`; its result arrives as a handoff.
<!-- hotel-search-command-only:end -->
<!-- trip-plan-flow-only:end -->

<!-- google-hotels-beside-connectors-only:start -->
- Start the Google Hotels browser task in that same step, so nothing waits for it.
<!-- google-hotels-beside-connectors-only:end -->
<!-- google-hotels-beside-connectors-off-only:start -->
- Where no connector covers the stay, the Google Hotels browser task is the search: start it in this step. Where one does, the step runs the connectors alone.
<!-- google-hotels-beside-connectors-off-only:end -->

<!-- hotel-search-command-off-only:start -->
```sh
mkdir -p ~/workspace/travel/lisbon
timeout 75 FIRST_SOURCE_SEARCH_COMMAND > ~/workspace/travel/lisbon/lisbon-first.json 2> ~/workspace/travel/lisbon/lisbon-first.txt &
timeout 75 SECOND_SOURCE_SEARCH_COMMAND > ~/workspace/travel/lisbon/lisbon-second.json 2> ~/workspace/travel/lisbon/lisbon-second.txt &
wait
```
<!-- hotel-search-command-off-only:end -->

<!-- hotel-search-command-off-only:start -->
- One search per source per request. A source that fails, times out, is rate limited or finds nothing is left out and noted in the reply, and that one attempt is its share of the search: a retry loop, a changed query to get around a limit, or its website in place of a refused call would spend the user's time on a source that has answered. Each source's own docs say how its failures read.
<!-- hotel-search-command-off-only:end -->
<!-- hotel-search-command-only:start -->
- A destination's `candidates` are a question for the user. A hotel the lists lack is a `--hotel` search while the lists found go to the user.
<!-- hotel-search-command-only:end -->

<!-- hotel-search-command-off-only:start -->
- Keep every source file, and the merged file below, unchanged until the cards exist: the cards read the connector files through the merged file, and the comparison reads them as saved.
<!-- hotel-search-command-off-only:end -->

## Show the connectors' cards

<!-- hotel-search-command-off-only:start -->
- Read the files with one `hotels list` call rather than by hand: `/opt/hatch/bin/hotels list --source FIRST_ID=~/workspace/travel/nyc/nyc-first.json --source SECOND_ID=~/workspace/travel/nyc/nyc-second.json` prints one line per hotel from each file, with its id, stay total, cancellation, room, address, stars and rating, in the file's order. Pick the cards from those lines.
<!-- hotel-search-command-off-only:end -->
<!-- hotel-search-command-only:start -->
- Cards come from each list's `entries` rather than the saved files, up to four per list with `travel.create_hotel_results_widget`; `hotels offer` reads any of those hotels' rates in full, their other rates included.
- A connector searched on its own, outside `hotels search`, can show its hotels as cards from its own results file with `travel.create_hotel_results_widget`, as its doc describes.
<!-- hotel-search-command-only:end -->

<!-- hotel-search-command-off-only:start -->
- A connector whose doc gives its hotels their own card list shows them from its unchanged search file, as its doc describes, with up to four `hotel_ids` chosen for this stay, each hotel there for a reason, as [hotel comparison](hotels.md) ranks them, and stays out of the merge below.

- The connectors' hotels share one card list. When two or more connectors returned qualifying hotels, merge their unchanged files with `hotels merge`, naming each by its connector id, with the stay's currency, and write the merged file with `--out`; add `--free-cancellation` when the user asked for free cancellation, so an offer that is free to cancel stands for a hotel over a cheaper one that isn't. When one connector alone returned hotels, in one file, show its own file as its doc describes, since its own list keeps that connector's See all and there is nothing to merge. Its several files for the stay merge as below:

```sh
/opt/hatch/bin/hotels merge --source FIRST_ID=~/workspace/travel/lisbon/lisbon-first.json --source SECOND_ID=~/workspace/travel/lisbon/lisbon-second.json --currency EUR --out ~/workspace/travel/lisbon/lisbon-hotels.json
```
<!-- hotel-search-command-off-only:end -->

<!-- hotel-booking-flow-only:start -->
<!-- hotel-search-command-off-only:start -->
- When the user names a hotel, each connector that covers its destination runs two searches in the step above: the hotel on its own, with the lookup its doc describes, and the area around it for the same stay. The named hotel's card then books through its connector, and the area's lines give up to three alternatives of a similar star class and guest rating that cost less for the stay, or sit closer to the place the user is visiting, shown after the named hotel's card with a clause each on why. A connector whose name search finds nothing still contributes its area file. The named hotel stays the recommendation unless the user asks to compare.
<!-- hotel-search-command-off-only:end -->
<!-- hotel-search-command-only:start -->
- A hotel the user names is searched with `--hotel` beside its area. It stays the recommendation, with the area's cheaper or closer alternatives of a similar class beside it, unless the user asks to compare.
<!-- hotel-search-command-only:end -->
<!-- hotel-booking-flow-only:end -->

<!-- hotel-search-command-off-only:start -->
- A connector with several files for this stay from one request (a hotel the user named priced on its own, beside the area search) is one source: pass each file under its id, the file for the hotel the user named first, beside the other connectors' files or alone, as `--source ID=~/workspace/travel/lisbon/lisbon-ritz.json --source ID=~/workspace/travel/lisbon/lisbon-area.json`. The list holds each hotel once, from the first file that has it, so the dedicated search's offer stands for the hotel the user asked about. A fresh search of the same stay replaces the earlier file instead of joining it.
<!-- hotel-search-command-off-only:end -->

<!-- hotel-search-command-off-only:start -->
- A hotel that more than one connector sells appears once in the merged list: the offer that books in chat stands for it when it costs about the same (at most the larger of 15 in the stay's currency or 3% more than the cheapest), else the cheapest, and the other connector's offer is under `also`. `lines` rank the hotels cheapest first in the stay's currency and say where each books; a total in another currency is flagged, never converted. Choose up to four hotels for this stay from those lines, as [hotel comparison](hotels.md) ranks them, and show them as one card list with `travel.create_hotel_results_widget`: `path` the merged file, `hotel_ids` their `hotel_id` values, the standing offer's, since an `also` offer's id shows the same card with the standing offer's terms (the tool's answer says so under `hotels_replaced`). The tool's answer lists each card's connector, for your follow-ups, and whether it books in chat or on the seller's site. When it answers that a connector's hotels can't be cards, it names the reason: merge the other connectors' files without that connector, and show its hotels the way its doc gives for that reason.
<!-- hotel-search-command-off-only:end -->

- When no hotel meets a limit the user set, such as a nightly budget, still show the closest few as cards from the connector that came nearest, and say in the paragraph that none met the limit and by how much the closest misses it. The user asked to see what the search found, and the cards are where they compare and book. A text list of links is for a client without cards.

<!-- hotel-search-command-off-only:start -->
- Create the lists in the main conversation and reply with one message: the lists first, then one short paragraph that recommends a stay and says why it fits this user, with the main tradeoff of one or two alternatives in a clause each. Introduce a list by what it holds rather than by its connector, and keep connector names out of the message, whatever the list: a merged list or one connector's list shown from its own file. The cards carry their own branding where a provider is named, and the user compares and books from the cards. The connector ids in the tool's `hotels_shown` answer are for your own follow-ups, not for the reply. Where it matters to the recommendation, say that a stay books here in chat or on the seller's site, as that answer's `books` says, without naming the connector. Notes the sources' docs require, such as a failed source or hotels left out, follow in the same message.
<!-- hotel-search-command-off-only:end -->
<!-- trip-plan-flow-only:start -->

- With the trip flow in play, the trip table opens that message, its stay row at Options with your suggestion, then the hotel cards, then the paragraph last. When the user picks, the table is posted again first, its row Picked with the hotel, its dates and price, your acknowledgement under it, and the same message asks whether to go on to the flights or book the hotel now, or, when both are picked, to book both now before the rates move. A tap on a hotel card's Book row is a booking request, not a pick: start the booking and leave that question out. A booking the user chooses runs in the background behind its approval card, and the next question with chips waits for the approval's decision, because the standalone web and Mac clients send no chat text while the card waits. The order is the one the user set: when the flight was asked for before the stay and is not yet picked or skipped, hold the cards, keep the stay row Searching with a next step that says it waits for the flight, and show them when that flight is settled; when the stay was asked for first, show the cards first and the flights take their turn after ([the trip plan](/opt/muse/assets/booking/references/trip-plan.md)). A stay the user asked for on its own waits for nothing. A stay asked for on its own has no table until its booking completes: then the confirmation reply opens with the trip's first table, the stay Booked with the reference, and asks once whether to find the flights ([the trip plan](/opt/muse/assets/booking/references/trip-plan.md), "After a direct booking").
<!-- trip-plan-flow-only:end -->
<!-- google-hotels-beside-connectors-only:start -->

- Let the user know, in whatever words fit, that Google Hotels is still being checked and that a message follows only when it finds a lower total for a shown hotel or a hotel worth adding.
<!-- google-hotels-beside-connectors-only:end -->
<!-- google-hotels-beside-connectors-off-only:start -->

- Where the Google Hotels read was the search, its cards are the list. Google Hotels stays out of the reply otherwise, unless the user asks for it.
<!-- google-hotels-beside-connectors-off-only:end -->

- Text before the lists splits the answer into separate messages. Before a slow search, follow the chat's acknowledgment guidance. When no reaction is available, a short note before the search starts does the same job.

## When Google Hotels reports

- Save the report, run `hotels compare` with every connector file behind a card list (the connectors' own files, not the merged file), and show its cards as one more list, as [Google Hotels read](google-hotels-read.md) describes. When the user chooses a stay before the read reports, go ahead with their choice. When the read then reports a lower total for that same hotel before they approve, bring it up in a sentence so they can choose.

<!-- hotel-booking-flow-only:start -->
- A seller read's report (`hotels seller-read`, a browser read of one seller's site) joins the same comparison through `--report`, beside or instead of the Google Hotels report, and its cards name that seller.
<!-- hotel-booking-flow-only:end -->
<!-- non-cvm-only:end -->
