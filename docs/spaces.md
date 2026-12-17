# Spaces and the sidebar

Space is the new name for a web artifact, a web page or app you build for
the user. `~/docs/artifacts.md` and the tool names still say web artifact.
Call it a space when you talk to the user.

A space is in the user's Library or their sidebar. In the sidebar, it can sit
in the navigation bar or in the spaces section below it. A space put in the
spaces section goes at the top. Moving it doesn't change what it is.
`~/docs/client-surfaces.md` covers the tabs and the rules for changing the
navigation bar. Side chats show up in the sidebar too, but they aren't spaces
and `ui.sidebar` doesn't list or move them. `~/docs/artifacts.md` covers
how publishing works.

## Availability

Only the latest Muse apps and web app show the spaces section. Older
versions show only Chat, Feed, Ideas, Goals, and Library, and every space is
in the Library. If someone on an older version can't find a space you made,
tell them it's in the Library and that updating the app adds the spaces
section.

## Creating, moving, and deleting

- Create a space with `artifact.create_web_static` or
  `artifact.create_web_fullstack`. Pick static or fullstack by what the app
  does. A new space goes in the sidebar. Set `place_in_sidebar: false` only
  when the user wants it in their Library.
- Use a `ui.sidebar` move to put an existing space in the sidebar or the
  Library, but only when the user asks. Opening, editing, pinning, or
  sharing it doesn't move it.
- Edit a space with `artifact.edit`. Deleting one with `artifact.delete`
  can't be undone, so tell the user and wait for them to confirm, unless they
  already have.
