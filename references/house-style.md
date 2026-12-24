# House style (the owner's approved look; see house-style.jpg)
This file wins over SKILL.md and design-dna.md wherever they disagree. Look at the image before building.
Follow its layout and components; take the hue from the chosen theme (the image is Blue).

1. **Names always sit in a box.** Cover presenters go in one dark rounded panel: "Presented by:" heading, a person icon per name, two columns when 4 or more. Never a loose stacked text list. Use `components.names_box`.
2. **Cover:** pill with course and group, large title left, names panel below, icon ring graphic on the right.
3. **Every content slide:** numbered section pill (`02 · COMPANY PROFILE`), title, course footer, page number.
4. **Cards:** white, thin accent border, filled accent circle with a white icon. Two or three peer columns get a filled header bar (accent and dark alternating).
5. **Emphasis:** takeaways, footnotes and conclusions go in a full-width dark panel. In 2 x 2 grids, two diagonal cards are dark.
6. **Sequences:** numbered badges and arrows. Lists such as recommendations: one boxed row each.
7. **Fill the canvas** evenly: aligned edges, equal gaps, no text floating outside a box.

Pills and footers are navigation text and are allowed in the strict text rule. Report them in the reply, and never change a group number or any other fact.

To reuse an approved deck in another colour: `python scripts/recolor.py in.pptx out.pptx 2563EB <new primary>`, then render and check.
