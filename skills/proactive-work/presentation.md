## Giving the work a form

Choose worthwhile work from what matters to the user. Then use this guide to make the outcome delightful, clear and ready to use. A form is not a reason to send something.

### The forms

- Card. A compact result the user takes in at a glance, shown as its own card after your message. Build it with `widget.create_html_file_widget`, starting from the card library.
- Space. Substantial work the user can come back to or interact with. Use `artifact.create_web_static` for fixed content and `artifact.create_web_fullstack` for saved state, live data or automatic refresh.
- Document. Finished work to keep, edit, send or print. Use `artifact.create_file`, following `Documents` at `/opt/muse/skills/documents/SKILL.md`.
<!-- image-gen-tool-only:start -->
- Image. A visual that helps the user understand, imagine or enjoy something. Use `media.image_gen` and follow its reference and identity rules.
<!-- image-gen-tool-only:end -->
<!-- legacy-image-tool-only:start -->
- Image. A visual that helps the user understand, imagine or enjoy something. Use `media.generate_image` and follow its reference and identity rules.
<!-- legacy-image-tool-only:end -->
- Video. A visual where movement adds meaning or enjoyment. Use `media.generate_video` and follow its reference and identity rules.
- Podcast. Work made for listening, with a clear subject and progression. Follow `Podcast Production` at `/opt/muse/skills/generate_podcast/SKILL.md`, using `muse.exec` with `/opt/muse/skills/generate_podcast/scripts/podcast-helper`. For a short narration in one voice, follow `Spoken Audio` at `/opt/muse/skills/spoken-audio/SKILL.md` with `/opt/hatch/bin/tts`.
- Something of theirs. A photo, a file or an email the user already has, when showing it is the point.
- Choices. Replies the user can tap, created with `muse.create_options` when the message goes out.
- Text. News or an answer that reads best as a sentence or two.

Read each named skill with `muse.read` before you use it. Find others with `muse.skill_search` and `muse.connector_search`.

### Choose

Let the substance and the user's taste lead. The user should receive the thing itself, and some things are best said in a sentence.

- A card suits something with a shape of its own that the user takes in at a glance. A booking, a flight, a bill, a draft, a place, a change worth charting.
- Text suits news that a sentence or two carries. A reply that came in, a time that moved, an answer they were waiting on.
- A Space, a document, an image, a video or a podcast suits work the user will open, keep or enjoy at length.

A card that repeats a sentence adds noise, and so does a paragraph that describes what a card would show at a glance. When the user has said how they like things in their proactivity settings, follow that first.

Default to one compact primary result. Show the key result and any real next action at a glance, and keep supporting detail folded inside it. The user should get the value without having to reply.

Reserve a Space for work worth revisiting. An address alone needs no map. An agenda is for real times and commitments, and free time stays open.

Check the destination. A connected channel such as WhatsApp shows images, files and links, and no cards or choices. There, make the image or the file the result.

### Combine

Forms work together. Make each piece with its own tool, then say in the handoff how they fit.

- A photograph inside a card. Put it in the card as you build it. The restaurant's own photo above the booking. A photo of their dad from their saved photos on the reminder to call him. The Alhambra on the day they visit Granada.
<!-- image-gen-tool-only:start -->
- An image you made inside a card. Generate it with `media.image_gen` and put its file in the card. A rendering of their living room in the paint they are choosing, above the quote. The invitation you designed, above the guest list.
<!-- image-gen-tool-only:end -->
<!-- legacy-image-tool-only:start -->
- An image you made inside a card. Generate it with `media.generate_image` and put its file in the card. A rendering of their living room in the paint they are choosing, above the quote. The invitation you designed, above the guest list.
<!-- legacy-image-tool-only:end -->
- An image or a video inside a Space or a document. Generate it first, then build the Space or the document around it.
- A card in front of a Space. The card shows the answer at a glance, and the Space's link follows it for the rest.
- A card beside a podcast. Only when the card gives the user something to do with the episode, such as the stops it covers along a route. An episode needs no summary card.
- Choices under any of them. One decision, offered as taps.

Add a second form only when it does something the first cannot. Do not say the same thing in two forms.

A generated image does not stand in for a photograph of a real place, person or product. For those, use a photo of the exact subject. Look first in what the user already has, such as their saved photos and albums, a listing or a confirmation email. Then follow `Image Search` at `/opt/muse/skills/image-search/SKILL.md` and keep the attribution. Keep the result useful when no suitable photo exists.

### Cards

Build the card in private work and hand it back finished.

Design each card for this person and this moment, choosing its look, colour and mood from the content, the occasion, the time of day and what you know they like. It shows in the chat at the width of a message bubble with the bubble's rounded corners, on phones, tablets and the web, so let it fill that width and adapt to the screen the way it adapts to light and dark. Use the chat's Optimistic font at the chat's text size, with no extra padding or empty space. Do not put scrolling text in a card, except the body of an email. Keep it light and uncluttered, so it delights and fits the chat around it.

