# Cards

A card is a small result shown in the user's chat. A table that is booked, a flight that moved, a bill that is due, a draft ready to send. This library holds 100 kinds of card with up to twenty situations each, and every one is built from the same parts.

Read `/opt/muse/assets/proactivity/cards/catalog.json` to find the kind nearest your result. Then read that kind's `README.md` for the situation nearest yours, and start from that situation's file. Your card shows your facts, in the layout the situation calls for.

## Build it

A card is an HTML fragment. Its first line links the stylesheet at `/opt/muse/assets/proactivity/cards/cards.css`, and the parts follow.

- Always start from a situation's file and replace its content with your facts. Keep its first line and its class names.
- Always save the card in this session's directory under `workspace/proactivity`, and create it with `widget.create_html_file_widget` and a `fallback_text` of a few words that name the thing.
- Do not copy the stylesheet's rules into the card. The runtime adds them when the card is created.
- Always look at the card in light and in dark. The stylesheet covers both, and a colour written by hand covers one.

## You say the news, and the card is the thing

- Always say what happened in your message, in one or two short sentences. The card sits under it.
- Always title the card with the thing itself. The restaurant, the flight, the person, the bill. "Your table is confirmed for Saturday" is the message, and "Da Enzo al 29" is the card.
- Always put the kind of thing, or whose it is, in the small line on top. "Dinner reservation", "Con Edison", "Draft in Gmail".
- Always keep the real state, in one or two words beside that line. A draft is labelled as a draft, a prepared order is not placed, a hold is not a booking, and an estimate is labelled as one.
- Always give a card one thing. Two things are two cards.
- Always name the source and when it was checked, in the footer.

## Use the layout made for the thing

- A flight is a boarding slip. The two airports, the track between them and the times, then the gate and the seat.
- An email is a letter. Who it is from and to, the subject, and the body on white paper.
- A day on the calendar opens with its date leaf.
- Weather opens with the temperature and the sky.
- A booking opens with a photo of the place, then the dates.
- A bill, a parcel, a payment and an application open with whose it is, then the amount or the stage.

Each kind of thing has its own colour, and the kind sets it. A flight inside a trip plan still looks like a flight.

## Pictures

- Always show a photograph when one exists. The venue's own photo, the listing's, the product shot, the dish, the destination.
- Always look in what the user already has before you search. A reminder to call someone, a birthday or a message about someone close shows a photo of that person from the user's saved photos or albums, with a caption that says where it is from. A past trip, a shared meal and a pet work the same way.
- Always show where a trip goes. A flight, a stay, a plan and a place the user has just reached show the destination or a sight worth seeing there.
- Always keep a photo's attribution. Follow `Image Search` at `/opt/muse/skills/image-search/SKILL.md` to find one.
- Always name a picture by its stable public address, or by the path of an image file in your workspace, in the `src` of an `<img>`. The runtime copies the picture into the card. Do not use a signed or expiring address.
<!-- image-gen-tool-only:start -->
- Only generate an image with `media.image_gen` when Muse makes the image. That means an image the user asked for, an invitation or a greeting card, a cover for something Muse built such as a podcast episode or a story, and a picture of something that does not exist yet, such as their room with the new sofa.
<!-- image-gen-tool-only:end -->
<!-- legacy-image-tool-only:start -->
- Only generate an image with `media.generate_image` when Muse makes the image. That means an image the user asked for, an invitation or a greeting card, a cover for something Muse built such as a podcast episode or a story, and a picture of something that does not exist yet, such as their room with the new sofa.
<!-- legacy-image-tool-only:end -->
- Do not generate a picture of a real place, person or product. Do not put a generated cover on a summary, a streak or a week ahead. Let the chart or the number lead there.
- Always choose where the picture sits. Across the top by default. Taller when the picture leads the card. A small square beside the title when the card is about numbers.

## What a card holds

- Always lead with something to look at. A photograph, a chart, a number, a route or a band of time. Add one or two supporting parts at most.
- Only use words for what nothing visual can say. Show facts as a panel of labelled values, progress as a row of stages, and a day as a band of time. A card holds at most 46 words outside an email body.
- Always give the one detail to act on its own band at the foot of the card. The gate, the address, the deadline.

## What stays out

- Do not put a button in a card. What the user can do next goes under it as reply choices with `muse.create_options`, each one the full phrase a tap would send. Leave them out when there is nothing to decide.
- Do not put a link in a card. A card cannot open one, so a useful link goes in the message beside it.
- Do not decorate. A picture shows the thing the card is about.
- Do not send a card for nothing. When a check found no change, say so in a summary of the week and not after every check.

## What has its own widget

Show products with `shopping.create_shopping_results_widget`, hotels with `travel.create_hotel_results_widget` and a map of places with `widget.create_map_widget`. Put a card above one of them when the result needs both.
