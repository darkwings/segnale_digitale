---
step: 4
slug: photos
title: The right photo, with the [right licence]
short: Photos
lead: The cover should say who the post is about before the title does. But a photo you found on Google is almost never yours to use.
done:
  - The photo has a free licence, or comes from a press kit that allows your use.
  - Author and licence appear on the cover and in the caption.
  - You have looked at the photo at full size, and the title does not cover the face.
prompt: Find a cover photo for this post on Wikimedia Commons. Show me 3 candidates with author and licence, then download the one I choose and write the credit.
---

## Search in this order

1. **[Wikimedia Commons](https://commons.wikimedia.org/).** People, headquarters, products. You can use the photos even on a page that earns money, as long as you follow each one's licence.
2. **Official press kits.** Companies provide photos and logos for the press. Read the terms: sometimes they apply only to journalists.
3. **[Pexels](https://www.pexels.com/).** Settings and objects: offices, screens, cities. Not for protagonists.
4. **A symbolic object or your own graphic.** Better than a doubtful photo.

## Understanding licences

| Licence | What you must do |
| --- | --- |
| CC0, public domain | No obligations. A credit is still a good habit. |
| CC BY | Name the author and licence, with links, and say if you changed the photo. |
| CC BY-SA | Same as CC BY. Also, if you change it, share your version under the same licence. |
| CC BY-NC, CC BY-ND | Leave them. The first forbids commercial use, the second forbids changes. |

A full credit looks like this: *Photo: Author Name, CC BY-SA 4.0, via Wikimedia Commons*. In the caption, add the link to the file page.

## What not to do

- **Agency photos taken from articles.** Naming the source is not enough: you need a licence.
- **Realistic AI images of real people.** They mislead viewers and harm the person shown.
- **A Pexels model in place of the protagonist.** And never next to scams, illness or opinions: that is a real person.

A licence covers copyright. Someone's face or trademark has its own protection, especially in advertising: don't suggest that they endorse your page.

## With the kit

```bash
python3 .claude/skills/faceless-page/scripts/commons.py search "ASML Veldhoven"
python3 .claude/skills/faceless-page/scripts/commons.py get "File:Name.jpg" cover.jpg
```

The first command marks photos with a free licence as `OK`. The second downloads the photo and prints the credit to copy.