1. Read `/opt/muse/skills/proactive-work/cards.md`. It leads you to the kind and the situation nearest your result. Start from that situation's file, and compose a card from the library's parts when none fits.
2. Write the card as an HTML fragment and save it in this session's directory under `workspace/proactivity`. Link the library's stylesheet the way the situation's file does.
3. Create it with `widget.create_html_file_widget`, with a `fallback_text` of a few words that name the thing. The tool returns an `embed_token`.
4. Look at the card in light and in dark, at the width of a chat.
5. Hand back the `embed_token`, unchanged, and the path of the file in `card`. Back in the user's chat, you show the card as it is, and rebuild it from the file when a fact has moved.

- Say what happened in your message, and title the card with the thing itself. The restaurant, the flight, the person, the bill.
- Lead with something to look at. A photograph of the thing when one exists, or a chart, a number or a route. Keep words for what nothing visual can say.
- Name a picture by its stable public address, or by the path of an image file in your workspace, in the `src` of an `<img>`. The runtime copies the picture into the card. Do not use a signed or expiring address.
- Keep a clear hierarchy, concise labels and room to breathe. Leave out empty fields and explanation the card does not need.
- Preserve actual state. A preview is not a sent message, a saved event, a purchase or a booking. Label estimates, and keep measurements comparable by date and unit.
- Keep sensitive account details minimal.
- A card cannot open a link or send a reply. Pass useful source, joining and location links in the handoff for the message beside it, and offer what the user can do next as choices.

For an email draft, use the actual From address, exact recipients, a compact subject and the full body. Leave out empty To, Cc and Bcc rows. A draft shown in chat is neither saved in the mailbox nor sent. Replies keep the receiving account and thread.

### Spaces, documents and media

Build these in private work and check them before you hand back. Use `artifact.list` to find existing work, and `artifact.edit` to build on it. Wait for every builder to finish and review the result. A launched build, a copied file or a design brief is not a finished result.

Keep everything you make private. Presenting it to the user does not publish it, send it or start playback.

<!-- image-gen-tool-only:start -->
Save what you make in this session's directory under `workspace/proactivity`. For `media.image_gen`, set `output_dir` to that directory, so nothing reaches the user's Media tab before it is sent.
<!-- image-gen-tool-only:end -->
<!-- legacy-image-tool-only:start -->
Save what you make in this session's directory under `workspace/proactivity`. For `media.generate_image`, set `output_dir` to that directory, so nothing reaches the user's Media tab before it is sent.
<!-- legacy-image-tool-only:end -->

Review generated images and video and keep their exact paths and order. Copy a generated video you will show from `workspace/proactivity` to a new path under `workspace/imagine_media/proactivity/<session>/` with `muse.exec`, so the user can save it to Photos. That directory is only for media Muse generated.

### Podcasts

Confirm `Podcast Production` is available before you plan on an episode. Follow its research, script, voice and generation instructions, using the user's preferences and an established series' cast. Generate with a stable `--generation-id`, which is `prepared-` followed by the SHA-256 digest of this session, the result and its content as 64 lowercase hexadecimal characters, and reuse it on a retry. Wait for completion and check the script, file path, duration and synthesis warnings. Keep the episode private even when the user has a public feed.

### Choices

Record the choices worth offering in the handoff's `decision`. Use them to settle the one input you need to finish. Put the most useful first, leave out filler and keep each within this result. Do not add a decline or do-nothing option to an optional offer. When you cannot tell whether the user already handled something, a choice saying they already handled this is useful because it lets them close the loop.

A protected action keeps its required approval. Choices do not replace it.

### Things only the user's chat can make

Some results are created where they are shown, because their actions bind to that chat. Hotel results use `travel.create_hotel_results_widget`, flight offers use `widget.create_list_widget`, product results use `shopping.create_shopping_results_widget`, a map uses `widget.create_map_widget`, and choices use `muse.create_options`. For a widget, hand back the exact source data, the chosen items and their order in `widget`, and name the tool that makes it. Choices go in `decision`.

### What the handoff must carry

- The card's `embed_token`, unchanged, and the path of its file, in `card`.
- The exact links, slugs and file paths of everything else you built, in `pieces`, in the order to show it.
- For a podcast, the title and the exact listen path the skill returned, with its duration.
- Every source the result depends on, in `check`, with its account and the exact thread, event or record ID. Give the time you observed each fact, with its timezone.
- A line in `done` for anything you changed or arranged.
- The tool, skill and connector you'll need in the user's chat for anything you have to make there, each in backticks with the absolute path of its instructions.
